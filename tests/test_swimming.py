"""Synthetic swimming physics and rotated action-zone regression checks."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
ROOT = Path(__file__).resolve().parents[1]
class SwimmingTests(unittest.TestCase):
    def test_medium_strokes_air_and_parent_zones(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "swimming_probe"
            sources = ["host/swimming_probe.c", "engine/events.c", "engine/bodies.c",
                       "engine/player.c", "engine/world.c", "engine/actors.c", "engine/combat.c"]
            subprocess.run(["clang", "-std=c2x", "-O2", "-Wall", "-Werror", "-ffp-contract=off",
                            "-I" + str(ROOT / "n64/engine"),
                            *[str(ROOT / "n64" / s) for s in sources], "-o", str(binary)], check=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True, check=True)
            self.assertTrue(json.loads(result.stdout)["passed"])

    def test_converter_rejects_unsupported_water_frames(self):
        from n64.tools.mr64swim import validate_water_frame
        identity=(1,0,0,0,1,0,0,0,1,0,0,0)
        frame=(0,0,(0,0,0),(0,1,0),(1,1,1),[],0,0,identity)
        validate_water_frame([frame],0)
        for field,value in ((3,(.2,0,0)),(4,(1,-1,1)),(6,4),
                            (5,[(1,0,0,0,0,0,(1,0,0))])):
            changed=list(frame);changed[field]=value
            with self.assertRaisesRegex(ValueError,'unsupported'):
                validate_water_frame([tuple(changed)],0)
        parent=list(frame);parent[3]=(0,0,.3)
        child=list(frame);child[6]=1<<16
        with self.assertRaisesRegex(ValueError,'unsupported'):
            validate_water_frame([tuple(parent),tuple(child)],1)

    def test_vertical_target_keeps_stroking_without_horizontal_turn(self):
        import math
        import sys
        from types import SimpleNamespace
        sys.path.insert(0,str(ROOT/'scripts'))
        from fixtures.spikes_n64_beach import SpikesN64Beach
        route=SpikesN64Beach()
        route.frame=SimpleNamespace(campaign=dict(stage_seconds='0',player_x='0',player_y='4',
                                                  player_z='0',yaw=str(math.pi),pitch='-1.54',locomotion='2'))
        keys=next(route.swim_to(.02,0,.02,.016))
        self.assertIn('ctrl',keys)
        self.assertNotIn('left',keys)
        self.assertNotIn('right',keys)
        keys=next(route.swim_to(5,4,0,.016))
        self.assertNotIn('ctrl',keys)
        self.assertTrue(any(key in keys for key in ('left','right')))
        route.row['locomotion']='3';route.row['yaw']='0'
        keys=next(route.swim_to(0,5,-2,.016))
        self.assertIn('ctrl',keys)
        self.assertIn('up',keys)
        self.assertNotIn('down',keys)
