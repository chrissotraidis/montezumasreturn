"""Synthetic rope records and the two distinct attachment controllers."""
import json
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from src.formats import script
from n64.tools.mr64events import compile_events, rope_record

ROOT = Path(__file__).resolve().parents[1]


class RopeTests(unittest.TestCase):
    def test_geometry_bindings_and_controller_lifecycle(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'rope-probe'
            names = ('player', 'world', 'bodies', 'events', 'actors', 'combat')
            subprocess.run(['clang', '-std=c2x', '-O2', '-Wall', '-Wextra', '-Werror',
                            '-ffp-contract=off', '-I' + str(ROOT / 'n64/engine'),
                            str(ROOT / 'n64/host/rope_probe.c'),
                            *[str(ROOT / 'n64/engine' / (n + '.c')) for n in names],
                            '-o', str(binary)], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            self.assertTrue(json.loads(result.stdout)['passed'])

    def test_vertical_stopping_damping_and_constraints(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / 'vertical-rope-probe'
            names = ('player', 'world', 'bodies', 'events', 'actors', 'combat')
            subprocess.run(['clang', '-std=c2x', '-O2', '-Wall', '-Wextra', '-Werror',
                            '-ffp-contract=off', '-I' + str(ROOT / 'n64/engine'),
                            str(ROOT / 'n64/host/vertical_rope_probe.c'),
                            *[str(ROOT / 'n64/engine' / (n + '.c')) for n in names],
                            '-o', str(binary)], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            self.assertTrue(json.loads(result.stdout.splitlines()[-1])['passed'])

    def test_parented_rope_uses_extended_record_and_resolved_event(self):
        text = """
OBJECTS {
 ? {
  OBJECT_TYPE body_object
  BODY_SUBOBJECTS {
   ? {
    OBJECT_TYPE rope
    ROPE_VERTICLE false
    ROPE_END_A -2 0 0
    ROPE_END_B 2 0 0
    ROPE_CAPTURE_RADIUS 1
    ROPE_ORBIT_RADIUS .75
    ROPE_ACROSS_DAMPENING 120
    ROPE_ALONG_DAMPENING 450
   }
  }
 }
}
"""
        conv = SimpleNamespace(archive=SimpleNamespace(read=lambda _: text.encode()),
                               entries={'ROOM.RAT'}, library=script.Library(),
                               instance_of={('ROOM', 0): 0}, template_keys=set(),
                               factory_specs=[], particle_specs=[])
        with patch('n64.tools.mr64events.compile_factories', return_value=(b'', {})), \
             patch('n64.tools.mr64particles.compile_particles', return_value=(b'', {})):
            _, report, raw, *_ = compile_events(conv, [SimpleNamespace(name='ROOM', translation=(10, 20, 30))])
        self.assertTrue(report['extended_ropes'])
        self.assertEqual(raw[:8], b'MR64AC06')
        self.assertEqual(len(raw), 64)
        self.assertEqual(struct.unpack_from('>8f', raw, 20), (-2, 0, 0, 2, 0, 0, 1, .75))
        self.assertEqual(struct.unpack_from('>hH2f', raw, 52), (1, 0, 120, 450))
        conv.instance_of = {}
        with self.assertRaisesRegex(ValueError, 'direct body parent'):
            compile_events(conv, [SimpleNamespace(name='ROOM', translation=(0, 0, 0))])

    def test_rotated_local_endpoints_legacy_and_invalid_values(self):
        base = 'ROPE_END_A -1 0 0\nROPE_END_B 1 0 0\n'
        legacy = rope_record(script.parse(base), 0, 0, (10, 20, 30), -1)
        self.assertFalse(legacy['extended'])
        self.assertEqual(struct.unpack_from('>6f', legacy['base'], 4), (9, 20, 30, 11, 20, 30))
        rotated = script.parse(base + 'ROPE_VERTICLE false\nOBJSTR OBJECT 0 0 0 0 0 0 0 0 1.5707963267948966 0 0 0 2 1 1\n')
        record = rope_record(rotated, 0, 0, (10, 20, 30), -1)
        points = struct.unpack_from('>6f', record['base'], 4)
        self.assertAlmostEqual(points[0], 10)
        self.assertAlmostEqual(points[1], 18)
        self.assertAlmostEqual(points[4], 22)
        for extra in ('ROPE_CAPTURE_RADIUS 0', 'ROPE_ORBIT_RADIUS nan',
                      'ROPE_ACROSS_DAMPENING -1', 'ROPE_ALONG_DAMPENING inf'):
            with self.assertRaises(ValueError):
                rope_record(script.parse(base + extra), 0, 0, (0, 0, 0), -1)
