"""Walkers avoid unsupported self-propelled steps; external recoil remains free."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class WalkerSupportTests(unittest.TestCase):
    def test_floor_edges_slopes_recoil_and_streamed_moving_models(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'walker_support'
            sources = ['host/walker_support_probe.c'] + ['engine/' + name + '.c' for name in
                      ('actors', 'combat', 'world', 'player', 'bodies', 'events')]
            subprocess.run(['clang', '-std=c2x', '-O2', '-Wall', '-Wextra', '-Werror',
                            '-ffp-contract=off', '-I' + str(ROOT / 'n64/engine'),
                            *[str(ROOT / 'n64' / source) for source in sources],
                            '-o', str(binary)], check=True)
            result = subprocess.run([str(binary)], capture_output=True, text=True, check=True)
            self.assertIn('ok walker support', result.stdout)
