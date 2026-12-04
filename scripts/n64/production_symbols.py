#!/usr/bin/env python3
"""Generate a full libdragon symbol table with deterministic DWARF resolution."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def find_resolver():
    requested = os.environ.get("MR64_LLVM_ADDR2LINE")
    if requested:
        return shutil.which(requested)
    for name in ("llvm-addr2line-20", "llvm-addr2line"):
        if path := shutil.which(name):
            return path
    if brew := shutil.which("brew"):
        prefix = subprocess.run([brew, "--prefix", "llvm@20"], capture_output=True, text=True)
        if prefix.returncode == 0:
            return shutil.which(str(Path(prefix.stdout.strip()) / "bin/llvm-addr2line"))
    return None


def main():
    resolver = find_resolver()
    if not resolver:
        sys.exit("Install LLVM (brew install llvm@20) or set MR64_LLVM_ADDR2LINE to llvm-addr2line.")
    if sys.argv[1:] == ["--check"]:
        print(resolver)
        return 0
    sdk = Path(os.environ.get("N64_GCCPREFIX") or os.environ["N64_INST"])
    target = os.environ.get("N64_TARGET", "mips64-elf")
    prefix = target + "-" if target else ""
    # n64sym obtains both programs through one compiler prefix. Preserve the
    # cross-objdump used for instruction discovery and replace only addr2line.
    with tempfile.TemporaryDirectory(prefix="mr64-sym-") as temp:
        bindir = Path(temp) / "bin"
        bindir.mkdir()
        (bindir / (prefix + "objdump")).symlink_to((sdk / "bin" / (prefix + "objdump")).resolve())
        (bindir / (prefix + "addr2line")).symlink_to(Path(resolver).absolute())
        env = dict(os.environ, N64_GCCPREFIX=temp)
        return subprocess.run(sys.argv[1:], env=env).returncode


if __name__ == "__main__":
    sys.exit(main())
