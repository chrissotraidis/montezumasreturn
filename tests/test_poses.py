"""Synthetic attachment geometry; separate from native gameplay evidence."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PoseTests(unittest.TestCase):
    def test_turning_root_bone_anchor_nested_scale_and_refresh(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "poses_probe"
            sources = ["host/poses_probe.c", "engine/poses.c", "engine/bodies.c",
                       "engine/animation.c", "engine/world.c", "engine/player.c"]
            subprocess.run(["clang", "-std=c2x", "-O2", "-Wall", "-Werror",
                            "-ffp-contract=off", "-I" + str(ROOT / "n64/engine"),
                            *[str(ROOT / "n64" / source) for source in sources],
                            "-o", str(binary)], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            report = json.loads(result.stdout)
            self.assertTrue(report["passed"])
            self.assertEqual(report["moving"], 3)
