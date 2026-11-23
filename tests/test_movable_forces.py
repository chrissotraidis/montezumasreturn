"""Null controllers stay physical without duplicating particle ownership."""
import json
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src.formats import script
from n64.tools.mr64events import compile_events

ROOT=Path(__file__).resolve().parents[1]


class MovableForceTests(unittest.TestCase):
    def test_force_gates_collision_ownership_and_additional_activity(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'movable'
            names=('player','world','bodies','events','actors','combat')
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/movable_force_probe.c'),
                *[str(ROOT/'n64/engine'/f'{n}.c') for n in names],'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],text=True,capture_output=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertTrue(json.loads(result.stdout.splitlines()[-1])['passed'])

    def test_null_actor_and_particle_subtree_use_separate_backends(self):
        text='''OBJECTS {
 ? {
  ID FLOAT
  OBJECT_TYPE intelligent_actor
  CONTROLLER_TYPE null
  MASS 10
  GRAVITY_AFFECTED false
 }
}'''
        product=script.parse('''OBJECT_TYPE intelligent_actor
CONTROLLER_TYPE null
ID PARTICLE
BODY_SUBOBJECTS {
 ? {
  OBJECT_TYPE intelligent_actor
  CONTROLLER_TYPE null
  ID CHILD
 }
}
''')
        room=SimpleNamespace(name='ROOM',translation=(0,0,0))
        root=('ROOM',0,'particle')
        spec=dict(product_key=root,reuse_key=None,room=room,product=product)
        pickup_root=('ROOM',0,'pickup')
        timed_root=('ROOM',0,'timed')
        pickup=dict(product_key=pickup_root,reuse_key=None,room=room,
            product=script.parse('OBJECT_TYPE intelligent_actor\nCONTROLLER_TYPE null\nID TOKEN\nCAN_PICKUP true\n'))
        timed=dict(product_key=timed_root,reuse_key=None,room=room,timed=True,
            product=script.parse('OBJECT_TYPE intelligent_actor\nCONTROLLER_TYPE null\nID CLOCK\nLIFETIME 3\n'))
        conv=SimpleNamespace(archive=SimpleNamespace(read=lambda _:text.encode()),
            entries={'ROOM.RAT'},library=script.Library(),instance_of={},
            template_keys={root,pickup_root,timed_root},factory_specs=[pickup,timed],
            particle_specs=[spec],object_skeletons={})
        with patch('n64.tools.mr64events.compile_factories',return_value=(b'',{})), \
             patch('n64.tools.mr64particles.compile_particles',return_value=(b'',{})):
            _,report,actors,*_=compile_events(conv,[room])
        self.assertEqual(report['actors'],['FLOAT','TOKEN','CLOCK'])
        self.assertEqual(struct.unpack_from('>H',actors,8)[0],3)
        self.assertEqual([actors[16+124*i+20] for i in range(3)],[3,3,4])
        self.assertEqual([actors[16+124*i+21]&8 for i in range(3)],[0,8,8])
        self.assertEqual(struct.unpack_from('>H',actors,16+22)[0]&1,0)
        self.assertIn((*root,0),conv.event_index)


if __name__=='__main__':unittest.main()
