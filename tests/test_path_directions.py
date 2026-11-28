"""Authored direction and reversal are independent path controls."""
from pathlib import Path
import json
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from n64.tools.mr64conv import Converter
from n64.tools.mr64events import compile_events
from src.formats import script

ROOT=Path(__file__).resolve().parents[1]


class PathDirectionTests(unittest.TestCase):
    def test_initial_and_nested_direction_flags(self):
        c=Converter.__new__(Converter)
        for word,flag in [('forward',0),('forwards',0),('BACKWARD',16),('backwards',16)]:
            props={'path:type':['linear'],'path:direction':[word],
                   'path:child:type':['uniform_rotation'],'path:child:direction':['forward']}
            paths=c.path(props,'ROOM')
            self.assertEqual(paths[0][1],1|flag)
            self.assertEqual(paths[1][1],1)
        self.assertEqual(c.path({'path:type':['bounce']},'ROOM')[0][1],1)
        for words in [[],['sideways'],['forward','backward']]:
            with self.assertRaisesRegex(ValueError,'invalid path direction'):
                c.path({'path:type':['bounce'],'path:direction':words},'ROOM')

    def test_four_clock_skull_keeps_legacy_motion_and_reports_omitted_rocking(self):
        converter=Converter.__new__(Converter)
        converter.warnings=[]
        kinds=("linear_sin","bounce","uniform_rotation","rocking_rotation")
        props={"path:"+depth*"child:"+"type":[kind] for depth,kind in enumerate(kinds)}
        self.assertEqual([p[0] for p in converter.path(props,"ROOM")],[3,4,2])
        self.assertEqual(converter.warnings,["ROOM: fourth rocking rotation omitted from skull path"])
        props["path:child:child:child:type"]=["linear"]
        with self.assertRaisesRegex(ValueError,"three clock slots"):
            converter.path(props,"ROOM")

    def test_five_clocks_keep_the_two_child_phases_and_rates(self):
        c=Converter.__new__(Converter)
        kinds=("bounce","linear_sin","linear_sin","linear_sin","uniform_rotation")
        props={}
        for i,kind in enumerate(kinds):
            prefix="path:"+"child:"*i
            props.update({prefix+"type":[kind],prefix+"angular_position":[str(i+.5)],
                          prefix+"angular_velocity":[str(2*i+1)]})
        paths=c.path(props,"ROOM")
        self.assertEqual(len(paths),3)
        for record,kind,first,second in ((paths[1],9,1,2),(paths[2],10,3,4)):
            fields=struct.unpack(">II13fI",record)
            self.assertEqual((fields[0],fields[3],fields[4],fields[10],fields[11]),
                             (kind,2*first+1,first+.5,2*second+1,second+.5))
        props["path:child:child:direction"]=["backward"]
        with self.assertRaisesRegex(ValueError,"three clock slots"):
            c.path(props,"ROOM")

    def test_conveyor_retains_independent_rotation_and_direction(self):
        props={f'path:{k}':v.split() for k,v in dict(rotate_radius='1',move_radius='1',
            position='0',velocity='1',center_a='0 0 -2',center_b='0 0 2',axis='0 1 0',
            direction='backward',rotate='false').items()}
        raw=Converter.conveyor_path(props,'path:','ROOM')
        self.assertEqual(struct.unpack_from('>II',raw),(7,17))

    def test_reverse_has_distinct_wire_message(self):
        for word,code in [('dir_forward',3),('dir_backward',4),('dir_reverse',14)]:
            text='''OBJECTS {
 ? {
  OBJECT_TYPE action_zone
  ENTER_ACTIONS {
   ? {
    TYPE object
    ACTION {
     TYPE message
     MESSAGE_LIST {
      ? {
       TARGET path
       CONTENTS %s
      }
     }
    }
    TARGETS {
     MOVER
    }
   }
  }
 }
 ? {
  OBJECT_TYPE body_object
  ID MOVER
 }
}''' % word
            archive=SimpleNamespace(read=lambda _:text.encode())
            c=SimpleNamespace(archive=archive,entries={'ROOM.RAT'},library=script.Library(),
                instance_of={},template_keys=set(),factory_specs=[],particle_specs=[])
            with patch('n64.tools.mr64events.compile_factories',return_value=(b'',{})), \
                 patch('n64.tools.mr64particles.compile_particles',return_value=(b'',{})):
                raw,report,*_=compile_events(c,[SimpleNamespace(name='ROOM',translation=(0,0,0))])
            self.assertEqual(report['unhandled'],{})
            self.assertEqual(raw[16+2*80+20:16+2*80+22],bytes((1,code)))

    def test_runtime_direction_messages_and_resets(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'directions'
            names=('player','world','bodies','events','actors','combat')
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/path_direction_probe.c'),
                *[str(ROOT/'n64/engine'/f'{n}.c') for n in names],'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],text=True,capture_output=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            self.assertTrue(json.loads(result.stdout.splitlines()[-1])['passed'])
