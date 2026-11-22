"""Typed scene descriptors and controller/frame/order lifecycle."""
from pathlib import Path
import struct
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from src.formats import script
from n64.tools.mr64lighting import compile_scene_lights
ROOT=Path(__file__).resolve().parents[1]

class SceneLightTests(unittest.TestCase):
    def rooms(self):return [SimpleNamespace(name='A',translation=(10,20,30)),SimpleNamespace(name='B',translation=(40,50,60))]
    def light(self,kind='point',position=(1,2,3)):
        frame=[*position,0,0,0,0,0,0,0,0,0,1,1,1]
        return script.Node('light',[],[script.Node('object_type',['light']),script.Node('light_type',[kind]),
            script.Node('light_intensity',['100']),script.Node('objstr',['OBJECT',*map(str,frame)]),script.Node('light_dir',['0','1','0'])])
    def test_scene_codec_and_transactional_runtime(self):
        point=self.light();point.children.append(script.Node('color_controller',[],[
            script.Node('type',['key']),script.Node('period',['1']),script.Node('keys',[],[script.Node('?', ['1','1','1']),script.Node('?', ['1','.5','.25'])])]))
        entries=[dict(event=0,room=0,tree=point),dict(event=1,room=0,parent=0,tree=self.light('planar_fill',(-1,-2,-3))),
                 dict(event=2,room=1,tree=self.light('infinite_directional')),dict(event=3,room=0,template=True,tree=self.light())]
        data=compile_scene_lights(entries,self.rooms(),4)
        self.assertEqual(data[:16],b'MR64LS01'+struct.pack('>4H',4,2,4,0))
        self.assertEqual(struct.unpack_from('>3f',data,16+32),(11,22,33))
        second=16+112+struct.unpack_from('>I',data,16+92)[0]
        self.assertEqual(struct.unpack_from('>3f',data,second+32),(-1,-2,-3))
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);blob=path/'lights.bin';blob.write_bytes(data);binary=path/'probe'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-I'+str(ROOT/'n64/engine'),
                str(ROOT/'n64/host/scene_lights_probe.c'),str(ROOT/'n64/engine/scene_lights.c'),str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            output=subprocess.check_output([str(binary),str(blob)],text=True)
        self.assertIn('selected=2',output);self.assertIn('ok scene lights',output)
        override=self.light();override.children.append(script.Node('affected_rooms',[],[script.Node('?',['B'])]))
        data=compile_scene_lights([dict(event=0,room=0,tree=override)],self.rooms(),1)
        self.assertEqual(struct.unpack_from('>Q',data,24)[0],2)
        override.find('affected_rooms').children=[]
        data=compile_scene_lights([dict(event=0,room=0,tree=override)],self.rooms(),1)
        self.assertEqual(struct.unpack_from('>Q',data,24)[0],1)
        self.assertEqual(struct.unpack_from('>H',data,22)[0]&8,0)
    def test_invalid_scene_descriptors_reject(self):
        for field,args in [('light_type',['unknown']),('light_intensity',['nan']),('intensity_fraction',['-1'])]:
            tree=self.light();tree.children=[n for n in tree.children if n.key!=field]+[script.Node(field,args)]
            with self.assertRaises(ValueError):compile_scene_lights([dict(event=0,room=0,tree=tree)],self.rooms(),1)
        for target in ('MISSING',):
            tree=self.light();tree.children.append(script.Node('affected_rooms',[],[script.Node('?', [target])]))
            warnings=[];raw=compile_scene_lights([dict(event=0,room=0,tree=tree)],self.rooms(),1,warnings=warnings)
            self.assertEqual(struct.unpack_from('>Q',raw,24)[0],1)
            self.assertEqual(len(warnings),1)
        entry=dict(event=0,room=0,tree=self.light())
        with self.assertRaises(ValueError):compile_scene_lights([entry,entry],self.rooms(),1)
        with self.assertRaises(ValueError):compile_scene_lights([],self.rooms(),1)
        tree=self.light();tree.find('objstr').args[7]='1'
        with self.assertRaises(ValueError):compile_scene_lights([dict(event=0,room=0,tree=tree)],self.rooms(),1)

    def test_normal_body_frames_visibility_and_atomic_binding(self):
        child=self.light('planar_fill',(-1,-2,-3))
        child.find('objstr').args[-3:]=['2','3','4']
        entries=[dict(event=0,room=0,tree=self.light()),
                 dict(event=1,room=0,parent=0,tree=child),
                 dict(event=2,room=1,tree=self.light('infinite_directional'))]
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);blob=path/'lights.bin';blob.write_bytes(compile_scene_lights(entries,self.rooms(),3));binary=path/'probe'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-I'+str(ROOT/'n64/engine'),
                str(ROOT/'n64/host/scene_light_frames_probe.c'),str(ROOT/'n64/engine/scene_light_frames.c'),
                str(ROOT/'n64/engine/scene_lights.c'),str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            output=subprocess.check_output([str(binary),str(blob)],text=True)
        self.assertIn('ok normal scene light body binding',output)

    def test_scene_snapshot_continuation_and_malformed_states(self):
        key=script.Node('color_controller',[],[script.Node('type',['key']),script.Node('period',['1']),
            script.Node('keys',[],[script.Node('?', ['1','.5','.3']),script.Node('?', ['.2','1','0'])])])
        channel=script.Node('rhs',[],[script.Node('type',['channel']),script.Node('red',[],[
            script.Node('type',['flicker']),script.Node('range_low',['.5']),script.Node('range_high',['1'])])])
        point=self.light();point.children.append(script.Node('intensity_controller',[],[
            script.Node('type',['flicker']),script.Node('range_low',['.5']),script.Node('range_high',['1'])]))
        point.children.append(key)
        other=self.light('planar_fill');other.children.append(script.Node('color_controller',[],[
            script.Node('type',['multiply']),script.Node('lhs',[],key.children),channel]))
        data=compile_scene_lights([dict(event=0,room=0,tree=point),dict(event=1,room=1,tree=other)],self.rooms(),2)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);blob=path/'lights.bin';blob.write_bytes(data);binary=path/'probe'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-I'+str(ROOT/'n64/engine'),
                str(ROOT/'n64/host/scene_snapshot_probe.c'),str(ROOT/'n64/engine/snapshot.c'),
                str(ROOT/'n64/engine/scene_lights.c'),str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            output=subprocess.check_output([str(binary),str(blob)],text=True)
        self.assertIn('ok scene snapshot',output)

    def test_large_scene_snapshot_fits_without_losing_zero_bits(self):
        entries=[dict(event=i,room=i%2,tree=self.light()) for i in range(256)]
        data=compile_scene_lights(entries,self.rooms(),256)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);blob=path/'lights.bin';blob.write_bytes(data);binary=path/'probe'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-I'+str(ROOT/'n64/engine'),
                str(ROOT/'n64/host/scene_compact_probe.c'),str(ROOT/'n64/engine/snapshot.c'),
                str(ROOT/'n64/engine/scene_lights.c'),str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            result=subprocess.run([str(binary),str(blob)],capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            output=result.stdout
        self.assertIn('signed_zero=preserved',output)
        self.assertIn('ok compact scene snapshot',output)

    def test_directional_state_negative_source_and_frame_export_contract(self):
        tree=self.light('directional');tree.find('light_intensity').args=['-75'];tree.find('light_dir').args.append('0')
        tree.find('objstr').args[7]='.5'
        entry=dict(event=0,room=0,instance=0,tree=tree)
        warnings=[];data=compile_scene_lights([entry],self.rooms(),1,body_frames=True,warnings=warnings)
        self.assertEqual(struct.unpack_from('>H',data,20)[0],1)
        self.assertEqual(struct.unpack_from('>f',data,40)[0],-75)
        self.assertEqual(len(warnings),1)
        with self.assertRaisesRegex(ValueError,'requires frame export'):compile_scene_lights([entry],self.rooms(),1)
        del entry['instance']
        with self.assertRaisesRegex(ValueError,'retained body'):compile_scene_lights([entry],self.rooms(),1,body_frames=True)
