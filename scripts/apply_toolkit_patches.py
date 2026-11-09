#!/usr/bin/env python3
"""Apply the ordered port overlay to the pinned, private toolkit checkout."""

import argparse
import os
from pathlib import Path
import subprocess
import tempfile


OVERLAY = "refs/montezuma/overlay"


def apply(checkout, patches):
    def git(*args, env=None, data=None, check=True, capture=False):
        return subprocess.run(["git", "-C", str(checkout), *args], env=env, input=data,
                              check=check, stdout=subprocess.PIPE if capture else None)

    def tree(*args, env=None):
        return git(*args, env=env, capture=True).stdout.decode().strip()

    with tempfile.TemporaryDirectory(prefix="monte-kit-index-") as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        git("read-tree", "HEAD", env=env)
        for patch in patches:
            git("apply", "--cached", str(patch.resolve()), env=env)
        desired = tree("write-tree", env=env)

        def matches(candidate):
            git("read-tree", candidate, env=env)
            return git("diff", "--no-ext-diff", "--quiet", "--", env=env, check=False).returncode == 0

        if not matches(desired):
            found = git("rev-parse", "--verify", "--quiet", OVERLAY, capture=True, check=False)
            previous = found.stdout.decode().strip() if found.returncode == 0 else "HEAD^{tree}"
            if not matches(previous):
                raise ValueError(f"unexpected edits in {checkout}; use a clean pinned toolkit checkout")
            delta = git("diff", "--binary", "--no-ext-diff", previous, desired, capture=True).stdout
            git("apply", "--check", data=delta)
            git("apply", data=delta)
            if not matches(desired):
                raise ValueError("toolkit overlay does not match the ordered patches")
        git("update-ref", OVERLAY, desired)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("patches", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        apply(args.checkout, args.patches)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Toolkit patches: {error}\n")


if __name__ == "__main__":
    main()
