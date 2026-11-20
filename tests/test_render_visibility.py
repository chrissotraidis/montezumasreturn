"""Render portal projection must not alter logical activation."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RenderVisibilityTests(unittest.TestCase):
    def test_close_portal_and_far_room_without_logic_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'visibility'
            subprocess.run([
                'clang', '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror',
                '-fsanitize=undefined', '-fno-sanitize-recover=all', '-ffp-contract=off',
                '-I' + str(ROOT / 'n64/engine'),
                str(ROOT / 'n64/host/render_visibility_probe.c'),
                str(ROOT / 'n64/engine/world.c'), '-o', str(binary),
            ], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            self.assertIn('near-eye two-hop activation-preserved capacity', result.stdout)
