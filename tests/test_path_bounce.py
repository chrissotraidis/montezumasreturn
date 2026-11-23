"""Periodic parabolic paths retain world amplitude and authored motion."""
from pathlib import Path
import json
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class PathBounceTests(unittest.TestCase):
    def test_runtime_parabolic_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'bounce'
            names=('player','world','bodies','events','actors','combat')
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/path_bounce_probe.c'),
                *[str(ROOT/'n64/engine'/f'{n}.c') for n in names],'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],text=True,capture_output=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertTrue(json.loads(result.stdout.splitlines()[-1])['passed'])
