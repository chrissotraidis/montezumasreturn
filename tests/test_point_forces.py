"""Synthetic force metadata and native death-onset message compilation."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import struct
import subprocess
import tempfile
import unittest
from src.formats import script
from n64.tools.mr64forces import compile_forces
from n64.tools.mr64events import compile_events
from n64.tools.mr64factory import discover

ROOT=Path(__file__).resolve().parents[1]
class PointForceTests(unittest.TestCase):
    def test_static_field_gate_has_explicit_typed_binding(self):
        conv=SimpleNamespace(event_trees=[script.parse('OBJECT_TYPE force_zone\nFORCE_FIELD {\n FIELD_TYPE directional\n}\n')],
                             event_parents=[-1],static_force_zones={('ROOM',0):(4,2)},event_index={('ROOM',0):0})
        raw,report=compile_forces(conv)
        self.assertEqual(raw[:8],b'MR64FZ02')
        self.assertEqual(struct.unpack_from('>4H',raw,16),(0,2,4,2))
        self.assertEqual(raw[24:],bytes(12))
        self.assertEqual(report['gates'],[dict(event=0,room=4,zone=2)])
        conv.force_spheres = {('ROOM',0): (1., 2., 3., 21.)}
        raw, report = compile_forces(conv)
        self.assertEqual(raw[:8], b'MR64FZ04')
        self.assertEqual(struct.unpack_from('>HHI', raw, 8), (1, 20, 1))
        self.assertEqual(struct.unpack_from('>HH4f', raw, 36), (4, 2, 1., 2., 3., 21.))
        self.assertEqual(report['spherical_falloffs'], 1)

    def test_additional_room_uses_the_original_field_event(self):
        key = ("ROOM", 0)
        conv = SimpleNamespace(event_trees=[script.parse("OBJECT_TYPE force_zone")],
                               event_parents=[-1], event_index={key: 0},
                               static_force_zones={key: (4, 2)},
                               additional_force_gates=[(key, 7, 1)])
        raw, report = compile_forces(conv)
        self.assertEqual(raw[:8], b"MR64FZ03")
        self.assertEqual(struct.unpack_from(">4H", raw, 16), (0, 2, 4, 2))
        self.assertEqual(struct.unpack_from(">4H", raw, 36), (0, 3, 7, 1))
        self.assertTrue(report["gates"][1]["additional"])

    def test_timed_product_reserves_die_action_sites_and_rejects_unbounded_motion(self):
        template='''OBJECT_TYPE factory
ID SPAWNER
FACTORY_PERIOD 0
FACTORY_PRODUCT OBJECT 0 0 0 0 %s 0 0 0 0 0 0 0 1 1 1
FACTORY_PRODUCT_ATTRIBS {
 OBJECT_TYPE body_object
 LIFETIME %s
 BODY_SUBOBJECTS {
  ? {
   OBJECT_TYPE force_zone
  }
 }
}
'''
        producer=script.parse('''DIE_ACTIONS {
 ? {
  ACTION {
   TYPE message
   MESSAGE_LIST {
    ? {
     TARGET factory
     CONTENTS produce
    }
   }
  }
  TARGETS {
   ? SPAWNER
  }
 }
}
''')
        room=SimpleNamespace(name='ROOM');conv=SimpleNamespace(library=script.Library())
        for velocity,life in [('0','1'),('0','0'),('0','nan'),('1','1')]:
            trees=[(room,('ROOM',0),script.parse(template%(velocity,life)))]
            trees.extend((room,('ROOM',n),producer) for n in (1,2))
            with patch('n64.tools.mr64factory.scene_trees',return_value=trees):
                if velocity=='0' and life=='1':
                    discover(conv)
                    self.assertEqual(len(conv.factory_specs),2)
                    self.assertTrue(all(s['timed'] for s in conv.factory_specs))
                    self.assertEqual(conv.factory_deferred,[])
                else:
                    with self.assertRaises(ValueError):discover(conv)

    def field(self,kind='point_radial',zone='box'):
        return script.parse('''OBJECT_TYPE force_zone
ZONE zone %s ( -4 -4 -4 4 4 4 )
FORCE_FIELD {
 FIELD_TYPE %s
 EFFECT_TYPE acceleration
 POSITION 0 -1 0
 MAGNITUDE 100
 FALLOFF true
}
'''%(zone,kind))

    def test_point_field_metadata_and_explicit_unsupported_profiles(self):
        conv=SimpleNamespace(event_trees=[script.parse('OBJECT_TYPE body_object'),self.field()],
                             event_parents=[-1,0],event_instances=[1,2])
        raw,report=compile_forces(conv)
        self.assertEqual(raw[:8],b'MR64FZ01')
        self.assertEqual(struct.unpack_from('>HH',raw,8),(1,20))
        self.assertEqual(struct.unpack_from('>HH4f',raw,16),(1,1,0,-1,0,100))
        self.assertEqual(len(report['fields']),1)
        for kind,zone in [('axis_radial','box'),('point_radial','sphere')]:
            conv.event_trees[1]=self.field(kind,zone)
            with self.assertRaises(ValueError):compile_forces(conv)
        conv.event_trees[1]=self.field();conv.event_instances[1]=-1
        with self.assertRaises(ValueError):compile_forces(conv)

    def test_die_factory_message_compiles_at_death_onset(self):
        text='''OBJECTS {
 ? {
  ID GUARD
  OBJECT_TYPE body_object
  DIE_ACTIONS {
   ? {
    ACTION {
     TYPE message
     MESSAGE_LIST {
      ? {
       TARGET factory
       CONTENTS produce
      }
     }
    }
    TARGETS {
     ? SPAWNER
    }
   }
  }
 }
 ? {
  ID SPAWNER
  OBJECT_TYPE factory
 }
}
'''
        conv=SimpleNamespace(archive=SimpleNamespace(read=lambda _:text.encode()),entries={'ROOM.RAT'},
                             library=script.Library(),instance_of={},template_keys=set(),factory_specs=[],particle_specs=[])
        with patch('n64.tools.mr64events.compile_factories',return_value=(b'',{})),patch('n64.tools.mr64particles.compile_particles',return_value=(b'',{})):
            raw,report,*_=compile_events(conv,[SimpleNamespace(name='ROOM',translation=(0,0,0))])
        self.assertEqual(report['unhandled'],{})
        self.assertEqual(struct.unpack_from('>HH',raw,16+52+5*4),(0,1))
        action=16+2*80
        self.assertEqual(raw[action+20:action+22],bytes([4,8]))
        self.assertEqual(struct.unpack_from('>H',raw,action+28)[0],1)

    def test_production_event_force_queries(self):
        with tempfile.TemporaryDirectory() as temp:
            binary=Path(temp)/'point-force'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/point_force_probe.c'),
                            *[str(ROOT/'n64/engine'/f'{name}.c') for name in ['events','bodies','world','player']],
                            '-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertIn('point force synthetic failures=0',result.stdout)
