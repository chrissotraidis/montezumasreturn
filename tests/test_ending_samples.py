"""Preserve complete ending grids across the core's short log messages."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from check_ending_pixels import picture_samples


class EndingSampleTests(unittest.TestCase):
    def test_short_messages_reproduce_the_original_grid(self):
        full, parts = [], []
        for frame in range(1530):
            rgb = bytes((frame + i) % 256 for i in range(144)).hex()
            prefix = f"MR64 ending pixels frame={frame}"
            full.append(f"{prefix} rgb={rgb}")
            parts.extend((f"mupen64plus: IS64: {prefix} half=0 rgb={rgb[:144]}",
                          f"mupen64plus: IS64: {prefix} half=1 rgb={rgb[144:]}"))
        self.assertEqual(picture_samples("\n".join(parts)), picture_samples("\n".join(full)))
        for damaged in (parts[1:], [parts[0], *parts], [parts[0][:-2], *parts[1:]], parts[:-1]):
            with self.assertRaises(ValueError):
                picture_samples("\n".join(damaged))
