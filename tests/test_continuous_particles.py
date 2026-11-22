"""Continuous scheduler prototype; retail child effects remain separately gated."""
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
class ContinuousParticleTests(unittest.TestCase):
    def test_visibility_birth_order_recycling_and_explicit_capacity_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'continuous-particles'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/continuous_particle_probe.c'),
                            str(ROOT/'n64/engine/particles.c'),str(ROOT/'n64/engine/snapshot.c'),str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertIn('ok continuous particles',result.stdout)
