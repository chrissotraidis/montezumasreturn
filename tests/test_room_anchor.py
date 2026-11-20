"""Fixed-point room transforms share a common camera anchor, including mirrors."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class RoomAnchorTests(unittest.TestCase):
    def test_anchor_alignment_and_invalid_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'anchor'
            subprocess.run([
                'clang', '-std=c11', '-O2', '-Wall', '-Wextra', '-Werror',
                '-fsanitize=undefined', '-fno-sanitize-recover=all', '-ffp-contract=off',
                '-I' + str(ROOT / 'n64/engine'),
                str(ROOT / 'n64/host/room_anchor_probe.c'),
                str(ROOT / 'n64/engine/room_anchor.c'), '-o', str(binary),
            ], check=True)
            result = subprocess.run([str(binary)], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout), {'passed': True, 'anchor_cases': 2000})
