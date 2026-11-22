"""Synthetic factory invariants, separate from native/ares gameplay proofs."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class ParticleTests(unittest.TestCase):
    def test_bounded_clock_lifetime_and_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/"particles"
            subprocess.run(["clang","-std=c11","-O2","-Wall","-Wextra","-Werror","-ffp-contract=off",
                            "-I"+str(ROOT/"n64/engine"),str(ROOT/"n64/host/particle_probe.c"),
                            str(ROOT/"n64/engine/particles.c"),str(ROOT/"n64/engine/lights.c"),"-o",str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertTrue(json.loads(result.stdout)["passed"])
