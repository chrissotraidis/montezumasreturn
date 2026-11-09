"""Return the original placement key across the Rat Race north fork.

Use the normal CHRIST map and the same telemetry as rat_key_return.py.
"""

import json
import math

from fixtures.rat_key_return import RatKeyReturn

class RatBack(RatKeyReturn):
    def play(self):
        yield from super().play()
        yield from self.reverse_drops()
        yield from self.return_to_welcome()

    def reverse_leaf(self,n):
        self.phase=f'return jump to original leaf {n+1}'
        start=self.t
        while self.t<start+1.55:
            x,y,z=self.leaf(n)
            keys=self.steer(x-.25,z)
            if self.t<start+.6:keys.append('ctrl')
            yield keys
            x,y,z=self.leaf(n)
            if (self.t>start+.77 and abs(self.player_v('y'))<.27 and
                    abs(self.f('player_y')-y-.695)<.25 and
                    abs(self.f('player_x')-x)<1.20 and abs(self.f('player_z')-z)<1.05):
                self.checkpoint(f'returned onto original leaf {n+1}')
                return
        self.checkpoint(f'missed the return jump to leaf {n+1}')
        raise ValueError('missed original reverse leaf jump')

    def reverse_drops(self):
        yield from self.point(120.08,-42.70,1.04)
        yield from self.point(123.19,-42.26,1.25)
        yield from self.point(123.19,-35.71,2.20)
        yield from self.point(122.39,-35.71,.64)
        self.checkpoint('at the east walkway for the original return jumps')
        self.phase='waiting for the reverse leaf alignment'
        center=-36.522156
        ptime=self.t
        z2,z1=self.leaf(2)[2],self.leaf(1)[2]
        end=self.t+14
        while self.t<end:
            yield ()
            t=self.t
            a,b=self.leaf(2)[2],self.leaf(1)[2]
            dt=t-ptime
            if dt>0:
                af=center+(a-center)*math.cos(1.11)+(a-z2)/dt*math.sin(1.11)
                bf=center+(b-center)*math.cos(1.20)+2*(b-z1)/dt*math.sin(1.20)
                if abs(af-self.f('player_z'))<1.6 and abs(bf-af)<1.45:break
            ptime,z2,z1=t,a,b
        else:raise ValueError('the original return leaf alignment did not occur')
        self.checkpoint('timed the original reverse leaf alignment')
        for n in (2,1,0):
            yield from self.reverse_leaf(n)
            self.phase='taking the west edge of the return leaf'
            end=self.t+.32
            while self.t<end and self.f('player_x')>self.leaf(n)[0]-.37:
                x,y,z=self.leaf(n)
                yield self.steer(x-.60,z)
        self.phase='jumping from the last leaf to the west ledge'
        end=self.t+1.12
        while self.t<end:yield ['ctrl',*self.steer(108.46,-36.06)]
        yield from self.point(108.40,-36.05,.55)
        self.checkpoint('returned across all three original leaves',('DROPS',))
        if self.f('player_y')<4.9:raise ValueError('missed original west ledge')
        yield from self.point(107.87,-44.49,2.85)
        self.checkpoint('picked up the original north melon')
        yield from self.point(108.01,-36.08,2.85)
        yield from self.point(105.95,-36.08,.98)
        self.checkpoint('returned to the north fork passage',('FLEFT',))

    def return_to_welcome(self):
        for x,z,t in ((101.6,-36.05,1.5),(100.17,-35.70,.82),(99.96,-32.15,1.25),
                      (99.95,-30.76,.75),(98.18,-29.36,.89)):
            yield from self.point(x,z,t)
        self.checkpoint('returned to the high north fork landing',('F',))
        # Drop to the broad floor and return along the center ramp from its foot.
        yield from self.point(95.1,-29.19,1.5)
        yield from self.point(81.25,-29.22,4.60)
        yield from self.point(80.70,-20.69,2.85)
        self.checkpoint('aligned with the foot of the original fork return ramp')
        yield from self.jump((80.77,-20.69),(80.08,-20.69),(78.68,-20.69),.91)
        yield from self.point(77.48,-20.69,.82)
        if self.f('player_y')<-.65:
            raise ValueError('missed original F return ramp')
        yield from self.jump((78.28,-20.69),(77.48,-20.68),(74.85,-20.63),.99)
        self.checkpoint('returned to the original east corridor',('THEREST',))
        for x,z,t in ((74.00,-20.55,.80),(71.74,-15.19,2.0),(69.02,-15.16,1.22),
                      (62.70,-15.16,2.1)):
            yield from self.point(x,z,t)
        self.checkpoint('returned to the original opening room with the key',('WELCOME',))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "WELCOME" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 6200):
        raise ValueError("did not return the original placement key to WELCOME with all three lives")


control = RatBack().control
