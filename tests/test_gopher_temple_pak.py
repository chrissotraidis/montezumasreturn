import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.n64.copy_temple_gopher_pak import copy_pak, pak_name


from scripts.n64.copy_temple_port_one import copy_port_one


class GopherTemplePakTests(unittest.TestCase):
    def review(self, path, revision, identity):
        path.mkdir()
        rom = bytes.fromhex("80371240") + bytes(28) + b"Montezuma Temple".ljust(20, b"\0") + revision
        (path / "Temple-Demo.z64").write_bytes(rom)
        (path / "manifest.json").write_text(json.dumps(dict(
            bytes=len(rom), sha256=hashlib.sha256(rom).hexdigest(), asset_sha256={"saveid.bin": identity})))

    def test_copy_and_preserve_existing_notes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            old, new = root / "old", root / "new"
            self.review(old, b"first", "same")
            self.review(new, b"second", "same")
            saves = root / "existing"
            saves.mkdir()
            image = bytes(range(256)) * 512
            source = saves / pak_name(old)[0]
            source.write_bytes(image)
            target = copy_pak(old, new, saves, root / "new saves")
            self.assertEqual(target.read_bytes(), image)
            target.write_bytes(b"another note")
            with self.assertRaises(FileExistsError):
                copy_pak(old, new, saves, target.parent)
            self.assertEqual(target.read_bytes(), b"another note")
            self.assertEqual(source.read_bytes(), image)
            other = root / "other"
            self.review(other, b"third", "different")
            with self.assertRaisesRegex(ValueError, "different save identities"):
                copy_pak(old, other, saves, root / "unused")
            self.assertFalse((root / "unused").exists())
            (new / "Temple-Demo.z64").write_bytes(b"incomplete")
            with self.assertRaisesRegex(ValueError, "verified"):
                copy_pak(old, new, saves, root / "unused")

    def test_copy_port_one_between_emulators(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.review(root / "review", b"Temple", "same")
            review = root / "review"
            gopher = root / pak_name(review)[0]
            retro = root / "Temple-Demo.srm"
            gopher.write_bytes(bytes([17]) * 32768 + bytes([31]) * (3 * 32768))
            retro.write_bytes(bytes([23]) * 296960)
            for donor, template, offset, expected in ((gopher, retro, 2048, 17), (retro, gopher, 0, 23)):
                before = template.read_bytes()
                output = copy_port_one(review, donor, review, template, root / "new")
                actual = output.read_bytes()
                self.assertEqual(actual[:offset], before[:offset])
                self.assertEqual(actual[offset:offset+32768], bytes([expected]) * 32768)
                self.assertEqual(actual[offset+32768:], before[offset+32768:])
                self.assertEqual(template.read_bytes(), before)
                with self.assertRaises(FileExistsError):
                    copy_port_one(review, donor, review, template, template.parent)
            retro.write_bytes(b"unrecognized layout")
            with self.assertRaisesRegex(ValueError, "expected the matching"):
                copy_port_one(review, retro, review, gopher, root / "wrong")
            self.assertFalse((root / "wrong").exists())
