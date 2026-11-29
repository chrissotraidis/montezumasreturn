"""Synthetic skin variants; no original model or animation data included."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest
from unittest.mock import patch
from src.formats import script
from src.formats.kip import Animation,Track

SPEC=importlib.util.spec_from_file_location("animation_converter",Path(__file__).resolve().parents[1]/"n64/tools/mr64anim.py")
MODULE=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AnimationBindingTests(unittest.TestCase):
    def test_single_variant_part_uses_agreeing_authored_indices(self):
        nodes=[SimpleNamespace(part=name) for name in (None,"ROOT","HAND","TORCH_TOOL")]
        animation=Animation(2,[Track(name,[],[],i) for i,name in enumerate(("ROOT","HAND","TOOL"))])
        self.assertEqual(MODULE.bind_nodes(animation,nodes),[1,2,3])

    def test_generated_water_children_share_keys_with_independent_pose_bindings(self):
        class Archive:
            def read(self, name):
                if name != "HURT.KIP":
                    raise KeyError(name)
                return b"frames 4\nparts 0\n"

        product = script.parse("body GUARD\nbody_anim HURT\n")
        keys = [("ROOM", i) for i in range(3)]
        converter = SimpleNamespace(
            level=SimpleNamespace(rooms=[]), level_name="WATER.LEV", inputs={},
            library=script.Library(Archive()), object_skeletons={"GUARD": SimpleNamespace(nodes=[])},
            instance_of=dict(zip(keys, (7, 8, 9))),
            factory_specs=[dict(product=product, product_key=key, reuse_key=None if i < 2 else keys[0])
                           for i, key in enumerate(keys)])
        with patch.object(sys, "path", [str(Path(MODULE.__file__).parent), *sys.path]):
            _, report = MODULE.compile_animations(converter)
        self.assertEqual((report["clips"], report["bindings"]), (1, 2))
        self.assertEqual(converter.animation_clips, {7: {"HURT": 0}, 8: {"HURT": 0}})
        self.assertEqual(converter.animation_role_clips[7][4], 0)

    def test_incompatible_indices_do_not_guess_a_variant(self):
        nodes=[SimpleNamespace(part=name) for name in (None,"ROOT","HAND","TORCH_TOOL")]
        animation=Animation(2,[Track("ROOT",[],[],1),Track("HAND",[],[],0),Track("TOOL",[],[],2)])
        self.assertEqual(MODULE.bind_nodes(animation,nodes),[1,2,0xffff])


if __name__=="__main__":
    unittest.main()
