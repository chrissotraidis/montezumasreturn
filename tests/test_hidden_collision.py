"""Invisible collision meshes retain geometry without gaining draw batches."""
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'n64/tools'))
from mr64conv import Converter, NO_TEXTURE
from src.formats import script

MODEL = (b'ObjectBegin pad 0 0 0 2\nVertex 0 0 0 UV 0 0\n'
         b'Vertex 0 0 1 UV 0 1\nVertex 1 0 0 UV 1 0\nTriangle 1 2 3 0\n'
         b'ObjectEnd\nClumpBegin\nObject pad\nClumpEnd\nModelEnd\n')


class HiddenCollisionTests(unittest.TestCase):
    def convert(self, text):
        raw = {'ROOM.RAT': text.encode(), 'SHELL.VRX': MODEL}
        archive = SimpleNamespace(entries=[SimpleNamespace(name=n) for n in raw], read=raw.__getitem__)
        c = Converter.__new__(Converter)
        c.archive = archive; c.library = script.Library(archive); c.entries = set(raw)
        c.level = SimpleNamespace(rooms=[SimpleNamespace(name='ROOM', translation=(10, 20, 30))])
        c.warnings = []; c.texture = lambda _: NO_TEXTURE; c.images = []
        data, report = c.objects()
        return c, data, report

    def instance(self, data, i):
        models = struct.unpack_from('>H', data, 8)[0]
        return 16 + 24 * models + 288 * i

    def model(self, data, instance):
        index = struct.unpack_from('>h', data, self.instance(data, instance))[0]
        return struct.unpack_from('>8sHHIII', data, 16 + 24 * index)

    def test_hidden_solid_keeps_parent_scale_path_and_triangles(self):
        c, data, report = self.convert('''OBJECTS {
 ? {
  BODY dummy
  PATH {
   TYPE uniform_rotation
   ANGULAR_VELOCITY 1
   AXIS 0 1 0
  }
  BODY_SUBOBJECTS {
   ? {
    BODY SHELL
    BODY_VISIBLE false
    BODY_COLLIDE true
    OBJSTR OBJECT 1 2 3 0 0 0 0 0 0 0 0 0 .75 .75 .75
   }
  }
 }
}''')
        self.assertEqual(report['instances'], 2)
        self.assertEqual(c.instance_of[('ROOM', 0, 0)], 1)
        parent = self.instance(data, 0)
        self.assertEqual(struct.unpack_from('>I',data,parent+44)[0], 1)
        self.assertEqual(struct.unpack_from('>II4f',data,parent+48), (2,1,0,1,0,0))
        offset = self.instance(data, 1)
        self.assertEqual(struct.unpack_from('>I3f', data, offset + 4), (65537, 1, 2, 3))
        self.assertEqual(struct.unpack_from('>3f', data, offset + 32), (.75, .75, .75))
        name, nodes, _, node_offset, triangles, count = self.model(data, 1)
        self.assertEqual(name.rstrip(b'\0'), b'SHELL')
        self.assertEqual(count, 1)
        self.assertEqual(data[triangles:triangles+36], struct.pack('>9f', 0,0,0, 0,0,1, 1,0,0))
        self.assertTrue(all(struct.unpack_from('>H', data, node_offset + 64*i + 2)[0] == 0 for i in range(nodes)))

    def test_sprite_mode_belongs_to_each_placed_body_and_preserves_save_identity(self):
        objects = "OBJECTS {\n" + "\n".join(
            "? {\n BODY SHELL\n OBJECT_TYPE body_object\n BODY_SPRITE_MODE " + mode + "\n}"
            for mode in ("off", "on", "off")) + "\n}"
        converter, data, report = self.convert(objects)
        _, original, _ = self.convert(objects.replace("MODE on", "MODE off"))
        self.assertEqual(report["models"], 1)
        self.assertEqual(report["sprite_instances"], 1)
        self.assertEqual(converter._identity_objects, original)
        self.assertEqual(data, original + bytes([2]) + bytes(7))

    def test_visible_and_hidden_uses_do_not_share_draw_batches(self):
        for hidden_first in (False, True):
            uses = ['BODY_VISIBLE true', 'BODY_VISIBLE false']
            if hidden_first: uses.reverse()
            _, data, report = self.convert('OBJECTS {\n' + '\n'.join(
                '? {\n BODY SHELL\n BODY_COLLIDE true\n '+v+'\n}' for v in uses) + '\n}')
            self.assertEqual(report['models'], 2)
            for i, use in enumerate(uses):
                _, nodes, _, offset, _, triangles = self.model(data, i)
                batches = sum(struct.unpack_from('>H',data,offset+64*n+2)[0] for n in range(nodes))
                self.assertEqual(triangles, 1)
                self.assertEqual(batches > 0, use.endswith('true'))

    def test_hidden_nonsolid_stays_absent_and_hidden_sphere_survives(self):
        c, data, report = self.convert('''OBJECTS {
 ? {
  BODY SHELL
  BODY_VISIBLE false
  BODY_COLLIDE false
 }
 ? {
  BODY dummy
  BODY_VISIBLE false
  BODY_SPHERE_COLLIDE true
  RADIUS .75
 }
}''')
        self.assertNotIn(('ROOM', 0), c.instance_of)
        self.assertEqual(report['instances'], 1)
        self.assertEqual(struct.unpack_from('>I',data,self.instance(data,0)+4)[0], 2 | (75<<8))
        self.assertEqual(self.model(data,0)[-1], 0)
