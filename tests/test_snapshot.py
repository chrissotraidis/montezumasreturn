"""Synthetic portable save format checks, separate from actual Pak evidence."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class SnapshotTests(unittest.TestCase):
    def test_round_trip_corruption_and_asset_binding(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/"snapshot_probe"
            subprocess.run(["clang","-std=c11","-O2","-Wall","-Wextra","-Werror","-ffp-contract=off",
                            "-I"+str(ROOT/"n64/engine"),str(ROOT/"n64/host/snapshot_probe.c"),
                            str(ROOT/"n64/engine/snapshot.c"),str(ROOT/"n64/engine/lights.c"),"-o",str(binary)],check=True)
            result=subprocess.run([str(binary)],text=True,capture_output=True,check=True)
            report=json.loads(result.stdout)
            self.assertTrue(report["passed"])
            self.assertEqual(report["faults"],report["bytes"])

    def test_sparse_large_state_and_legacy_dense_compatibility(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/"sparse_snapshot_probe"
            subprocess.run(["clang","-std=c11","-O2","-Wall","-Wextra","-Werror","-ffp-contract=off",
                            "-I"+str(ROOT/"n64/engine"),str(ROOT/"n64/host/sparse_snapshot_probe.c"),
                            str(ROOT/"n64/engine/snapshot.c"),str(ROOT/"n64/engine/lights.c"),"-o",str(binary)],check=True)
            result=subprocess.run([str(binary)],text=True,capture_output=True,check=True)
            report=json.loads(result.stdout)
            self.assertTrue(report["passed"])
            self.assertLessEqual(report["compact_bytes"],14336)
            self.assertGreater(report["dense_bytes"],14336)
            self.assertEqual(report["saved_bytes"],6144)


if __name__=="__main__":
    unittest.main()
