"""Check the control cartridge's eight one-second samples from the Android probe."""
import argparse
from pathlib import Path
import re


def check(log, memory, cpu):
    if f"total of {memory} MB" not in log or f"Starting R4300 emulator: {cpu}" not in log:
        raise ValueError("core configuration differs from the requested run")
    samples = re.findall(r"^entry marker=([0-9a-f]{8}) counter=([0-9a-f]{8})$", log, re.M)
    if len(samples) != 8:
        raise ValueError(f"expected 8 memory samples, found {len(samples)}")
    if all(marker == counter == "00000000" for marker, counter in samples):
        return "no-entry"
    counters = [int(counter, 16) for _, counter in samples]
    if all(marker == "4d523634" for marker, _ in samples) and all(
        0 < (later - earlier) % (1 << 32) < (1 << 31)
        for earlier, later in zip(counters, counters[1:])
    ):
        return "running"
    raise ValueError("incomplete entry or stalled counter")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("memory", type=int, choices=(4, 8))
    parser.add_argument("cpu", choices=("cached", "dynamic"))
    parser.add_argument("expected", choices=("running", "no-entry"))
    args = parser.parse_args()
    mode = {"cached": "Cached Interpreter", "dynamic": "Dynamic Recompiler"}[args.cpu]
    result = check(args.log.read_text(), args.memory, mode)
    print(result)
    raise SystemExit(result != args.expected)
