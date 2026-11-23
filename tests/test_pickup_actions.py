"""Collection actions use the normal runtime trigger list."""
import struct
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src.formats import script
from n64.tools.mr64events import compile_events


def compile_fixture(extra=""):
    text='''OBJECTS {
 ? {
  ID TOKEN
  CAN_PICKUP true
  PICKUP_ACTIONS {
   ? {
    ACTION {
     TYPE disable
    }
    TARGETS {
     ? SENSOR
    }
   }
  }
  %s
 }
 ? {
  ID SENSOR
 }
}''' % extra
    conv=SimpleNamespace(archive=SimpleNamespace(read=lambda _:text.encode()),
                         entries={'ROOM.RAT'},library=script.Library(),instance_of={},
                         template_keys=set(),factory_specs=[],particle_specs=[])
    rooms=[SimpleNamespace(name='ROOM',translation=(0,0,0))]
    with patch('n64.tools.mr64events.compile_factories',return_value=(b'',{})), \
         patch('n64.tools.mr64particles.compile_particles',return_value=(b'',{})):
        return compile_events(conv,rooms)


class PickupActionTests(unittest.TestCase):
    def test_collection_retains_targeted_action(self):
        raw,report,*_=compile_fixture()
        self.assertEqual(report['unhandled'],{})
        self.assertEqual(report['actions'],1)
        self.assertEqual(struct.unpack_from('>HH',raw,16+52+2*4),(0,1))
        self.assertEqual(raw[16+2*80+8],3)  # ACT_DISABLE
        self.assertEqual(struct.unpack_from('>H',raw,16+2*80+28)[0],1)

    def test_mixed_callback_lists_fail_explicitly(self):
        with self.assertRaisesRegex(ValueError,'both trigger_actions and pickup_actions'):
            compile_fixture('TRIGGER_ACTIONS {\n ? {\n TYPE GAME\n CONTENTS POINTS\n VALUE 7\n }\n }')
