"""Solve the original two-weight Rat Race lift and reach TOPVAT.

Use rat_opening.py's telemetry settings, plus PDPUSH*, PULV2 and PDBUTT2.
"""

import csv
import json

from fixtures.rat_opening import RatOpening


class RatLift(RatOpening):
    def play(self):
        yield from super().play()
        yield from self.ride_vator()

    def obj(self, name):
        return next(row for row in self.frame.entities.get(name, ()) if row['home_room'] == 'VATOR' and row['x'])

    def ball(self, name):
        row = self.obj(name)
        return float(row['x']), float(row['z'])

    def push_ball(self, name, axis, target, aligned):
        self.phase = f'rolling the original lift weight {name} along {axis}'
        end = self.t+4.5
        x, z = self.ball(name)
        sign = 1 if target > (x if axis == 'x' else z) else -1
        while self.t < end:
            x, z = self.ball(name)
            if sign * ((x if axis == 'x' else z) - target) >= 0:
                break
            if axis == 'x':
                yield self.steer(x+1.22*sign, z+max(-.24, min(.24, (z-aligned)*.8)))
            else:
                yield self.steer(x+max(-.24, min(.24, (x-aligned)*.8)), z+1.22*sign)
        else:
            raise ValueError(f'could not roll original lift weight {name}: {self.ball(name)}')
        yield from self.hold(.35)

    def lower_vator(self):
        yield from self.hold(.7)
        self.checkpoint('landed on the original lift room floor')
        # Hold the low position with the first weight on the floor switch.
        yield from self.point(124.0, -21.97, 1.15)
        yield from self.point(124.0, -20.87, .65)
        yield from self.push_ball('PDPUSHA', 'x', 119.79, -20.88)
        yield from self.hold(.35)
        bx, bz = self.ball('PDPUSHA')
        self.checkpoint(f'aligned first weight with the switch: {(bx,bz)}')
        yield from self.point(bx+1.31, -19.83, .92)
        yield from self.point(bx, -19.83, 1.02)
        yield from self.push_ball('PDPUSHA', 'z', -21.14, bx)
        self.checkpoint(f'placed first weight on the floor switch: {self.ball("PDPUSHA")}')
        yield from self.point(121.4, -22.05, 1.3)
        self.phase = 'waiting for the first weight to lower the lift'
        yield from self.wait_for(lambda:float(self.obj('PULV2')['y']) < 11.84, 8)
        self.checkpoint(f'first weight holds the lift down: {self.ball("PDPUSHA")}')

    def ride_vator(self):
        yield from self.lower_vator()

        # The second weight rolls into the far corner as VATOR activates.
        # Use the angled wall to guide it back into the open floor.
        bx, bz = self.ball('PDPUSHB')
        self.checkpoint(f'found second weight: {(bx,bz)}')
        yield from self.point(127.75, -21.85, 2.3)
        yield from self.point(128.40, -21.50, .72)
        self.phase = 'rolling the corner weight along the original angled wall'
        end = self.t+2.7
        while self.t < end:
            bx, bz = self.ball('PDPUSHB')
            if bx < 127.30:
                break
            yield self.steer(min(128.41, bx+.26), bz+1.14)
        yield from self.hold(.32)
        self.checkpoint(f'freed second weight from the corner: {self.ball("PDPUSHB")}')
        bx, bz = self.ball('PDPUSHB')
        yield from self.point(bx+1.30, max(-21.24, bz-.13), 1.05)
        yield from self.push_ball('PDPUSHB', 'x', 125.52, bz)
        bx, bz = self.ball('PDPUSHB')
        self.checkpoint(f'aligned second weight with the lift: {(bx,bz)}')
        yield from self.point(bx-1.15, -19.80, .88)
        yield from self.point(bx, -19.80, .75)
        yield from self.push_ball('PDPUSHB', 'z', -21.16, bx)
        yield from self.hold(.36)
        bx, bz = self.ball('PDPUSHB')
        self.checkpoint(f'freed second weight from the south wall: {(bx,bz)}')
        yield from self.point(bx+1.3, bz-1.35, .85)
        yield from self.point(bx-1.28, bz-1.35, 1.12)
        yield from self.point(bx-1.27, bz, .85)
        yield from self.push_ball('PDPUSHB', 'x', 123.92, bz)
        self.checkpoint(f'placed second weight on the lowered lift: {self.ball("PDPUSHB")}')
        # The weight inside the lowered cage now holds it at the bottom.
        # Clear the first weight so the cage rises when its own weight leaves.
        yield from self.point(121.2, -21.98, 1.35)
        bx, bz = self.ball('PDPUSHA')
        yield from self.point(bx+1.22, bz, .62)
        yield from self.push_ball('PDPUSHA', 'x', 117.48, bz)
        yield from self.point(122.4, -21.98, 1.72)
        self.checkpoint('the second weight holds the lift after clearing the switch')
        if float(self.obj('PULV2')['y']) > 12.18:
            raise ValueError('the second weight did not hold the lift')
        yield from self.point(123.25, -21.93, .67)
        self.phase = 'jumping through the center of the lowered lift cage'
        end = self.t+.87
        while self.t < end:
            yield ['ctrl', *self.steer(124.13, -21.77)]
        yield from self.hold(.12)
        self.checkpoint('boarded the low lift cage')
        if self.f('player_x') < 123.9:
            raise ValueError('did not board the lowered cage')
        bx, bz = self.ball('PDPUSHB')
        yield from self.point(bx-.91, bz+.39, .55)
        self.phase = 'rolling the second weight out of the lift'
        end = self.t+3
        while self.t < end:
            bx, bz = self.ball('PDPUSHB')
            if float(self.obj('PULV2')['y']) > 12.04:
                break
            yield self.steer(min(125.18, bx+1.17), bz+.28)
        yield from self.point(124.77, -21.98, .56)
        self.checkpoint('boarded the original lift and released the second weight')
        self.phase = 'waiting for the original lift ascent'
        yield from self.wait_for(lambda:self.f('player_y') > 19.60, 10)
        yield from self.jump((124.55, -21.98), (124.02, -21.98), (120.88, -21.98), 1.03)
        yield from self.point(120.61, -18.63, 1.42)
        self.checkpoint('rode the original lift to TOPVAT', ('TOPVAT',))


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "christ" or end["room"] != "TOPVAT" or end["replay"] != "0" or
            end["level_mode"] != "0" or int(end["lives"]) != 3 or float(end["player_y"]) < 19.6):
        raise ValueError("did not take the original two-weight lift to TOPVAT")

    lowered = held_by_cage_weight = False
    current_tick = None
    entities = {}

    def readings():
        return (float(entities["PDPUSHA"]["x"]), float(entities["PDPUSHB"]["x"]),
                float(entities["PULV2"]["y"]))

    with (output / "entities.csv").open(newline="") as source:
        for row in csv.DictReader(source):
            if row["room"] != "VATOR" or row["id"] not in ("PDPUSHA", "PDPUSHB", "PULV2"):
                continue
            if row["tick"] != current_tick:
                if len(entities) == 3:
                    switch_x, cage_x, height = readings()
                    lowered |= 117.58 < switch_x < 119.45 and height < 11.84
                    held_by_cage_weight |= switch_x < 117.58 and 123.80 < cage_x < 125.74 and height < 11.84
                    if lowered and held_by_cage_weight and height > 30:
                        return
                current_tick, entities = row["tick"], {}
            entities[row["id"]] = row
    raise ValueError("did not observe both original weights holding the elevator before the ascent")


control = RatLift().control
