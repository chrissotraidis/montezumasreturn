"""Climb the seven original ramps while SPIRAL's ceiling switch is active."""

import json
import math

from fixtures.rat_spiral_return import RatSpiralReturn


def fast_steer(route, target_x, target_z):
    x, _, z, yaw = route.xyzh()
    vx = max(-5.05, min(5.05, 7.1 * (target_x - x))) - route.player_v("x")
    vz = max(-5.05, min(5.05, 7.1 * (target_z - z))) - route.player_v("z")
    forward = vx * math.sin(yaw) - vz * math.cos(yaw)
    right = vx * math.cos(yaw) + vz * math.sin(yaw)
    keys = []
    if abs(forward) > .25:
        keys.append("up" if forward > 0 else "down")
    if abs(right) > .24:
        keys.append("x" if right > 0 else "z")
    return keys


class RatSpiralAscent(RatSpiralReturn):
    def play(self):
        yield from super().play()
        yield from self.climb_spiral()
        yield from self.leave_spiral()

    def climb_spiral(self):
        yield from self.point(51.81,7.16,2.60)
        yield from self.point(56.22,7.13,1.55)
        yield from self.point(56.31,6.22,.69)
        yield from self.aim(math.pi/4)
        self.phase = "pressing the original SPIRAL ceiling switch"
        end=self.t+1.35
        while self.t<end:
            block=next((r for r in self.frame.entities.get('SPBLOX',()) if r['y']),None)
            if block and float(block["y"]) > 4.08:
                break
            yield fast_steer(self,57.75,6.20)
        else:
            raise ValueError('missed the original SPIRAL switch')
        trigger=self.t
        self.checkpoint('raised the original SPIRAL overhead blocker')
        self.phase = "returning quickly to the first rising spiral ramp"
        end=self.t+.66
        while self.t<end and (self.f('player_x')>56.30 or self.f('player_z')>5.60):
            yield fast_steer(self,55.80,5.42)
        self.checkpoint('first SPIRAL ramp takeoff after switch')
        end=self.t+1.01
        start=self.t
        while self.t<end:
            keys=fast_steer(self,54.30,5.93)
            if self.t < start + .25:
                keys.append('ctrl')
            yield keys
            x,y,z,_=self.xyzh()
            surface=-3.34+.473*(z-5.04)+.54
            if self.t>start+.64 and x<54.5 and 5.52<z<6.15 and abs(y-surface)<.17:
                break
        self.checkpoint('mounted the first original SPIRAL ramp')
        if self.f('player_y') < -2.85:
            raise ValueError('missed first SPIRAL ramp with the ceiling raised')
        # Each tuple gives the lip, landing, jump hold, and landing surface height.
        ramps=(
            ((54.12,6.36),(54.66,9.07),.48,lambda x,z:-1.38+.334*(x-54.68+z-8.09)),
            ((55.32,9.43),(57.65,9.79),.28,lambda x,z:.35+.466*(x-57.25)),
            ((58.52,9.69),(61.03,9.04),.09,lambda x,z:1.52+.334*(x-59.88+9.10-z)),
            ((61.38,8.58),(61.67,6.24),.10,lambda x,z:2.62+.466*(6.95-z)),
            ((61.65,5.58),(60.84,3.52),.09,lambda x,z:3.72+.334*(62.01-x+3.31-z)),
            ((60.66,3.26),(57.45,2.54),.19,lambda x,z:4.81+.466*(58.75-x)),
            ((57.23,2.56),(55.04,2.56),.48,lambda x,z:6.66),
        )
        # Aim beyond intermediate landings to preserve speed for the next ramp.
        drives={
            2:(54.73,9.14), 3:(57.98,9.70), 4:(61.22,8.86),
            5:(61.59,6.00), 6:(60.73,3.45), 7:(57.21,2.52),
        }
        for number,(lip,land,charge,floor) in enumerate(ramps,2):
            lx, lz = lip
            tx, tz = land
            dx,dz=tx-lx,tz-lz
            scale=math.hypot(dx,dz)
            self.phase=f'running toward the lip before original SPIRAL ramp {number}'
            end=self.t+.82
            while self.t<end:
                x,y,z,_=self.xyzh()
                if (x-lx)*dx+(z-lz)*dz > -.055*scale:
                    break
                yield fast_steer(self,tx,tz)
            self.checkpoint(f'SPIRAL takeoff {number} at timer +{self.t-trigger:.2f}s')
            start=self.t
            old_vy=self.player_v('y')
            self.phase=f'jumping to original SPIRAL ramp {number}'
            while self.t<start+1.16:
                keys=fast_steer(self,*drives.get(number,land))
                if self.t < start + charge:
                    keys.append('ctrl')
                yield keys
                x,y,z,_=self.xyzh()
                vy=self.player_v('y')
                ramp_vy=floor(x+self.player_v('x'),z+self.player_v('z'))-floor(x,z)
                if (self.t>start+.52 and math.hypot(x-tx,z-tz)<.51 and
                        abs(y-floor(x,z)-.54)<.15 and (abs(vy-ramp_vy)<.25 or old_vy<-.30 and vy-old_vy>.39)):
                    break
                old_vy=vy
            self.checkpoint(f'SPIRAL landing {number} at timer +{self.t-trigger:.2f}s')
            x,y,z,_=self.xyzh()
            if y<floor(tx,tz)+.22 or math.hypot(x-tx,z-tz)>.85:
                raise ValueError(f'missed original SPIRAL ramp {number}')
        yield from self.jump((54.32,2.57),(54.12,1.69),(54.11,-.70),.99)
        if self.f('player_y') < 7.68:
            raise ValueError('missed original SPIRAL upper balcony')

    def leave_spiral(self):
        yield from self.point(62.34, -1.64, 2.90)
        yield from self.point(58.15, -2.99, 1.65)
        yield from self.point(58.10, -6.35, 1.31)
        self.checkpoint("climbed original SPIRAL back into SPIBOUND", ("SPIBOUND",))
        for x, z, seconds in ((56.75, -7.16, .76), (54.13, -7.76, 1.02),
                              (52.90, -8.62, .78), (52.48, -10.08, .84),
                              (52.47, -12.55, .99)):
            yield from self.point(x, z, seconds)
        self.checkpoint("returned to WELCOME with the original flower key", ("WELCOME",))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "WELCOME" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or int(end["score"]) != 14900):
        raise ValueError("did not climb the original timed SPIRAL back to WELCOME")


control = RatSpiralAscent().control
