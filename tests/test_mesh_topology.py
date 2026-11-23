"""Synthetic T-junction topology, attributes and quantization boundaries."""
import math
import unittest
from n64.tools.mesh_topology import conform_triangles


def record(points, payload='wall'):
    return (points, [(p[0] * 3, p[1] * 5) for p in points], payload)


def area(triangle):
    a, b, c = triangle[0]
    return ((b[0] - a[0]) * (c[1] - a[1]) -
            (b[1] - a[1]) * (c[0] - a[0])) / 2


class MeshTopologyTests(unittest.TestCase):
    def test_shared_edge_is_split_and_uvs_interpolate(self):
        source = [record([(0., 0., 0.), (4., 0., 0.), (0., 4., 0.)]),
                  record([(0., 4., 0.), (2., 2., 0.), (4., 4., 0.)], 'other')]
        result = conform_triangles(source, 512)
        wall = [r for r in result if r[2] == 'wall']
        self.assertEqual(len(wall), 2)
        self.assertAlmostEqual(sum(map(area, wall)), 8)
        for points, values, _ in wall:
            self.assertIn((2., 2., 0.), points)
            self.assertEqual(values[points.index((2., 2., 0.))], (6., 10.))
            self.assertGreater(area((points, values, '')), 0)

    def test_multiple_edges_and_points_preserve_boundary(self):
        source = [record([(0., 0., 0.), (6., 0., 0.), (0., 6., 0.)])]
        for p in [(2., 0., 0.), (4., 0., 0.), (0., 3., 0.), (3., 3., 0.)]:
            source.append(record([p, p, p], 'markers'))
        result = [r for r in conform_triangles(source, 512) if r[2] == 'wall']
        self.assertEqual(len(result), 5)
        self.assertAlmostEqual(sum(map(area, result)), 18)
        self.assertTrue(all(area(r) > 0 for r in result))
        for p in [(2., 0., 0.), (4., 0., 0.), (0., 3., 0.), (3., 3., 0.)]:
            self.assertTrue(any(p in r[0] for r in result))

    def test_source_precision_tolerance_without_packed_grid_snapping(self):
        base = record([(0., 0., 0.), (4., 0., 0.), (0., 4., 0.)])
        close = (2., 2. + 3e-6, 0.)
        off = (1., 3. + 2e-4, 0.)
        result = conform_triangles([base, record([close] * 3, 'close'), record([off] * 3, 'off')], 512)
        wall = [r for r in result if r[2] == 'wall']
        self.assertEqual(len(wall), 2)
        self.assertTrue(any(close in r[0] for r in wall))
        self.assertFalse(any(off in r[0] for r in wall))

    def test_quantized_duplicates_and_repeated_runs_are_stable(self):
        source = [record([(0., 0., 0.), (4., 0., 0.), (0., 4., 0.)]),
                  record([(2., 2., 0.)] * 3, 'a'),
                  record([(2. + 1e-8, 2. - 1e-8, 0.)] * 3, 'b')]
        result = conform_triangles(source, 512)
        self.assertEqual(sum(r[2] == 'wall' for r in result), 2)
        self.assertEqual(result, conform_triangles(result, 512))
        self.assertEqual(result, conform_triangles(source, 512))

    def test_invalid_positions_and_scale_fail(self):
        for scale in [0, -1, math.inf, math.nan]:
            with self.assertRaises(ValueError):
                conform_triangles([], scale)
        with self.assertRaises(ValueError):
            conform_triangles([record([(math.nan, 0, 0)] * 3)], 512)


class MeshPackingTests(unittest.TestCase):
    def test_cross_material_edges_keep_parent_uv_color_and_legacy_bytes(self):
        from PIL import Image
        from n64.tools.mr64conv import Converter, NO_TEXTURE, pack_batches
        from src.formats.temple import Vertex, Face, Surface
        converter = Converter.__new__(Converter)
        converter.images = [('SYNTH', Image.new('RGBA', (32, 32)))]
        converter.texture = lambda name: 0 if name else NO_TEXTURE
        vertices = [Vertex((0., 0., 0.), (0., 0.)), Vertex((4., 0., 0.), (1., 0.)),
                    Vertex((0., 4., 0.), (0., 1.)), Vertex((2., 2., 0.), (99., 99.)),
                    Vertex((4., 4., 0.), (100., 100.))]
        faces = [Face((0, 1, 2), -1, Surface(texture='SYNTH', ambient=1, diffuse=0)),
                 Face((2, 3, 4), -1, Surface(color=(1, 0, 0), ambient=1, diffuse=0))]
        before, original_count = converter.batches(vertices, faces, 16)
        legacy = []
        after, repaired_count = converter.batches(vertices, faces, 16, conform=True, legacy_out=legacy)
        self.assertEqual((original_count, repaired_count), (2, 3))
        self.assertEqual(pack_batches(before), pack_batches(legacy))
        parent = next(chunk for chunk in after if chunk[0] == 0)
        point = next(v for v in parent[1] if v[0] == (32, 32, 0))
        self.assertEqual(point[1:], (0xFFFFFFFF, (512, 512)))
        other = next(chunk for chunk in after if chunk[0] == NO_TEXTURE)
        self.assertTrue(all(v[1] == 0xFF0000FF for v in other[1]))
        self.assertEqual(after, converter.batches(vertices, faces, 16, conform=True)[0])

    def test_rebatching_respects_gpu_cache_and_level_payload_offsets(self):
        from PIL import Image
        from n64.tools.mr64conv import Converter, CACHE, pack_prepared, pack_batches
        from src.formats.temple import Room, Level
        import struct
        prepared = [([(i * 2., 0., 0.), (i * 2. + 1, 0., 0.), (i * 2., 1., 0.)],
                     [(0., 0.), (1024., 0.), (0., 1024.)], (0, 0xFFFFFFFF)) for i in range(100)]
        chunks = pack_prepared(prepared, 16)
        self.assertEqual(sum(len(t) for _, _, t in chunks), 100)
        self.assertTrue(all(len(v) <= CACHE for _, v, _ in chunks))
        self.assertTrue(all(max(index for t in triangles for index in t) < len(vertices)
                            for _, vertices, triangles in chunks))
        self.assertEqual(pack_batches(chunks), pack_batches(pack_prepared(prepared, 16)))
        converter = Converter.__new__(Converter)
        converter.images = [('SYNTH', Image.new('RGBA', (32, 32)))]
        converter.level = Level((Room('ONE', (0, 0, 0), ('TWO', None, None, None, None, None)),
                                 Room('TWO', (10, 0, 0), (None, 'ONE', None, None, None, None))), {})
        records = [((0, 0, 0), (200, 1, 0), (0, 0, 0, 0, 0, 1), 16, chunks, 100, 100)] * 2
        payloads = [(bytes([i + 1]) * 56, bytes([i + 3]) * 44) for i in range(2)]
        data, stats = converter._pack_level(records, payloads)
        for i, payload in enumerate(payloads):
            at = 12 + 12 + 108 * i
            self.assertEqual(data[at:at + 8].rstrip(b'\0'), ['ONE', 'TWO'][i].encode())
            draw, collision, count, zones, zone_count = struct.unpack_from('>5I', data, at + 88)
            self.assertEqual(draw % 8, 0)
            self.assertEqual((count, zone_count), (1, 1))
            self.assertEqual(data[collision:collision + 56], payload[0])
            self.assertEqual(data[zones:zones + 44], payload[1])
            self.assertEqual(stats[i]['drawn'], 100)

    def test_render_tessellation_keeps_save_identity_but_logic_changes_do_not(self):
        from n64.tools.mr64conv import save_asset_signature
        from pathlib import Path
        import tempfile
        import zlib
        names = ('level', 'objects', 'events', 'actors', 'animations', 'animprog', 'gameplay',
                 'portals', 'factories', 'particles', 'combat')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in names:
                (root / f'{name}.bin').write_bytes(name.encode())
            optional = dict(swimming=b'water', inventory=b'keys', bumpers=b'launch')
            expected = zlib.crc32(b''.join(n.encode() for n in names) + b'waterkeyslaunch')
            original = save_asset_signature(root, **optional)
            self.assertEqual(original, expected)
            lit=save_asset_signature(root,scene_lights=b'lights',light_messages=b'period .5',**optional)
            self.assertNotEqual(lit,original)
            self.assertNotEqual(lit,save_asset_signature(root,scene_lights=b'lights',light_messages=b'period 1',**optional))
            self.assertNotEqual(lit,save_asset_signature(root,scene_lights=b'lights',light_messages=b'period .5',particle_lights=b'pooled keys',**optional))
            self.assertNotEqual(lit,save_asset_signature(root,scene_lights=b'other lights',light_messages=b'period .5',**optional))
            with self.assertRaises(ValueError):save_asset_signature(root,scene_lights=b'lights',**optional)
            self.assertNotEqual(save_asset_signature(root, forces=b'point field', **optional), original)
            (root / 'level.bin').write_bytes(b'new display triangulation and offsets')
            self.assertNotEqual(save_asset_signature(root, **optional), original)
            self.assertEqual(save_asset_signature(root, canonical_level=b'level', **optional), original)
            self.assertNotEqual(save_asset_signature(root, canonical_level=b'changed collision', **optional), original)
            (root / 'events.bin').write_bytes(b'changed rules')
            self.assertNotEqual(save_asset_signature(root, canonical_level=b'level', **optional), original)
