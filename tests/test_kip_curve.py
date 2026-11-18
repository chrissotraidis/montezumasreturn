"""Synthetic sign-sensitive spline; no original game keys are embedded."""
from pathlib import Path
import math
import os
import struct
import subprocess
import tempfile
import unittest
from src.formats.kip import Track,PosKey,RotKey,sample

ROOT=Path(__file__).resolve().parents[1]


class KipCurveTests(unittest.TestCase):
    def test_authored_control_signs_preserve_the_long_arc(self):
        identity=(0.,0.,0.,1.)
        a=(math.sqrt(3)/2,0.,0.,.5)
        b=(-math.sqrt(3)/2,0.,0.,.5)
        track=Track('SYNTHETIC',[PosKey(0,((0.,0.,0.,0.),)*3)],
                    [RotKey(0,identity,a,b),RotKey(2,identity,identity,identity)],0)
        _,q=sample(track,1.)
        for actual,expected in zip(q,identity):self.assertAlmostEqual(actual,expected,places=6)
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp);probe=work/'probe'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/animation_probe.c'),
                            str(ROOT/'n64/engine/animation.c'),'-o',str(probe),'-lm'],check=True,env=os.environ)
            # Header + one clip + one track, followed by position/rotation keys.
            raw=b'MR64AN01'+struct.pack('>HHI',1,0,0)
            raw+=struct.pack('>8sHHfI',b'SYNTH',3,1,30,36)
            raw+=struct.pack('>4H2I',0,1,2,0,52,104)
            raw+=struct.pack('>13f',0,*([0.]*12))
            raw+=struct.pack('>13f',0,*identity,*a,*b)
            raw+=struct.pack('>13f',2,*identity,*identity,*identity)
            (work/'raw').write_bytes(raw)
            frames=(.25,.75,1.,1.5,1.75,.75)
            result=subprocess.run([str(probe),str(work/'raw')],
                                  input=''.join(f'0 0 {f}\n' for f in frames),
                                  text=True,capture_output=True,check=True)
            for frame,row in zip(frames,result.stdout.splitlines()):
                pos,q=sample(track,frame);x,_,_,w=q
                expected=(1,0,0,0,1-2*x*x,2*x*w,0,-2*x*w,1-2*x*x,*pos)
                for actual,want in zip(map(float,row.split()),expected):
                    self.assertAlmostEqual(actual,want,places=6)


if __name__=='__main__':unittest.main()
