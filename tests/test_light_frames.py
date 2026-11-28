"""Meshless scene lights retain their normal object and attachment frames."""
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'n64/tools'))
from mr64conv import Converter
from src.formats import script


class LightFrameTests(unittest.TestCase):
    def converter(self, text):
        archive = SimpleNamespace(entries=[SimpleNamespace(name='ANCHOR.VRX')],
                                  read=lambda _: text.encode())
        conv = Converter.__new__(Converter)
        conv.archive = archive
        conv.library = script.Library(archive)
        conv.entries = {'ROOM.RAT'}
        conv.level = SimpleNamespace(rooms=[SimpleNamespace(name='ROOM', translation=(10, 20, 30))])
        conv.instance_of = {}
        conv.warnings = []
        conv.model_nodes = lambda _: [(-1, (1, 0, 0, 0, 1, 0, 0, 0, 1), (0, 3, 0), 1, False, 0, [])]
        conv.model_collision = lambda _, *, row_basis=False: b''
        return conv

    def test_root_and_nested_lights_keep_placement_paths_and_activity(self):
        text = '''OBJECTS {
 ? {
  OBJECT_TYPE light
  OBJSTR OBJECT 1 2 3 0 0 0 0 0 0 0 0 0 .5 .5 .5
  PATH {
   TYPE uniform_rotation
   ANGULAR_VELOCITY 2
   AXIS 0 1 0
  }
 }
 ? {
  OBJECT_TYPE body_object
  OBJSTR OBJECT 4 5 6 0 0 0 0 0 0 0 0 0 1 1 1
  ADDITIONAL_ACTIVE_ROOMS {
   ? ROOM
  }
  BODY_SUBOBJECTS {
   ? {
    OBJECT_TYPE light
    OBJSTR OBJECT -1 -2 -3 0 0 0 0 0 0 0 0 0 1 1 1
   }
   ? {
    OBJECT_TYPE point_sound
   }
  }
 }
}
'''
        legacy = self.converter(text)
        old, _ = legacy.objects()
        explicit, _ = self.converter(text).objects(preserve_light_frames=False)
        self.assertEqual(old, explicit)
        self.assertNotIn(('ROOM', 0), legacy.instance_of)
        self.assertNotIn(('ROOM', 1, 0), legacy.instance_of)
        conv = self.converter(text)
        data, report = conv.objects(preserve_light_frames=True)
        self.assertEqual(report['instances'], 3)
        self.assertEqual(conv.instance_of, {('ROOM', 0): 0, ('ROOM', 1): 1, ('ROOM', 1, 0): 2})
        base = 16 + 24 * report['models']
        self.assertEqual(struct.unpack_from('>3f', data, base + 8), (11, 22, 33))
        self.assertEqual(struct.unpack_from('>3f', data, base + 32), (.5, .5, .5))
        self.assertEqual(struct.unpack_from('>II', data, base + 44), (1, 2))
        self.assertEqual(struct.unpack_from('>I3f', data, base + 2 * 288 + 4), (2 << 16, -1, -2, -3))
        masks = struct.unpack_from('>I', data, 12)[0]
        self.assertEqual(struct.unpack_from('>3Q', data, masks), (0, 1, 1))
        restored, _ = conv.objects()
        self.assertEqual(restored, old)
        self.assertEqual(conv.instance_of, legacy.instance_of)

    def test_bone_attached_light_keeps_existing_attachment_encoding(self):
        text = '''OBJECTS {
 ? {
  OBJECT_TYPE body_object
  BODY ANCHOR
  BODY_SUBOBJECT_BODY_PART JOINT
  BODY_SUBOBJECTS {
   ? {
    OBJECT_TYPE light
    OBJSTR OBJECT 1 0 0 0 0 0 0 0 0 0 0 0 1 1 1
   }
  }
 }
}
'''
        model = SimpleNamespace(nodes=[SimpleNamespace(part='JOINT')])
        conv = self.converter(text)
        with patch('src.formats.model.parse_model', return_value=model):
            data, report = conv.objects(preserve_light_frames=True)
        self.assertEqual(report['missing_models'], {})
        self.assertEqual(report['instances'], 2)
        self.assertEqual(conv.instance_of[('ROOM', 0, 0)], 1)
        base = 16 + 24 * report['models'] + 288
        self.assertEqual(struct.unpack_from('>I', data, base + 4)[0], (1 << 16) | (1 << 2))
        # Existing attachment export must remain identical for this case.
        with patch('src.formats.model.parse_model', return_value=model):
            legacy, _ = self.converter(text).objects()
        self.assertEqual(data, legacy)
