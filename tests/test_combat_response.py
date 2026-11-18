"""Synthetic facing/impulse response; original controller data is not embedded."""
from pathlib import Path
import math
import os
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class CombatResponseTests(unittest.TestCase):
    def test_facing_and_vertical_angle(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'probe'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/combat_probe.c'),
                            str(ROOT/'n64/engine/combat.c'),'-o',str(probe),'-lm'],check=True,env=os.environ)
            # Front, back, side, vertical, oblique, and the observed X/Z
            # asymmetry. All numbers describe synthetic unit vectors.
            queries=['0 0 1 0 0 -1 1 0 0 .25 .8',
                     '0 0 -1 0 0 -1 1 0 0 .25 .8',
                     '1 0 0 0 0 -1 1 0 0 .25 1',
                     '0 0 1 0 0 -1 0 1 0 .25 .8',
                     '0 0 1 0 0 -1 2 1 0 .25 .8',
                     '0 0 1 0 0 -1 0 1 4 .25 .8']
            expected=[1,.8,.75,.5,.5+(math.sqrt(5)-1)/6,.5]
            result=subprocess.run([str(probe)],input='\n'.join(queries)+'\n',text=True,capture_output=True,check=True)
            actual=list(map(float,result.stdout.split()))
            self.assertEqual(len(actual),len(expected))
            for value,want in zip(actual,expected):self.assertAlmostEqual(value,want,places=6)


if __name__=='__main__':unittest.main()
