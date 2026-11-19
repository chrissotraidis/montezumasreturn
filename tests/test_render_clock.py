"""The variable-duration replay must keep the same draw cadence as live input."""
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]


class RenderClockTests(unittest.TestCase):
    def test_fixed_variable_and_long_tick_cadence(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'clock'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/render_clock_probe.c'),
                            '-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],text=True,capture_output=True,check=True)
            self.assertIn('ok elapsed-time render cadence',result.stdout)
