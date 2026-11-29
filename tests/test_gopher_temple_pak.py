import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from scripts.n64.copy_temple_gopher_pak import copy_pak, pak_name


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
