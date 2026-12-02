#!/usr/bin/env python3
"""Check a Git tree or index for files that belong only in private builds."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

from inventory_inputs import DISC_SHA256, EXE_SHA256, ROOT


MAX_BLOB = 2 << 20
PRIVATE_ROOTS = {"build", "local", "ref"}
PRIVATE_SUFFIXES = {
    ".a", ".app", ".bin", ".dll", ".dmg", ".dsym", ".dylib", ".exe", ".framework",
    ".gpr", ".ips", ".ipa", ".iso", ".n64", ".o", ".plr", ".sf2", ".smk", ".so", ".tar",
    ".v64", ".wpr", ".xcarchive", ".xcresult", ".z64", ".zip",
}
AUTHORED_MEDIA = {
    "port/ios/art/temple-entrance.jpg":
        "566e8bcc8632aa3d54d40b4842b2414704b4272ceb31b2903547cb3de1bf1748",
    "port/apple/AppIcon/Icon-29@2x.png":
        "d929c2b706074e027a86fc0537a9b721e8d5df33f125f5e343773876a1941be1",
    "port/apple/AppIcon/Icon-29@3x.png":
        "eed696d6926031cf74dcb7343358aaf44e3965b94f1fc4169f2e450c344d81a7",
    "port/apple/AppIcon/Icon-40@2x.png":
        "05190744f795f553d2277d14dca89710ccd21c1de9ff578c640cf049aa142e88",
    "port/apple/AppIcon/Icon-40@3x.png":
        "041a025734ee2228da39f6d1f37b94a95b33709752e7922de4a9cabac3fd863f",
    "port/apple/AppIcon/Icon-60@2x.png":
        "041a025734ee2228da39f6d1f37b94a95b33709752e7922de4a9cabac3fd863f",
    "port/apple/AppIcon/Icon-60@3x.png":
        "100b21829c379b396d43fd6a22b2cab415ee799dc8aad8de0ec13b5190c54d72",
    "port/apple/AppIcon/Icon-76@2x.png":
        "d14ccd5bdb1619a21642c8394583e6d5816c4e3bf8e3258ba2f806a7b7712420",
    "port/apple/AppIcon/Icon-83.5@2x.png":
        "8418122770791405463f5d070a936a1d207821d9f84127af3dab01931f1699c0",
    "port/apple/AppIcon/app-icon-1024.png":
        "6758d398a028591be8b28c4bb9395739050ad9973cbd005124decb30d8c46434",
    "port/apple/AppIcon/icon.icns":
        "defd55e55c9f2a45629f965b3db5e972cc9e7782a0808cb2cca32decdd3e638d",
}


def git(repo, *args, data=None):
    return subprocess.check_output(["git", "-C", str(repo), *args], input=data)


def entries(repo, tree):
    if tree is None:
        records = git(repo, "ls-files", "--stage", "-z")
    else:
        records = git(repo, "ls-tree", "-rz", tree)
    for record in records.rstrip(b"\0").split(b"\0"):
        if not record:
            continue
        fields, name = record.split(b"\t", 1)
        mode, middle, last = fields.decode("ascii").split()
        path = name.decode("utf-8", errors="surrogateescape")
        if tree is None:
            yield mode, middle, path, last == "0"
        else:
            yield mode, last, path, middle == "blob"


def retail_hashes(manifest):
    hashes = {DISC_SHA256, EXE_SHA256}
    if manifest is None:
        return hashes, 0
    data = json.loads(manifest.read_text(encoding="utf-8"))
    files = data["files"]
    if data["disc_sha256"] != DISC_SHA256 or files["DATA/wmonte.exe"]["sha256"] != EXE_SHA256:
        raise ValueError("manifest does not identify the pinned retail disc")
    hashes.update(file["sha256"] for file in files.values())
    return hashes, len(files)


def audit(repo, revision, manifest, *, history=False):
    tree = None if revision is None else git(
        repo, "rev-parse", "--verify", "--end-of-options", revision + "^{tree}"
    ).decode("ascii").strip()
    revisions = []
    if history:
        commit = git(repo, "rev-parse", "--verify", "--end-of-options",
                     revision + "^{commit}").decode("ascii").strip()
        if git(repo, "rev-parse", "--is-shallow-repository").strip() == b"true":
            roots = git(repo, "rev-list", "--max-parents=0", commit).decode("ascii").splitlines()
            for oid in roots:
                headers = git(repo, "cat-file", "commit", oid).split(b"\n\n", 1)[0].splitlines()
                if any(line.startswith(b"parent ") for line in headers):
                    raise ValueError("incomplete source history in shallow clone; fetch the missing ancestry")
        revisions = git(repo, "log", "--format=%T", commit, "--").decode("ascii").splitlines()
    trees = sorted(set(revisions)) if history else [tree]
    records = sorted({entry for candidate in trees for entry in entries(repo, candidate)},
                     key=lambda record: (record[2], record[1], record[0], record[3]))
    if not records:
        raise ValueError("source snapshot is empty")
    retail, manifest_files = retail_hashes(manifest)
    issues, candidates = [], []
    for mode, oid, path, is_blob in records:
        p = PurePosixPath(path.lower())
        if not is_blob or mode not in ("100644", "100755"):
            issues.append({"path": path, "reason": "not a resolved regular source file"})
        elif (p.parts[0] in PRIVATE_ROOTS or p.name == "symbols.json" or
              any(PurePosixPath(part).suffix in PRIVATE_SUFFIXES for part in p.parts)):
            issues.append({"path": path, "reason": "private build, disc, or diagnostic path"})
        else:
            candidates.append((oid, path))

    sizes = git(repo, "cat-file", "--batch-check=%(objectname) %(objecttype) %(objectsize)",
                data=b"".join((oid + "\n").encode("ascii") for oid, _ in candidates)).splitlines()
    if len(sizes) != len(candidates):
        raise ValueError("incomplete Git object size response")
    checked, authored = 0, []
    with subprocess.Popen(["git", "-C", str(repo), "cat-file", "--batch"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as batch:
        for (oid, path), metadata in zip(candidates, sizes):
            fields = metadata.decode("ascii").split()
            if len(fields) != 3 or fields[:2] != [oid, "blob"]:
                raise ValueError(f"{path}: unexpected Git object metadata")
            size = int(fields[2])
            if size > MAX_BLOB:
                issues.append({"path": path, "reason": "larger than the source snapshot limit"})
                continue
            batch.stdin.write((oid + "\n").encode("ascii"))
            batch.stdin.flush()
            if batch.stdout.readline().rstrip(b"\n") != metadata:
                raise ValueError(f"{path}: unexpected Git blob response")
            blob = batch.stdout.read(size)
            if len(blob) != size or batch.stdout.read(1) != b"\n":
                raise ValueError(f"{path}: truncated Git blob")
            checked += 1
            digest = hashlib.sha256(blob).hexdigest()
            if digest in retail:
                issues.append({"path": path, "reason": "matches a retail disc file"})
            elif path in AUTHORED_MEDIA:
                if digest == AUTHORED_MEDIA[path]:
                    authored.append({"path": path, "sha256": digest})
                else:
                    issues.append({"path": path, "reason": "authored media digest changed"})
            elif b"\0" in blob or not is_utf8(blob):
                issues.append({"path": path, "reason": "unexpected binary data"})
        batch.stdin.close()
        if batch.wait():
            raise ValueError("Git blob audit did not finish")
    return {"source": "staged index" if tree is None else revision, "tree": tree,
            "history_commits": len(revisions),
            "tracked_entries": len(records), "blobs_checked": checked,
            "retail_manifest_files": manifest_files, "authored_media": authored, "issues": issues}


def is_utf8(blob):
    try:
        blob.decode("utf-8")
    except UnicodeDecodeError:
        return False
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--tree", default="HEAD", help="Git tree or revision (default: HEAD)")
    source.add_argument("--staged", action="store_true", help="check the staged index instead")
    source.add_argument("--history", metavar="REV", help="check all trees reachable from a commit")
    parser.add_argument("--retail-manifest", type=Path, help="also match every audited disc file")
    args = parser.parse_args()
    try:
        result = audit(args.repo, None if args.staged else args.history or args.tree,
                       args.retail_manifest, history=args.history is not None)
    except (KeyError, OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Source audit: {error}\n")
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
