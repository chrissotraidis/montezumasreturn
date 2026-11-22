"""Authored light parameters through normal event entry and delayed actions."""
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src.formats import script
from n64.tools.mr64events import compile_events
from n64.tools.mr64lighting import compile_scene_lights

ROOT=Path(__file__).resolve().parents[1]

def message_fixture(*, fraction='.25',period='.5',target_kind='light',enabled=True,extra_target=''):
    actions=[]
    for delay,contents,params in [('0','SET_INTENSITY_FRACTION','INTENSITY_FRACTION '+fraction),
                                 ('.1','TARGET_INTENSITY_FRACTION','INTENSITY_FRACTION 1\nPERIOD '+period),
                                 ('.2','SET_INTENSITY_FRACTION','INTENSITY_FRACTION .5')]:
        actions.append('''? {
 ACTION {
  TYPE message
  DELAY %s
  MESSAGE_LIST {
   ? {
    TARGET light
    CONTENTS %s
    %s
   }
  }
 }
 TARGETS {
  ? LAMP
  %s
 }
}'''%(delay,contents,params,extra_target))
    text='''OBJECTS {
 ? {
  OBJECT_TYPE action_zone
  ZONE zone box ( -1 -1 -1 1 1 1 )
  ENTER_ACTIONS {
   %s
  }
 }
 ? {
  ID LAMP
  OBJECT_TYPE %s
  OBJSTR OBJECT 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1
  LIGHT_TYPE point
  LIGHT_INTENSITY 100
 }
}
'''%('\n'.join(actions),target_kind)
    archive=SimpleNamespace(read=lambda _:text.encode())
    conv=SimpleNamespace(archive=archive,entries={'ROOM.RAT'},library=script.Library(),
                         instance_of={},template_keys=set(),factory_specs=[],particle_specs=[])
    rooms=[SimpleNamespace(name='ROOM',translation=(0,0,0))]
    with patch('n64.tools.mr64events.compile_factories',return_value=(b'',{})), \
         patch('n64.tools.mr64particles.compile_particles',return_value=(b'',{})):
        events,report,*_=compile_events(conv,rooms,light_messages=enabled)
    lights=compile_scene_lights([dict(event=1,room=0,tree=conv.event_trees[1])],rooms,2) if target_kind=='light' else None
    return events,conv.light_messages,lights,report

class LightMessageTests(unittest.TestCase):
    def test_codec_and_explicit_legacy_default(self):
        events,parameters,lights,report=message_fixture()
        self.assertEqual(report['unhandled'],{})
        self.assertEqual(parameters[:16],b'MR64EM01'+struct.pack('>4H',3,2,3,0))
        self.assertEqual(struct.unpack_from('>HHff',parameters,16),(0,0,.25,0))
        self.assertEqual(struct.unpack_from('>HHff',parameters,28),(1,0,1,.5))
        self.assertEqual(struct.unpack_from('>HHff',parameters,40),(2,0,.5,0))
        legacy,missing,_,old=message_fixture(enabled=False)
        self.assertIsNone(missing)
        self.assertEqual(old['unhandled'],{'light/set_intensity_fraction':2,'light/target_intensity_fraction':1})
        self.assertEqual(legacy[:16+160],events[:16+160])

    def test_invalid_parameters_and_targets_reject(self):
        for fraction in ('nan','inf','-1','-1e-100','1e100','1e-100'):
            with self.subTest(fraction=fraction),self.assertRaises(ValueError):message_fixture(fraction=fraction)
        for period in ('0','-1','nan','inf','1e100','1e-100',''):
            with self.subTest(period=period),self.assertRaises(ValueError):message_fixture(period=period)
        with self.assertRaisesRegex(ValueError,'placed light targets'):message_fixture(target_kind='body_object')
        with self.assertRaisesRegex(ValueError,'placed light targets'):message_fixture(extra_target='? MISSING')

    def test_normal_dispatch_delay_fade_and_atomic_metadata(self):
        events,parameters,lights,_=message_fixture()
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);blobs=[path/n for n in ('events.bin','messages.bin','lights.bin')]
            for p,data in zip(blobs,(events,parameters,lights)):p.write_bytes(data)
            sources=['host/light_messages_probe.c','engine/events.c','engine/bodies.c','engine/world.c','engine/player.c',
                     'engine/scene_light_frames.c','engine/scene_lights.c','engine/lights.c']
            binary=path/'probe'
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                '-I'+str(ROOT/'n64/engine'),*[str(ROOT/'n64'/s) for s in sources],'-o',str(binary)],check=True)
            output=subprocess.check_output([str(binary),*map(str,blobs)],text=True)
        self.assertIn('ok compiled light messages',output)
