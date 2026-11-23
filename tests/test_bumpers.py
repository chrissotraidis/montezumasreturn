"""Synthetic bumper shape/response protocol and gameplay callback checks."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
class BumperTests(unittest.TestCase):
    def test_one_sided_geometry_response_actions_and_motion(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/'bumper_probe'
            sources=['host/bumper_probe.c','engine/events.c','engine/bodies.c','engine/player.c',
                     'engine/world.c','engine/actors.c','engine/combat.c']
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),*[str(ROOT/'n64'/s) for s in sources],'-o',str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertTrue(json.loads(result.stdout)['passed'])

    def test_unsupported_shapes_and_malformed_triangles_fail(self):
        from types import SimpleNamespace
        from src.formats import script
        from n64.tools.mr64bumpers import compile_bumpers
        for shape in ('SPHERE ( 0 0 0 1 )','TRIANGLE ( 0 0 0 0 0 0 0 0 0 )'):
            tree=script.parse('OBJECT_TYPE bumper\nSHAPE '+shape+'\nBUMPER_VELOCITY -6\n')
            conv=SimpleNamespace(event_trees=[tree],event_parents=[-1],event_instances=[0])
            with self.assertRaisesRegex(ValueError,'TRIANGLE|degenerate'):
                compile_bumpers(conv)

    def test_unsupported_bumper_path_fails(self):
        from types import SimpleNamespace
        from src.formats import script
        from n64.tools.mr64bumpers import compile_bumpers
        tree=script.parse('OBJECT_TYPE bumper\nPATH {\n TYPE imaginary_motion\n}\n')
        conv=SimpleNamespace(event_trees=[tree],event_parents=[-1],event_instances=[0],PATH_KINDS={})
        with self.assertRaisesRegex(ValueError,'unsupported bumper path'):
            compile_bumpers(conv)

    def test_validated_conveyor_parent_retains_moving_bumper(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        from src.formats import script
        from n64.tools.mr64conv import Converter
        from n64.tools.mr64bumpers import compile_bumpers
        parent=script.parse('''OBJECT_TYPE body_object
PATH {
 TYPE simple_conveyor
 CENTER_A 0 0 -3
 CENTER_B 0 0 3
 AXIS 1 0 0
 ROTATE_RADIUS .75
 MOVE_RADIUS .25
 POSITION -1.25
 VELOCITY .6
}
''')
        bumper=script.parse('OBJECT_TYPE bumper\nSHAPE TRIANGLE ( 0 0 0 0 0 1 1 0 0 )\nBUMPER_VELOCITY 6\n')
        conv=SimpleNamespace(event_trees=[parent,bumper],event_parents=[-1,0],event_instances=[0,1],
            event_rooms=[0,0],level=SimpleNamespace(rooms=[SimpleNamespace(name='ROOM')]),
            PATH_KINDS=Converter.PATH_KINDS,conveyor_path=Converter.conveyor_path)
        with patch('n64.tools.mr64bumpers.retail_numbers',return_value=('synthetic',lambda *args:0.1)):
            data,report=compile_bumpers(conv)
        self.assertEqual(data[:8],b'MR64BP01');self.assertEqual(report['moving'],1)
