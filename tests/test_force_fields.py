"""Bounded force profiles, native-observed axis cutoff, and converter guards."""
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]

class ForceFieldsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary=tempfile.TemporaryDirectory()
        cls.binary=Path(cls.temporary.name)/'force_probe'
        subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                        '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/force_field_probe.c'),
                        '-lm','-o',str(cls.binary)],check=True)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def test_acceleration_falloff_inner_axis_and_bounds(self):
        records=['2 3 9 4 0 0 0 10 0','2 3 9 4 0 0 0 10 1',
                 '100 .25 0 0 0 0 0 -10 0','100 0 8 0 0 0 0 -10 1',
                 '100 11 0 0 0 0 0 -10 0']
        result=subprocess.run([str(self.binary),'bounded'],input='\n'.join(records)+'\n',
                              text=True,capture_output=True,check=True)
        values=[[float(x) for x in line.split()] for line in result.stdout.splitlines()]
        for actual,expected in zip(values,[(12,0,16),(2.4,0,3.2),(0,0,0),(0,0,0),(0,0,0)]):
            for a,e in zip(actual,expected):self.assertAlmostEqual(a,e,places=5)
        self.assertEqual(len(values),5)

    def test_adjacent_float_axis_cutoff(self):
        bits=struct.unpack('>I',struct.pack('>f',.1))[0]
        below,current,above=[struct.unpack('>f',struct.pack('>I',bits+i))[0] for i in (-1,0,1)]
        records=[f'{r:.9g} -10 0' for r in (0,below,current,above)]+['4 2 1']
        result=subprocess.run([str(self.binary),'scale'],input='\n'.join(records)+'\n',
                              text=True,capture_output=True,check=True)
        values=[float(x) for x in result.stdout.splitlines()]
        self.assertEqual(values[:2],[0,0])
        self.assertAlmostEqual(values[2],-31.622776,places=5)
        self.assertAlmostEqual(values[3],-31.6227741,places=5)
        self.assertEqual(values[4],.5)

    def converted(self,props,rotation=(0,0,0),scale=(1,1,1)):
        from n64.tools.mr64conv import Converter,script
        converter=Converter.__new__(Converter)
        converter.entries={'ROOM.RAT'};converter.warnings=[]
        converter.archive=SimpleNamespace(read=lambda name:b'')
        converter.library=SimpleNamespace(resolve=lambda obj:props)
        room=SimpleNamespace(name='ROOM',translation=(10,20,30))
        with patch.object(script,'objects',return_value=[object()]),patch.object(script,'object_frame',return_value=((1,2,3),rotation,scale)):
            return converter.force_zones(room)

    def properties(self):
        return {'object_type':['force_zone'],'force_field:field_type':['axis_Radial'],
                'force_field:effect_type':['acceleration'],'force_field:axis':['0','1','0'],
                'force_field:position':['2','3','4'],'force_field:magnitude':['-7'],
                'force_field:falloff':['false'],'zone':['zone','box','(','-4','0','-8','4','8','8',')']}

    def test_converter_world_axis_and_legacy_directional_bytes(self):
        props=self.properties()
        self.assertEqual(self.converted(props),struct.pack('>10fI',7,22,25,15,30,41,13,25,37,-7,2))
        props['force_field:falloff']=['TRUE']
        self.assertEqual(struct.unpack('>I',self.converted(props)[40:])[0],3)
        props['force_field:field_type']=['directional'];props['force_field:effect_type']=['velocity']
        props['force_field:direction']=['2','0','-1'];props['force_field:drag_factor']=['3']
        self.assertEqual(self.converted(props),struct.pack('>10fI',7,22,25,15,30,41,2,0,-1,3,0))

    def test_converter_rejects_unverified_or_nonfinite_radial_profiles(self):
        for key,value in [('force_field:axis',['1','0','0']),('force_field:effect_type',['velocity']),
                          ('force_field:falloff',['maybe']),('force_field:position',['NaN','0','0'])]:
            props=self.properties();props[key]=value
            with self.assertRaises(ValueError):self.converted(props)
        with self.assertRaises(ValueError):self.converted(self.properties(),rotation=(0,.2,0))
        with self.assertRaises(ValueError):self.converted(self.properties(),scale=(2,1,1))

if __name__=='__main__':unittest.main()
