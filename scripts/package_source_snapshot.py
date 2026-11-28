#!/usr/bin/env python3
"""Prepare a private source review ZIP and verify it against its audited commit."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile

from audit_source_snapshot import audit, entries, git
from inventory_inputs import ROOT


def package(repo, revision, manifest, output):
    commit = git(repo, "rev-parse", "--verify", "--end-of-options",
                 revision + "^{commit}").decode().strip()
    history = audit(repo, commit, manifest, history=True)
    if history["issues"]:
        raise ValueError("Source history audit failed: " + json.dumps(history["issues"]))
    expected = {name: oid for _, oid, name, _ in entries(repo, commit)}
    algorithm = git(repo, "rev-parse", "--show-object-format").decode().strip()
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        archive = Path(folder) / "Source.zip"
        subprocess.run(["git", "-C", str(repo), "archive", "--format=zip",
                        "--output", str(archive.resolve()), commit], check=True)
        with zipfile.ZipFile(archive) as z:
            members = [item for item in z.infolist() if not item.is_dir()]
            if sorted(f.filename for f in members) != sorted(expected):
                raise ValueError("ZIP members differ from the audited tree")
            for item in members:
                content = z.read(item)
                blob = hashlib.new(algorithm)
                blob.update(f"blob {len(content)}\0".encode("ascii"))
                blob.update(content)
                if blob.hexdigest() != expected[item.filename]:
                    raise ValueError(f"Archived bytes differ from Git for {item.filename}")
        receipt = dict(source=commit, files=len(expected), size=archive.stat().st_size,
                       sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
                       history_commits=history["history_commits"],
                       history_entries=history["tracked_entries"],
                       retail_manifest_files=history["retail_manifest_files"])
        # Publish only a fully verified ZIP, leaving an existing handoff intact.
        os.link(archive, output)
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("output", type=Path)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--retail-manifest", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = package(args.repo, args.revision, args.retail_manifest, args.output)
    except (ValueError, OSError, subprocess.CalledProcessError, zipfile.BadZipFile) as error:
        parser.exit(1, f"Source packaging failed: {error}\n")
    print(json.dumps(result, indent=2))
