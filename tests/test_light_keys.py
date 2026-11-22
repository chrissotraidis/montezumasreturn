"""Portable light-controller validation, separate from renderer/native proof."""
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
class LightKeyTests(unittest.TestCase):
    def test_interpolation_wrap_and_atomic_invalid_input(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'light-keys'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/light_keys_probe.c'),
                            str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertIn('ok light keys',result.stdout)
