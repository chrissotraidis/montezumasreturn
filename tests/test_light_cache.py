"""Cached palette shading keeps exact arithmetic and atomic rejection."""
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
class LightCacheTests(unittest.TestCase):
    def test_changed_sources_geometry_order_and_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'light-cache'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/light_cache_probe.c'),
                            str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertIn('ok light contribution cache samples=2000',result.stdout)

    def test_prepared_sources_match_and_reject_invalid_batches(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'prepared-lights'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/prepared_lights_probe.c'),
                            str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertIn('ok prepared light batch samples=2000',result.stdout)
