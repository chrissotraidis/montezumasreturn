import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts.n64.demo_provenance import record


class DemoProvenanceTest(unittest.TestCase):
    def test_nested_archive_and_checkout(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            archive = parent / "source"
            output = parent / "receipt"
            output.mkdir()
            (archive / "n64").mkdir(parents=True)
            (archive / ".gitignore").write_text("*.z64\n")
            (archive / "n64/source.c").write_bytes(b"example")
            (archive / "n64/private.z64").write_bytes(b"private")
            subprocess.run(["git", "init", "-q", str(parent)], check=True)
            record(archive, output)
            expected = {"n64/source.c": hashlib.sha256(b"example").hexdigest()}
            self.assertEqual(json.loads((output / "source-sha256.json").read_text()), expected)
            self.assertTrue((output / "base-commit.txt").read_text().startswith("source-tree-sha256-"))
            self.assertEqual((output / "source.diff").read_bytes(), b"")
            subprocess.run(["git", "init", "-q", str(archive)], check=True)
            subprocess.run(["git", "add", "."], cwd=archive, check=True)
            subprocess.run(["git", "-c", "user.email=test@example.org", "-c", "user.name=Test",
                            "commit", "-qm", "source snapshot"], cwd=archive, check=True)
            revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=archive)
            record(archive, output)
            self.assertEqual((output / "base-commit.txt").read_bytes(), revision)
            self.assertEqual(json.loads((output / "source-sha256.json").read_text()), expected)
            (archive / "n64/source.c").write_text("edit")
            record(archive, output)
            self.assertIn(b"+edit", (output / "source.diff").read_bytes())
