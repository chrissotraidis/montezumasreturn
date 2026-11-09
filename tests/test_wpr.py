from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from src.formats.wpr import WprArchive, WprError


def fixture(entries):
    rows = []
    streams = []
    for name, payload in entries:
        # Encode independent synthetic payloads, including accurate gzip trailers.
        encoded = bytes(int(f"{byte:08b}"[::-1], 2) for byte in payload)
        stream = zlib.compressobj(wbits=31)
        gzip = stream.compress(encoded) + stream.flush()
        # zlib's gzip writer supplies an OS byte; retail WPR always uses zero.
        gzip = gzip[:8] + b"\0\0" + gzip[10:]
        row = name.ljust(16, b"\0") + struct.pack("<IIII", 0, len(gzip), len(payload), 0)
        rows.append(bytes(int(f"{byte ^ idx ^ 0x52:08b}"[::-1], 2)
                          for idx, byte in enumerate(row))[::-1])
        streams.append(gzip)
    return b"WPR1.00 ".ljust(64, b" ") + b"".join(rows + streams)


class ArchiveTests(unittest.TestCase):
    def test_known_payloads_and_metadata(self):
        data = fixture([(b"ONE.TXT", b"abc"), (b"TWO.BIN", b"\0\x01\x80\x7f\xff")])
        archive = WprArchive(data)
        self.assertEqual([item.name for item in archive.entries], ["ONE.TXT", "TWO.BIN"])
        self.assertEqual(archive.read("two.Bin"), b"\0\x01\x80\x7f\xff")
        self.assertEqual(archive.manifest(verify=True)["entries"][0]["sha256"],
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_all_strict_prefixes_rejected(self):
        data = fixture([(b"PAYLOAD.BIN", b"abcd" * 7)])
        for offset in range(len(data)):
            with self.subTest(offset=offset), self.assertRaises(WprError):
                WprArchive(data[:offset]).read("PAYLOAD.BIN")

    def test_reject_unsafe_or_duplicate_names(self):
        cases = [
            [(b"../LEAK.TXT", b"")], [(b"X\\LEAK.TXT", b"")],
            [(b"CON.TXT", b"")], [(b"A.BIN", b""), (b"a.Bin", b"")],
        ]
        for entries in cases:
            with self.subTest(entries=entries), self.assertRaises(WprError):
                WprArchive(fixture(entries))

    def test_reject_bad_crc_even_when_member_size_matches(self):
        data = bytearray(fixture([(b"PAYLOAD.BIN", b"abcd")]))
        data[-8] ^= 1
        with self.assertRaisesRegex(WprError, "decompression failed"):
            WprArchive(bytes(data)).read("PAYLOAD.BIN")

    def test_extraction_refuses_existing_directory_and_symlink(self):
        archive = WprArchive(fixture([(b"A.TXT", b"new")]))
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output = root / "out"
            archive.extract(output)
            self.assertEqual((output / "A.TXT").read_bytes(), b"new")
            with self.assertRaises(FileExistsError):
                archive.extract(output)
            redirect = root / "symlink"
            redirect.symlink_to(output, target_is_directory=True)
            with self.assertRaises(FileExistsError):
                archive.extract(redirect)


if __name__ == "__main__":
    unittest.main()
