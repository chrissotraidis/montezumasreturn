"""Capsule path records, explicit unsupported profiles and native checker guards."""
from copy import deepcopy
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from n64.tools.mr64conv import Converter

ROOT = Path(__file__).resolve().parents[1]


class ConveyorTests(unittest.TestCase):
    def profile(self):
        return {'path:type': ['simple_conveyor'], 'path:rotate_radius': ['1'],
                'path:move_radius': ['1'], 'path:position': ['0'], 'path:velocity': ['2'],
                'path:axis': ['0', '0', '1'], 'path:center_a': ['-3', '0', '0'],
                'path:center_b': ['3', '0', '0']}

    def test_record_and_explicit_unsupported_inputs(self):
        conv = SimpleNamespace(warnings=[], conveyor_path=Converter.conveyor_path)
        raw, = Converter.path(conv, self.profile(), 'SYNTH')
        self.assertEqual(len(raw), 64)
        self.assertEqual(struct.unpack_from('>II4f', raw), (7, 9, 1, 1, 0, 2))
        self.assertEqual(conv.warnings, [])
        for key, value in [('rotate_radius',['0']), ('move_radius',['-1']), ('axis',['0','0','0']),
                           ('axis',['1','0','0']), ('center_b',['-3','0','0']),
                           ('position',['nan']), ('velocity',['inf']), ('center_a',['0']),
                           ('rotate',['sometimes']), ('orient_along_length',['sometimes']), ('end_stop',['true'])]:
            props = deepcopy(self.profile());props['path:'+key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                Converter.path(conv, props, 'SYNTH')

    def test_unequal_phase_and_translation_radii_keep_their_separate_values(self):
        conv=SimpleNamespace(warnings=[],conveyor_path=Converter.conveyor_path)
        props=self.profile();props['path:move_radius']=['.1']
        raw,=Converter.path(conv,props,'SYNTH')
        rotate,move=struct.unpack_from('>2f',raw,8)
        self.assertEqual(rotate,1)
        self.assertAlmostEqual(move,.1)

    def test_production_clock_rotation_wrap_and_inactive_room(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp);binary = tmp/'probe'
            subprocess.run(['clang','-std=c2x','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'), str(ROOT/'n64/host/conveyor_probe.c'),
                            *[str(ROOT/'n64/engine'/(n+'.c')) for n in ('bodies','world','player')],
                            '-o',str(binary)],check=True)
            raw = bytearray(288)
            struct.pack_into('<3f',raw,32,1,1,1)
            struct.pack_into('<I',raw,44,1)
            record = Converter.conveyor_path(self.profile(),'path:','SYNTH')
            struct.pack_into('<16I',raw,48,*struct.unpack('>16I',record))
            struct.pack_into('<9f',raw,240,1,0,0,0,1,0,0,0,1)
            path = tmp/'instance.bin';path.write_bytes(raw)
            result = subprocess.run([str(binary),str(path)],input='0 .016 0\n1 .016 1\n2 .016 0\n3 .016 1\n4 .016 3\n5 .016 4\n6 .016 2\n7 .016 -1\n',
                                    text=True,capture_output=True,check=True)
            import csv,io,math
            rows = list(csv.DictReader(io.StringIO(result.stdout)))
            self.assertEqual(rows[0]['distance'],'0')
            self.assertEqual(rows[1]['distance'],rows[2]['distance'])
            self.assertAlmostEqual(float(rows[3]['distance']),.064,places=6)
            self.assertAlmostEqual(float(rows[3]['x']),-3-math.sin(.064),delta=2e-6)
            self.assertAlmostEqual(float(rows[3]['y']),math.cos(.064),delta=2e-6)
            self.assertAlmostEqual(float(rows[3]['m01']),-math.sin(.064),delta=2e-6)
            self.assertEqual(rows[3]['distance'],rows[4]['distance'])
            self.assertAlmostEqual(float(rows[5]['distance']),.096,places=6)
            self.assertAlmostEqual(float(rows[6]['distance']),.064,places=6)
            self.assertEqual(rows[7]['distance'],'0')
            # Cross an entire perimeter and compare the geometric seam.
            period=2*math.pi+12
            result=subprocess.run([str(binary),str(path)],input=f'0 {period/2} 1\n',
                                  text=True,capture_output=True,check=True)
            row=list(csv.DictReader(io.StringIO(result.stdout)))[0]
            self.assertAlmostEqual(float(row['x']),-3,places=4)
            self.assertAlmostEqual(float(row['y']),1,places=4)
            struct.pack_into('<f',raw,64,2.)
            path.write_bytes(raw)
            result=subprocess.run([str(binary),str(path)],input='0 .016 0\n1 .016 1\n2 .016 -1\n',
                                  text=True,capture_output=True,check=True)
            rows=list(csv.DictReader(io.StringIO(result.stdout)))
            self.assertEqual(float(rows[0]['distance']),2.)
            self.assertGreater(float(rows[1]['distance']),2.)
            self.assertEqual(float(rows[2]['distance']),2.)

            # A zero-width conveyor pivots in place at its end. Its local X
            # follows the length of the deck and its local Z is the turn axis.
            props = self.profile()
            props.update({'path:move_radius':['0'], 'path:orient_along_length':['true'],
                          'path:axis':['1','0','0'], 'path:center_a':['0','0','-2'],
                          'path:center_b':['0','0','2']})
            record = Converter.conveyor_path(props, 'path:', 'SYNTH')
            struct.pack_into('<16I',raw,48,*struct.unpack('>16I',record))
            path.write_bytes(raw)
            result=subprocess.run([str(binary),str(path)],input='0 .016 0\n1 .25 1\n',
                                  text=True,capture_output=True,check=True)
            start,turn=csv.DictReader(io.StringIO(result.stdout))
            self.assertAlmostEqual(float(start['z']),-2,places=5)
            self.assertAlmostEqual(float(start['m20']),1,places=5)
            self.assertAlmostEqual(float(start['m11']),-1,places=5)
            self.assertAlmostEqual(float(turn['z']),-2,places=5)
            self.assertAlmostEqual(float(turn['m10']),-math.sin(.5),places=5)

    def test_duplicate_and_nonfinite_path_rows_rejected(self):
        import sys
        from unittest.mock import patch
        with patch.object(sys, 'path', [str(ROOT/'n64/tools'), *sys.path]):
            from check_conveyor import paths
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'log.txt'
            line='MR64CV 1 2 1 '+' '.join(['0']*13)+'\n'
            path.write_text(line)
            self.assertEqual(len(paths(path)),1)
            for bad in (line+line, line.replace('0 0','nan 0',1), 'MR64CV 1 2 1 0\n'):
                path.write_text(bad)
                with self.assertRaises(ValueError):paths(path)
