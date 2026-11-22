"""Synthetic factory protocol; real Temple cases are separate evidence."""
from pathlib import Path
import subprocess
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from src.formats import script
from n64.tools.mr64factory import discover

ROOT=Path(__file__).resolve().parents[1]
class FactoryTests(unittest.TestCase):
    def test_pool_reserves_each_authored_production_site(self):
        factory=script.parse("""
OBJECT_TYPE factory
ID SPAWNER
FACTORY_PERIOD 0
FACTORY_PRODUCT OBJECT 0 0 0 0 0 0 0 0 0 0 0 0 1 1 1
FACTORY_PRODUCT_ATTRIBS {
 OBJECT_TYPE intelligent_actor
 CONTROLLER_TYPE land
}
""")
        producer=script.parse("""
ENTER_ACTIONS {
 ? {
  ACTION {
   TYPE message
   MESSAGE_LIST {
    ? {
     TARGET factory
     CONTENTS produce
    }
   }
  }
  TARGETS {
   ? SPAWNER
  }
 }
}
""")
        room=SimpleNamespace(name="ROOM")
        trees=[(room,("ROOM",0),factory),(room,("ROOM",1),producer),
               (room,("ROOM",2),producer)]
        conv=SimpleNamespace(library=None)
        with patch("n64.tools.mr64factory.scene_trees",return_value=trees):
            discover(conv)
        self.assertEqual(len(conv.factory_specs),2)
        self.assertEqual(len(conv.template_keys),2)
        self.assertEqual(len({s["product_key"] for s in conv.factory_specs}),2)
        for a in conv.template_keys:
            for b in conv.template_keys:
                if a != b:
                    self.assertNotEqual(a[:len(b)],b)

    def test_removal_precedes_birth_and_preserves_lineage(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/"factory_probe"
            sources=["host/factory_probe.c"]+["engine/"+name+".c" for name in
                ("factories","combat","actors","events","bodies","world","player","animation","snapshot","lights")]
            subprocess.run(["clang","-std=c2x","-O2","-Wall","-Werror","-ffp-contract=off",
                            "-I"+str(ROOT/"n64/engine"),*[str(ROOT/"n64"/s) for s in sources],
                            "-o",str(binary)],check=True)
            result=subprocess.run([str(binary)],check=True,text=True,capture_output=True)
            self.assertIn("ok synthetic factories",result.stdout)
