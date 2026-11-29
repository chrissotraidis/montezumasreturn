from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
from types import SimpleNamespace

from n64.tools.mr64navigation import navigation_assets
from src.formats import script


class WalkerNavigationTests(unittest.TestCase):
    def setUp(self):
        self.files = {
            "DEMO.IDX": b"ARENA 0 0 0 : HALL\n",
            "ARENA.HDR": b"version: 5\nmap_size: 3 2\norg_cell: 1 0\norg_point: 2 8 3\nskip: .25 0 .25\n",
            "ARENA.MAP": bytes((0x77, 0x06, 0x57, 0x01)),
            "DEMO.SAT": b"SPIKES .5 .5 true .125\n",
            "DEMO.TSM": b"FLOOR SPIKES\n",
        }
        self.data = b"MR64AC05"+struct.pack(">4H",1,0,0,0)+bytes(124)
        self.actor = "CONTROLLER_TYPE land\nBEHAVIOR scared\nIS_ENEMY true\nAREA_PLANE 6\nTEXTURE_PENALTY_DEATH false\n"
        archive = SimpleNamespace(read=self.files.__getitem__)
        self.conv = SimpleNamespace(archive=archive, library=SimpleNamespace(archives=[archive]),
                                    entries=self.files, level_name="DEMO.LEV", warnings=[],
                                    level=SimpleNamespace(rooms=[SimpleNamespace(name="HALL")]),
                                    images=[("FLOOR", None)], combat_trees=[])

    def compile(self, actor):
        self.conv.combat_trees = [script.parse(actor)]
        return navigation_assets(self.conv,self.data)

    def test_authored_walk_grid_and_level_contact_penalty(self):
        result = self.compile(self.actor)
        self.assertEqual(result[14], 1)
        self.assertEqual(result[37], 32)
        pos = len(self.data)
        self.assertEqual(struct.unpack_from(">4s2Hf",result,pos),(b"NAV1",1,1,.125))
        self.assertEqual(struct.unpack_from(">6H6f",result,pos+12),(0,6,3,2,1,0,2,3,.25,.25,9,17))
        self.assertEqual(result[-4:], self.files["ARENA.MAP"])
        self.assertEqual(self.compile("CONTROLLER_TYPE land\n"),self.data)

    def test_non_enemy_does_not_gain_enemy_navigation(self):
        result = self.compile(self.actor.replace("IS_ENEMY true", "IS_ENEMY false"))
        self.assertEqual(struct.unpack_from(">4s2Hf",result,len(self.data)),(b"NAV1",0,1,.125))

    def test_rejects_truncated_grid_and_nonfinite_material(self):
        self.files["DEMO.SAT"] = b"SPIKES .5 .5 true nan\n"
        with self.assertRaisesRegex(ValueError, "contact penalty"):
            self.compile(self.actor)
        self.files["ARENA.MAP"] = b""
        with self.assertRaisesRegex(ValueError, "navigation area"):
            self.compile(self.actor)


    def test_runtime_loads_and_resets_navigation(self):
        root = Path(__file__).resolve().parents[1]
        sources = ["player", "world", "bodies", "events", "actors", "combat"]
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory)/"walker-navigation"
            subprocess.run(["clang", "-std=c2x", "-O2", "-Wall", "-Wextra", "-Werror",
                            "-ffp-contract=off", "-I"+str(root/"n64/engine"),
                            str(root/"n64/host/walker_navigation_probe.c"),
                            *[str(root/"n64/engine"/(name+".c")) for name in sources],
                            "-o", str(binary)], check=True)
            subprocess.run([str(binary)], check=True, capture_output=True)
