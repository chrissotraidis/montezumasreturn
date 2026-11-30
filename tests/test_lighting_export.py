"""Material-aware packed meshes: legacy bytes and interpolated source normals."""
import math
from pathlib import Path
import struct
import sys
import unittest
import subprocess
import tempfile
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from n64.tools.mr64conv import Converter,pack_vertices,pack_prepared,pack_batches,NO_TEXTURE,sample_shaft_floor
from n64.tools.mr64lighting import MaterialTable,compile_particle_light_keys,compile_intensity_flicker,compile_color_program
from src.formats import script
from n64.tools.mesh_topology import conform_triangles
from src.formats.temple import Vertex,Face,Surface,Room,Mesh
from unittest.mock import Mock, patch

class LightingExportTests(unittest.TestCase):
    def test_signed_surface_response_and_ambient_are_preserved(self):
        table = MaterialTable()
        table.add((0, 0, 1), (1, .5, .25), -1, -6)
        fields = struct.unpack_from('>8f', table.binary(), 16)
        self.assertEqual(fields[:7], (0., 0., 1., 1., .5, .25, -1.))
        self.assertAlmostEqual(fields[7], -.3)
        with self.assertRaisesRegex(ValueError, 'negative'):
            table.add((0, 0, 1), (-1, .5, .25), 0, 1)

    def test_dictionary_and_legacy_vertex_encoding(self):
        vertices=[((1,2,3),0x12345678,(32,64)),((4,5,6),0xabcdef01,(96,128))]
        expected=struct.pack('>3hH3hHII2h2h',1,2,3,0,4,5,6,0,0x12345678,0xabcdef01,32,64,96,128)
        self.assertEqual(pack_vertices(vertices),expected)
        self.assertEqual(pack_vertices(vertices[:1]),pack_vertices([vertices[0],vertices[0]]))
        encoded=pack_vertices([(*vertices[0],1),(*vertices[1],0xffff)])
        self.assertEqual(struct.unpack_from('>H',encoded,6)[0],1)
        self.assertEqual(struct.unpack_from('>H',encoded,14)[0],0xffff)
        table=MaterialTable(maximum=2)
        self.assertEqual(table.add((0,0,2),(1,1,1),.1,1),0)
        self.assertEqual(table.add((0,0,1),(1,1,1),.1,1),0)
        table.add((0,1,0),(1,1,1),.1,1);saved=table.binary()
        with self.assertRaisesRegex(ValueError,'budget'):
            table.add((1,0,0),(1,1,1),.1,1)
        with self.assertRaises(ValueError):table.add((0,0,0),(1,1,1),.1,1)
        with self.assertRaises(ValueError):table.add((0,0,1),(1,1,1),.1,math.nan)
        self.assertEqual(table.binary(),saved)
        self.assertEqual(saved[:16],b'MR64LM01'+struct.pack('>HHI',2,0,0))
        self.assertAlmostEqual(struct.unpack_from('>f',saved,16+28)[0],.05)

    def test_normals_participate_in_dedup_and_edge_interpolation(self):
        points=((0,0,0),(2,0,0),(0,2,0));uv=((0,0),(64,0),(0,64));coeff=((1,1,1),.1,1)
        first=[(*st,0,0,1) for st in uv];second=[(*st,0,1,0) for st in uv]
        table=MaterialTable();chunks=pack_prepared([(points,first,(NO_TEXTURE,0xffffffff,coeff)),
                                                   (points,second,(NO_TEXTURE,0xffffffff,coeff))],128,table)
        self.assertEqual(len(chunks[0][1]),6)
        self.assertEqual({v[3] for v in chunks[0][1]},{0,1})
        varying=[(0,0,0,0,1),(64,0,0,1,0),(0,64,0,0,1)]
        extra=((1,0,0),(1,-1,0),(2,-1,0))
        triangles=[(points,varying,(NO_TEXTURE,0xffffffff,coeff)),
                   (extra,first,(NO_TEXTURE,0xffffffff,coeff))]
        table=MaterialTable();pieces=conform_triangles(triangles,128);chunks=pack_prepared(pieces,128,table)
        self.assertGreater(len(pieces),2)
        normals=[struct.unpack('>8f',record)[:3] for record in table.records]
        self.assertTrue(any(abs(n[1]-math.sqrt(.5))<1e-6 and abs(n[2]-math.sqrt(.5))<1e-6 for n in normals))
        pack_batches(chunks) # paired/padded vertices remain serializable

    def test_shaft_floor_preserves_subdivided_seam(self):
        floor = ((0, 0, 0), (4, 0, 0), (0, 0, 4))
        neighbor = ((4, 0, 0), (4, 0, 4), (0, 0, 4))
        seam = (2, 0, 2)
        attributes = [(0, 0, 0, 1, 0)] * 3
        def triangle(points):
            return points, attributes, (1, 0xffffffff)
        source = [triangle(floor), triangle(neighbor)]
        divided = [triangle((neighbor[0], neighbor[1], seam)), triangle((seam, neighbor[1], neighbor[2]))]
        sampled = list(sample_shaft_floor([triangle(floor), *divided], source, 1, 1))
        self.assertEqual(len(sampled), 6)
        self.assertEqual(sampled[4:], divided)

    def test_zero_area_room_face_keeps_legacy_save_geometry(self):
        conv=Converter.__new__(Converter)
        conv.level_name="TEST.LEV"
        conv.archive=Mock()
        conv.texture=lambda name:NO_TEXTURE
        conv._room_material_table=MaterialTable()
        conv._room_light_pairs=0
        conv._legacy_room_chunks={}
        conv._legacy_room_scales={}
        conv.warnings=[]
        vertices=tuple(Vertex(p,(0,0)) for p in ((0,0,0),(1,0,0),(2,0,0),(0,1,0)))
        faces=(Face((0,1,2),0,Surface()),Face((0,1,3),0,Surface()))
        room=Room("T", (0,0,0), (None,)*6)
        with patch("n64.tools.mr64conv.parse_static_vrx",return_value=Mesh(vertices,faces,(),None)):
            *_, chunks, authored, drawn=conv.room(room)
        self.assertEqual((authored,drawn),(2,1))
        self.assertEqual(len(chunks[0][2]),1)
        self.assertEqual(len(conv._legacy_room_chunks["T"][0][2]),2)
        self.assertEqual(conv.warnings,["T: omitted 1 zero-area lit draw faces"])

    def test_converter_requires_explicit_normals_and_carries_them_through_uv_split(self):
        conv=Converter.__new__(Converter);conv.images=[('TEST',Image.new('RGBA',(64,64)))];conv.texture=lambda name:0
        vertices=[Vertex((0,0,0),(0,0)),Vertex((2,0,0),(40,0)),Vertex((0,2,0),(0,40))]
        face=Face((0,1,2),0,Surface(texture='TEST'))
        with self.assertRaisesRegex(ValueError,'explicit source normals'):
            conv.batches(vertices,[face],128,material_table=MaterialTable())
        plain,_=conv.batches(vertices,[face],128)
        table=MaterialTable();lit,_=conv.batches(vertices,[face],128,material_table=table,
                                              normal_for_face=lambda face:((0,0,1),(0,1,1),(1,0,1)))
        self.assertGreater(sum(len(t) for _,_,t in lit),1)
        self.assertEqual([[v[:3] for v in verts] for _,verts,_ in plain],[[v[:3] for v in verts] for _,verts,_ in lit])
        self.assertTrue(all(len(v)==4 and v[3]<len(table.records) for _,verts,_ in lit for v in verts))
        self.assertGreater(len(table.records),3)

    @staticmethod
    def point_light(period='2',colors=((1,.3,.3),(1,0,0))):
        return script.Node('light',[],[
            script.Node('object_type',['light']),script.Node('light_type',['point']),
            script.Node('color_controller',[],[
                script.Node('type',['key']),script.Node('period',[period]),
                script.Node('keys',[],[script.Node('?',list(map(str,c))) for c in colors])])])

    def test_particle_light_controller_encoding(self):
        data=compile_particle_light_keys([(17,self.point_light())])
        self.assertEqual(data[:16],b'MR64PL01'+struct.pack('>HHI',1,0,0))
        self.assertEqual(len(data),124)
        event,reserved,count,period,*colors=struct.unpack('>HHIf24f',data[16:])
        self.assertEqual((event,reserved,count,period),(17,0,2,2))
        self.assertAlmostEqual(colors[1],.3)
        self.assertEqual(colors[6:],[0.]*18)
        self.assertEqual(compile_particle_light_keys([]),b'MR64PL01'+bytes(8))
        constant=script.Node('light',[],[script.Node('object_type',['light'])])
        data=compile_particle_light_keys([(3,constant)])
        self.assertEqual(struct.unpack_from('>If3f',data,20),(1,1,1,1,1))

    def test_particle_light_rejects_unrepresentable_controllers(self):
        for period,colors in [('0',((1,0,0),)),('nan',((1,0,0),)),('1e-100',((1,0,0),)),
                              ('1',()),('1',((1,0,0),)*9),('1',((1,-1,0),)),('1',((1,math.inf,0),)),
                              ('1',((1,0),))]:
            with self.subTest(period=period,colors=colors),self.assertRaises(ValueError):
                compile_particle_light_keys([(1,self.point_light(period,colors))])
        light=self.point_light()
        for bindings in [[(1,light),(1,light)],[(-1,light)],[(0xffff,light)],[(i,light) for i in range(33)]]:
            with self.assertRaises(ValueError):compile_particle_light_keys(bindings)
        for node in [script.Node('light_color',['1','0','0']),script.Node('intensity_fraction',['0']),
                     script.Node('affected_rooms',[],[])]:
            light=self.point_light();light.children.append(node)
            with self.assertRaises(ValueError):compile_particle_light_keys([(1,light)])
        for key,args in [('type',['multiply']),('position',['.5'])]:
            light=self.point_light();controller=light.find('color_controller')
            controller.children=[n for n in controller.children if n.key!=key]+[script.Node(key,args)]
            with self.assertRaises(ValueError):compile_particle_light_keys([(1,light)])

    def test_intensity_flicker_codec_and_rejections(self):
        tree=script.Node('controller',[],[script.Node('type',['flicker']),
                                         script.Node('range_low',['.05']),script.Node('range_high',['1'])])
        self.assertEqual(compile_intensity_flicker(tree),struct.pack('>6f',.05,1,-1,1,-.1,.1))
        for key,args in [('type',['key']),('range_low',['nan']),('range_low',['2']),('range_high',['1e100'])]:
            bad=script.Node('controller',[],[n for n in tree.children if n.key!=key]+[script.Node(key,args)])
            with self.assertRaises(ValueError):compile_intensity_flicker(bad)
        for extra in [script.Node('minor',[],[]),script.Node('period',['1'])]:
            with self.assertRaises(ValueError):compile_intensity_flicker(script.Node('controller',[],tree.children+[extra]))

    def test_color_program_postorder_and_native_minor_defaults(self):
        key=self.point_light().find('color_controller')
        flicker=script.Node('green',[],[script.Node('type',['flicker']),script.Node('range_low',['.8']),script.Node('range_high',['1']),
                                      script.Node('minor',[],[script.Node('range_low',['.05']),script.Node('range_high',['.05'])])])
        self.assertEqual(compile_intensity_flicker(flicker),struct.pack('>6f',.8,1,-1,1,-.1,.1))
        channel=script.Node('rhs',[],[script.Node('type',['channel']),flicker])
        multiply=script.Node('color',[],[script.Node('type',['multiply']),script.Node('lhs',[],key.children),channel])
        data=compile_color_program(multiply)
        self.assertEqual(data[:16],b'MR64CP01'+struct.pack('>HHI',3,2,0))
        self.assertEqual(len(data),352)
        self.assertEqual(struct.unpack_from('>4H',data,16),(1,0xffff,0xffff,0xffff))
        self.assertEqual(struct.unpack_from('>4H',data,128),(2,2,0xffff,0xffff))
        self.assertEqual(struct.unpack_from('>4H',data,240),(3,0,1,0xffff))
        self.assertEqual(data[128+8+24:128+8+48],compile_intensity_flicker(flicker))
        with self.assertRaises(ValueError):compile_color_program(script.Node('bad',[],[script.Node('type',['multiply'])]))
        with self.assertRaises(ValueError):compile_color_program(script.Node('bad',[],[script.Node('type',['channel']),script.Node('purple',[])]))
        nested=multiply
        for _ in range(4):nested=script.Node('node',[],[script.Node('type',['multiply']),script.Node('lhs',[],nested.children),script.Node('rhs',[],key.children)])
        with self.assertRaisesRegex(ValueError,'budget'):compile_color_program(nested)

    def test_held_tail_preserves_every_authored_interval(self):
        colors = [(0, .5, .25), (1, .25, 0), (.5, 1, .75)] + [(.25, 0, 1)] * 9
        tree = self.point_light(period="2", colors=colors).find("color_controller")
        data = compile_color_program(tree)
        self.assertEqual(struct.unpack_from(">4HI", data, 16), (4, 12, 65535, 65535, 4))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "program").write_bytes(data)
            subprocess.run(["clang", "-std=c11", "-O2", "-ffp-contract=off", "-I"+str(ROOT/"n64/engine"),
                            str(ROOT/"n64/host/color_program_probe.c"), str(ROOT/"n64/engine/lights.c"),
                            "-o", str(path/"probe")], check=True)
            output = subprocess.check_output([str(path/"probe"), str(path/"program")], text=True)
        def f32(x):
            return struct.unpack("f", struct.pack("f", x))[0]
        clock = 0.
        for step, line in enumerate(line for line in output.splitlines() if line.startswith("MR64COLOR")):
            dt = (0., .008, .016, .024, .1, .35)[step % 6]
            clock = f32(f32(clock + f32(dt)) % 2)
            phase = f32(12 * (clock / 2))
            first = int(phase)
            for a, b, actual in zip(colors[first], colors[(first+1) % 12], line.split()[3:]):
                self.assertAlmostEqual(float(actual), a + (b-a)*(phase-first), places=6)

    def test_color_program_runtime_stream_and_atomic_validation(self):
        key=self.point_light(period='1',colors=((.5,.5,.5),)).find('color_controller')
        channel=script.Node('rhs',[],[script.Node('type',['channel']),script.Node('green',[],[
            script.Node('type',['flicker']),script.Node('range_low',['.8']),script.Node('range_high',['1'])])])
        tree=script.Node('controller',[],[script.Node('type',['multiply']),script.Node('lhs',[],key.children),channel])
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory);data=path/'program.bin';data.write_bytes(compile_color_program(tree));binary=path/'probe'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/color_program_probe.c'),
                            str(ROOT/'n64/engine/lights.c'),'-o',str(binary)],check=True)
            output=subprocess.check_output([str(binary),str(data)],text=True)
        rows=[line.split() for line in output.splitlines() if line.startswith('MR64COLOR ')]
        self.assertEqual(len(rows),512);random=1
        for row in rows:
            for _ in range(2):random=(random*1103515245+12345)&0xffffffff
            self.assertEqual(int(row[2]),random)
            self.assertEqual(float(row[3]),.5);self.assertEqual(float(row[5]),.5)
            self.assertTrue(.34<float(row[4])<.56)
        self.assertIn('ok color program',output)
