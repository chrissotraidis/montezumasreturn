"""Synthetic PT02 admission, child retention and explicit storage metadata."""
import struct
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from src.formats import script
from n64.tools.mr64particles import compile_particles, discover as discover_particles
from n64.tools.mr64factory import discover as discover_factories


class ContinuousConversionTests(unittest.TestCase):
    def fixture(self):
        product=script.parse('''OBJECT_TYPE intelligent_actor
CONTROLLER_TYPE null
BODY_SPRITE_MODE on
LIFETIME 3.5
OBJSTR OBJECT 0 0 0 1.25 3 -.75 0 0 0 0 0 0 1 1 1
BODY_SUBOBJECTS {
 OBJECT {
  OBJECT_TYPE light
  LIGHT_TYPE point
  LIGHT_INTENSITY 12
  OBJSTR OBJECT 0 -1 0 0 0 0 0 0 0 0 0 0 1 1 1
 }
 OBJECT {
  OBJECT_TYPE point_sound
  SOUND synthetic.wav
  SOUND_DELAY .3
 }
}
''')
        tree=script.parse('ID emitter\nFACTORY_PERIOD 2\n')
        room=SimpleNamespace(name='ROOM')
        spec=dict(key=('ROOM',0),product_key=('ROOM',0,'particle'),tree=tree,product=product,room=room)
        conv=SimpleNamespace(particle_specs=[spec],factory_specs=[],preserve_light_frames=True,
            event_index={spec['key']:0,spec['product_key']:1,(*spec['product_key'],0):2,(*spec['product_key'],1):3},
            level=SimpleNamespace(rooms=[room]),library=None,object_skeletons={},object_models={})
        objects=[dict(instance=i,lists=[(0,0)]*8) for i in range(4)]
        return conv,objects,tree,product

    def compile(self,conv,objects,actions=(),targets=(),actors=()):
        return compile_particles(conv,objects,actions,targets,actors,lambda *a: ('synthetic',bytes(124)))

    def test_supported_particle_cannot_hide_sibling_with_the_same_id(self):
        room = SimpleNamespace(name="ROOM")
        conv = SimpleNamespace(library=script.Library())
        trees = []
        for index, controller in enumerate(("null", "bubble")):
            factory = script.parse(f"""OBJECT_TYPE factory
ID SHARED
FACTORY_PRODUCT OBJECT 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1
FACTORY_PRODUCT_ATTRIBS {{
 OBJECT_TYPE intelligent_actor
 CONTROLLER_TYPE {controller}
 BODY testmesh
 LIFETIME 2
}}
""")
            trees.append((room, ("ROOM", index), factory))
        with patch("n64.tools.mr64factory.scene_trees", return_value=trees):
            discover_factories(conv)
        with patch("n64.tools.mr64particles.scene_trees", return_value=trees):
            with self.assertRaises(ValueError) as rejected:
                discover_particles(conv)
        self.assertEqual(str(rejected.exception), "unsupported factory products: "
                         "ROOM/1 SHARED (object_type=intelligent_actor, controller=bubble, body=testmesh)")

    def test_continuous_profile_retains_children_and_declares_storage_limit(self):
        conv,objects,_,_=self.fixture()
        data,report=self.compile(conv,objects)
        self.assertEqual(data[:8],b'MR64PT02')
        self.assertEqual(len(data),276)
        self.assertEqual(struct.unpack_from('>HH',data,8),(1,1024))
        self.assertEqual(struct.unpack_from('>IHH',data,236),(3,3,2))
        self.assertAlmostEqual(struct.unpack_from('>f',data,244)[0],.3)
        self.assertEqual(report['exhaustion'],'explicit_error')
        self.assertFalse(report['native_live_bound_proven'])
        self.assertEqual(report['emitters'][0]['maximum_live_products'],1024)
        self.assertTrue(report['emitters'][0]['shared_storage'])
        self.assertEqual([event for event,_ in conv.particle_light_bindings],[2])

    def test_unbound_lighting_and_unsupported_child_motion_reject(self):
        conv,objects,_,product=self.fixture();conv.preserve_light_frames=False
        with self.assertRaisesRegex(ValueError,'scene-lighting'):self.compile(conv,objects)
        conv.preserve_light_frames=True
        product.find('body_subobjects').children[0].children.append(script.Node('path',[],[]))
        with self.assertRaisesRegex(ValueError,'stationary local offset'):self.compile(conv,objects)

    def test_invalid_clock_and_nonuniform_sprite_reject(self):
        for invalid in ('nan','inf','0','-1'):
            conv,objects,tree,_=self.fixture();tree.find('factory_period').args=[invalid]
            with self.assertRaisesRegex(ValueError,'particle clock'):self.compile(conv,objects)
        conv,objects,tree,_=self.fixture();tree.children.append(script.Node('scale_factor_high',['2','1','1']))
        with self.assertRaisesRegex(ValueError,'uniform scale'):self.compile(conv,objects)

    def test_bounded_burst_retains_pt01_layout(self):
        conv,objects,tree,product=self.fixture();tree.children.append(script.Node('on',['false']))
        product.children.remove(product.find('body_subobjects'))
        actor=bytearray(124);struct.pack_into('>h',actor,16,0)
        objects[0]['lists'][5]=(0,2)
        actions=[dict(target=(0,1),messages=[(4,1)],delay=0),dict(target=(0,1),messages=[(4,2)],delay=1)]
        data,report=self.compile(conv,objects,actions,[0],[('synthetic',actor)])
        self.assertEqual(data[:8],b'MR64PT01');self.assertEqual(len(data),236)
        self.assertEqual(report['emitters'][0]['maximum_productions'],2)
        self.assertTrue(report['transient_particles'])
