"""Synthetic geometry and time-in-zone checks; no retail data embedded."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class DamageZoneTests(unittest.TestCase):
    def test_oriented_parent_scale_activators_and_substeps(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "damage_zone_probe"
            sources = ["host/damage_zone_probe.c", "engine/events.c", "engine/bodies.c",
                       "engine/player.c", "engine/world.c", "engine/actors.c","engine/combat.c"]
            subprocess.run(["clang", "-std=c2x", "-O2", "-Wall", "-Werror",
                            "-ffp-contract=off", "-I" + str(ROOT / "n64/engine"),
                            *[str(ROOT / "n64" / source) for source in sources],
                            "-o", str(binary)], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            report = json.loads(result.stdout)
            self.assertTrue(report["passed"])
            self.assertEqual(report["substeps"], 10)
