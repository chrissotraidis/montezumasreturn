"""Synthetic skin variants; no original model or animation data included."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from src.formats.kip import Animation,Track

SPEC=importlib.util.spec_from_file_location("animation_converter",Path(__file__).resolve().parents[1]/"n64/tools/mr64anim.py")
MODULE=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class AnimationBindingTests(unittest.TestCase):
    def test_single_variant_part_uses_agreeing_authored_indices(self):
        nodes=[SimpleNamespace(part=name) for name in (None,"ROOT","HAND","TORCH_TOOL")]
        animation=Animation(2,[Track(name,[],[],i) for i,name in enumerate(("ROOT","HAND","TOOL"))])
        self.assertEqual(MODULE.bind_nodes(animation,nodes),[1,2,3])

    def test_incompatible_indices_do_not_guess_a_variant(self):
        nodes=[SimpleNamespace(part=name) for name in (None,"ROOT","HAND","TORCH_TOOL")]
        animation=Animation(2,[Track("ROOT",[],[],1),Track("HAND",[],[],0),Track("TOOL",[],[],2)])
        self.assertEqual(MODULE.bind_nodes(animation,nodes),[1,2,0xffff])


if __name__=="__main__":
    unittest.main()
