"""The game opens the first .dfs in the boot table even if another copy is intact."""
from pathlib import Path
import struct
import tempfile
import unittest

from n64.tools.check_campaign_files import check, read_cartridge


class CartridgeFilesTests(unittest.TestCase):
    def test_misdirected_startup_entry_with_intact_filesystem(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            staged = root / "staged"
            staged.mkdir()
            data = struct.pack(">III", 8, 0xffffffff, 32) + b"DragonFS 2.1\0"
            data = data.ljust(32, b"\0") + struct.pack(">II", 0, 40)
            fs = root / "campaign.dfs"
            fs.write_bytes(data)
            rom = bytearray(0x2000)
            rom[:4] = bytes.fromhex("80371240")
            struct.pack_into(">4sIIHH", rom, 0x1000, b"TOC0", 0, 144, 64, 2)
            for entry in (0x1010, 0x1050):
                struct.pack_into(">II12s", rom, entry, 0x1800, len(data), b"campaign.dfs")
            rom[0x1800:0x1800 + len(data)] = data
            cart = root / "cart.z64"
            cart.write_bytes(rom)
            self.assertEqual(check(staged, fs, cart)["filesystem_offset"], 0x1800)
            for stride in (2, 4):
                swapped = b"".join(rom[i:i + stride][::-1] for i in range(0, len(rom), stride))
                cart.write_bytes(swapped)
                self.assertEqual(check(staged, fs, cart)["filesystem_offset"], 0x1800)
                self.assertEqual(cart.read_bytes(), swapped)
                cart.write_bytes(swapped[:-1])
                with self.assertRaisesRegex(ValueError, "incomplete byte-swapped"):
                    read_cartridge(cart)
            struct.pack_into(">I", rom, 0x1010, 0x1700)
            cart.write_bytes(rom)
            with self.assertRaisesRegex(ValueError, "startup filesystem differs"):
                check(staged, fs, cart)
