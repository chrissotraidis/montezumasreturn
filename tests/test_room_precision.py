"""Synthetic static-room precision, range and legacy snapshot identity."""
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from n64.tools import mr64conv
from src.formats.temple import Room, Level, Mesh, Vertex, Face, Surface


class RoomPrecisionTests(unittest.TestCase):
    def fixture(self):
        mesh = Mesh((Vertex((.00075, 0., 0.), (0., 0.)),
                     Vertex((1.00075, 0., 0.), (1., 0.)),
                     Vertex((.00075, 1., 0.), (0., 1.))),
                    (Face((0, 1, 2), -1, Surface(ambient=1, diffuse=0)),), (), None)
        converter = mr64conv.Converter.__new__(mr64conv.Converter)
        converter.archive = SimpleNamespace(read=lambda name: b'fixture')
        converter.level = Level((Room('SYNTH', (10., 20., 30.), (None,) * 6),), {})
        converter.images = []
        converter.texture = lambda name: mr64conv.NO_TEXTURE
        converter._legacy_room_chunks = {}
        converter._legacy_room_scales = {}
        converter.inputs = {}; converter.warnings = []
        converter.objects = lambda: (b'objects', {})
        converter.collision = lambda room: b'C' * 56
        converter.force_zones = lambda room: b'Z' * 44
        converter.portals = lambda: b'portals'
        return converter, mesh

    def test_precision_improves_without_exceeding_vertex_range(self):
        converter, mesh = self.fixture()
        with patch.object(mr64conv, 'parse_static_vrx', return_value=mesh):
            record = converter.room(converter.level.rooms[0])
        scale, chunks = record[3:5]
        first = chunks[0][1][0][0][0] / scale
        legacy_scale = converter._legacy_room_scales['SYNTH']
        legacy_first = converter._legacy_room_chunks['SYNTH'][0][1][0][0][0] / legacy_scale
        self.assertLess(abs(first - .00075), abs(legacy_first - .00075))
        self.assertLessEqual(abs(first - .00075), .5 / scale)
        large = Mesh(tuple(Vertex(tuple(c * 100 for c in v.xyz), v.uv) for v in mesh.vertices),
                     mesh.faces, (), None)
        with patch.object(mr64conv, 'parse_static_vrx', return_value=large):
            large_record = converter.room(converter.level.rooms[0])
        self.assertLess(large_record[3], scale)
        for _, vertices, _ in large_record[4]:
            self.assertTrue(all(abs(c) <= 32000 for vertex in vertices for c in vertex[0]))

    def test_render_precision_keeps_legacy_identity_and_collision(self):
        outputs = []
        for cap in (512, 1024):
            converter, mesh = self.fixture()
            with tempfile.TemporaryDirectory() as directory:
                with patch.object(mr64conv, 'ROOM_MAX_SCALE', cap), \
                     patch.object(mr64conv, 'parse_static_vrx', return_value=mesh):
                    converter.write(Path(directory) / 'output', viewer_only=True)
                data = (Path(directory) / 'output/level.bin').read_bytes()
                collision, count, zones, zone_count = struct.unpack_from('>4I', data, 12 + 92)
                self.assertEqual((count, zone_count), (1, 1))
                self.assertEqual(data[collision:collision + 56], b'C' * 56)
                self.assertEqual(data[zones:zones + 44], b'Z' * 44)
                outputs.append((data, converter._identity_level))
        self.assertNotEqual(outputs[0][0], outputs[1][0])
        self.assertEqual(outputs[0][1], outputs[1][1])
        self.assertEqual(outputs[0][0][:12 + 80], outputs[1][0][:12 + 80])


if __name__ == '__main__':
    unittest.main()
