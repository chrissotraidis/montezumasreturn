"""Identify the source used for a Temple build from a checkout or extracted archive."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def checkout_revision(root):
    root = root.resolve()
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root,
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    if top.returncode or Path(top.stdout.rstrip("\n")).resolve() != root:
        return None
    head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=root,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    return head.stdout.strip() if head.returncode == 0 else None


def record(root, output):
    root = root.resolve()
    revision = checkout_revision(root)
    with tempfile.TemporaryDirectory() as temporary:
        git = ["git"]
        if revision is None:
            # Apply the archive's ignore rules independently of any enclosing repository.
            subprocess.run(["git", "init", "--bare", "--quiet", temporary], check=True)
            git += ["--git-dir", temporary, "--work-tree", str(root)]
        files = subprocess.check_output(git + ["ls-files", "-z", "--cached", "--others",
                                              "--exclude-standard", "--", "n64", "port", "scripts"], cwd=root)
    hashes = {}
    for name in sorted(os.fsdecode(item) for item in files.split(b"\0") if item):
        path = root / name
        if path.is_symlink():
            hashes[name] = hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
        elif path.is_file():
            hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    encoded = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    if revision is not None:
        diff = subprocess.check_output(["git", "diff", "HEAD"], cwd=root)
    else:
        revision = "source-tree-sha256-" + hashlib.sha256(encoded).hexdigest()
        diff = b""
    (output / "base-commit.txt").write_text(revision + "\n")
    (output / "source.diff").write_bytes(diff)
    (output / "source-sha256.json").write_bytes(encoded + b"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record(args.root, args.output)
