#!/usr/bin/env python3
"""Exercise the source audit with synthetic content in a temporary Git repo."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_source_snapshot import audit  # noqa: E402
from package_source_snapshot import package  # noqa: E402
from inventory_inputs import DISC_SHA256, EXE_SHA256  # noqa: E402


class SourceSnapshotTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        self.put("README.md", b"Independent source\n")
        self.git("add", "README.md")
        self.commit("clean tree")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.repo), *args], check=True, capture_output=True)

    def commit(self, message):
        self.git("-c", "user.name=Source Audit", "-c", "user.email=source-audit@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", message)

    def put(self, name, data):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def test_index_rejects_private_paths_binary_and_renamed_retail_text(self):
        retail = b"Synthetic disc file for the verifier only.\n"
        manifest = self.root / "manifest.json"
        manifest.write_text(json.dumps({"disc_sha256": DISC_SHA256, "files": {
            "DATA/wmonte.exe": {"sha256": EXE_SHA256},
            "DATA/test.txt": {"sha256": hashlib.sha256(retail).hexdigest()},
        }}))
        self.put("payload.txt", b"binary\0data")
        self.put("build/report.md", b"private even when textual\n")
        self.put("renamed.txt", retail)
        self.git("add", "-f", "payload.txt", "build/report.md", "renamed.txt")
        self.assertFalse(audit(self.repo, "HEAD", manifest)["issues"])
        issues = {item["path"]: item["reason"] for item in audit(self.repo, None, manifest)["issues"]}
        self.assertEqual(issues, {
            "build/report.md": "private build, disc, or diagnostic path",
            "payload.txt": "unexpected binary data",
            "renamed.txt": "matches a retail disc file",
        })

    def test_cartridge_pointers_are_private_in_all_byte_orders(self):
        pointer = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"0" * 64 + b"\nsize 4096\n"
        names = ["demo/game.n64", "demo/game.Z64", "demo/game.v64"]
        for name in names:
            self.put(name, pointer)
        self.git("add", *names)
        issues = audit(self.repo, None, None)["issues"]
        self.assertEqual({item["path"] for item in issues}, set(names))

    def test_verified_archive_preserves_existing_output_and_rejects_export_ignore(self):
        archive = self.root / "Source.zip"
        first = package(self.repo, "HEAD", None, archive)
        self.assertEqual(first["files"], 1)
        saved = archive.read_bytes()
        with self.assertRaises(FileExistsError):
            package(self.repo, "HEAD", None, archive)
        self.assertEqual(archive.read_bytes(), saved)
        self.put(".gitattributes", "README.md export-ignore\n".encode())
        self.git("add", ".gitattributes")
        self.commit("suppress a tracked archive member")
        second = self.root / "second.zip"
        with self.assertRaisesRegex(ValueError, "ZIP members"):
            package(self.repo, "HEAD", None, second)
        self.assertFalse(second.exists())

    def test_package_detects_history_cut_off_by_shallow_clone(self):
        self.put("game.n64", b"synthetic cartridge")
        self.git("add", "game.n64")
        self.commit("add private file")
        self.git("rm", "game.n64")
        self.commit("remove private file")
        clone = self.root / "shallow"
        subprocess.run(["git", "clone", "--quiet", "--depth=1", self.repo.as_uri(), str(clone)],
                       check=True)
        self.assertEqual(audit(clone, "HEAD", None)["issues"], [])
        output = self.root / "Source.zip"
        with self.assertRaisesRegex(ValueError, "incomplete source history"):
            package(clone, "HEAD", None, output)
        subprocess.run(["git", "-C", str(clone), "fetch", "--unshallow", "--quiet"], check=True)
        with self.assertRaisesRegex(ValueError, "game.n64"):
            package(clone, "HEAD", None, output)
        self.assertFalse(output.exists())

    def test_history_rejects_removed_artifacts(self):
        self.put("Example.app/Contents/Info.plist", b"private application bundle\n")
        self.git("add", "Example.app")
        self.commit("add temporary bundle")
        self.git("rm", "-r", "Example.app")
        self.commit("remove temporary bundle")
        self.assertFalse(audit(self.repo, "HEAD", None)["issues"])
        history = audit(self.repo, "HEAD", None, history=True)
        self.assertEqual(history["history_commits"], 3)
        self.assertEqual([item["path"] for item in history["issues"]],
                         ["Example.app/Contents/Info.plist"])


if __name__ == "__main__":
    unittest.main()
