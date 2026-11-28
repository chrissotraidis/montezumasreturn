from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]

class FrontendTests(unittest.TestCase):
    def test_navigation_and_safe_game_actions(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'frontend'
            for defines in ([], ['-DMR64_ASSEMBLED']):
                subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror',*defines,
                            str(ROOT/'n64/host/frontend_probe.c'),
                            str(ROOT/'n64/engine/frontend.c'),'-o',str(binary)],check=True)
                result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
                self.assertIn('ok frontend title',result.stdout)
