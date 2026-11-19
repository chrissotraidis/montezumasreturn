"""Bounded native appearance profiles, including unsupported fade controls."""
import struct
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.formats import script
from n64.tools.mr64events import compile_events


class BodyAppearanceTests(unittest.TestCase):
    def compile(self, attributes):
        text = """
OBJECTS {
 ? {
  OBJECT_TYPE action_zone
  ENTER_ACTIONS {
   ? {
    ACTION {
     TYPE body_fadeaway
     %s
    }
    TARGETS {
     VISIBLE
    }
   }
  }
 }
 ? {
  ID VISIBLE
  OBJECT_TYPE body_object
  ENABLED false
 }
}
""" % attributes
        archive = SimpleNamespace(read=lambda _: text.encode())
        conv = SimpleNamespace(archive=archive, entries={'ROOM.RAT'},
                               library=script.Library(), instance_of={},
                               template_keys=set(), factory_specs=[], particle_specs=[])
        with patch('n64.tools.mr64events.compile_factories', return_value=(b'', {})), \
             patch('n64.tools.mr64particles.compile_particles', return_value=(b'', {})):
            raw, report, *_ = compile_events(conv, [SimpleNamespace(name='ROOM', translation=(0, 0, 0))])
        return raw, report

    def test_profiles_enable_the_resolved_disabled_target(self):
        for speed in ('-.5', '-0.15'):
            raw, report = self.compile('FADE_ATTRIBUTES 0 ' + speed + ' 0')
            self.assertEqual(report['unhandled'], {})
            self.assertEqual(raw[16 + 80 + 7] & 1, 0)
            action = 16 + 2 * 80
            self.assertEqual(raw[action + 8], 2)
            self.assertEqual(struct.unpack_from('>HH', raw, action + 16), (0, 1))
            self.assertEqual(struct.unpack_from('>H', raw, action + 28)[0], 1)

    def test_other_fades_remain_unhandled(self):
        for attrs in ('', '0 .05 0', '.1 -.5 0', '0 -.5 1',
                      '0 -.25 0', '0 nan 0', '0 -inf 0', '0 -.5', '0 -.5 0 1'):
            raw, report = self.compile('FADE_ATTRIBUTES ' + attrs if attrs else '')
            self.assertEqual(report['unhandled'], {'action body_fadeaway': 1})
            self.assertEqual(raw[16 + 160 + 8], 0)
