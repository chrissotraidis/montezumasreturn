"""Synthetic receipts, recovery immunity and delayed/overwritten damage."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class CombatControllerTests(unittest.TestCase):
    def test_hit_phase_protocol(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'probe'
            sources=['host/combat_controller_probe.c']+['engine/'+name+'.c' for name in
                     ('actors','combat','world','player','bodies','events')]
            subprocess.run(['clang','-std=c2x','-O2','-ffp-contract=off','-Wall','-Werror',
                            '-I'+str(ROOT/'n64/engine'),*[str(ROOT/'n64'/s) for s in sources],'-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('ok synthetic combat phases',result.stdout)


if __name__=='__main__':unittest.main()
