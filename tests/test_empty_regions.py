"""Conservative static-region proofs and unchanged ordered scene contacts."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EmptyRegionTests(unittest.TestCase):
    def test_conservative_regions_contacts_and_invalidation(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "empty_regions"
            subprocess.run([
                "clang", "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror",
                "-ffp-contract=off", "-ffunction-sections", "-fdata-sections",
                "-Wl,-dead_strip", "-fsanitize=address,undefined",
                "-I" + str(ROOT / "n64/engine"),
                str(ROOT / "n64/host/empty_region_probe.c"),
                str(ROOT / "n64/engine/bodies.c"), "-lm", "-o", str(binary),
            ], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            self.assertIn("subqueries=600000", result.stdout)
            self.assertIn("invalidation=pass radius=pass", result.stdout)
