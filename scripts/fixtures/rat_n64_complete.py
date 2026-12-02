"""Drive the portable normal Rat Race along the native campaign route."""
from dataclasses import replace

from fixtures.cat_caves import CatCaves
from fixtures.rat_complete import RatComplete
from fixtures.rat_n64_lift_entry import ENTITY_NAMES as LIFT_ENTITIES, RatPortableOpening

ENTITY_FRAMES = True
ENTITY_NAMES = (*LIFT_ENTITIES, "ATEKEY", "ATE", "SCORE", "RINGKEY", "BUMP0", "BUMP2",
                "BUMP5", "BUMP8", "SPBLOX", "CONCHE", "GOLD", "HATCH")


class RatPortable(RatPortableOpening, RatComplete):
    key_earned = False
    recovered_at_west_ledge = False

    enemy = CatCaves.enemy

    def fight_limits(self, name):
        return 1.9, 1.7, 2.14

    def boss(self):
        self.arena = True
        points = self.f("score")
        # The portable Boss Rat can follow Max off the island. Face it from
        # the west floor, then use the ordinary north ramp to reach the hatch.
        yield from self.point(140.1, 13.1, 1.3)
        yield from self.point(142.1, 4.22, 2.7)
        yield from CatCaves.fight(self, "BOSSRAT", points + 5000, 80)
        yield from self.exit_arena("RATEND")
        yield from self.wait_for(lambda: self.row["state"] == "4", 8)

    def get_placement_key(self):
        yield from super().get_placement_key()
        self.key_earned = True

    def control(self, frame):
        if frame.campaign and frame.campaign["rope_horizontal"] == "1":
            frame = replace(frame, campaign={**frame.campaign, "locomotion": "5"})
        row = frame.campaign
        if (row and self.key_earned and not self.recovered_at_west_ledge
                and row["room"] == "DROPS" and int(row["lives"]) == self.start_lives - 1):
            self.start_lives = int(row["lives"])
            self.recovered_at_west_ledge = True
        keys = super().control(frame)
        if keys is None or not self.recovered_at_west_ledge:
            return keys
        # The west ledge is the authored regeneration point. Guards remain
        # on the return path through the fork and the first room.
        room, height = row["room"], float(row["player_y"])
        exposed = room == "THEREST" or (room in ("F", "WELCOME") and height < -.6)
        if exposed and "takeoff" not in self.phase and self.phase != "lining up original jump":
            tick = int(row["tick"])
            if tick % 28 < 5:
                keys = [*keys, "ctrl"]
            if tick % 14 < 7:
                keys = [*keys, "space"]
        return keys

    def leave_placement_key_room(self):
        for keys in super().leave_placement_key_room():
            if self.recovered_at_west_ledge:
                break
            yield keys

    def reverse_drops(self):
        if self.recovered_at_west_ledge:
            yield from self.point(105.95, -36.08, 1.2)
            self.checkpoint("returned to north fork after regeneration", ("FLEFT",))
        else:
            yield from super().reverse_drops()

    def approach_rocking_plank(self):
        # Land after socketing the ring, then skirt the shaft on its north lip.
        yield from self.hold(.65)
        yield from self.point(2.12, 7.10, .86)
        yield from self.hold(.6, *self.steer(2.1, 6.4))
        for x, z, seconds in ((2.1, 6.4, .65), (.94, 6.4, 1.12),
                              (-.81, 6.4, 1.32), (-1.34, 6.4, 1.27),
                              (-1.34, 8.31, .8)):
            yield from self.point(x, z, seconds)

    def point(self, x, z, seconds):
        if self.room in ("SHOOT", "MRBOT") and (x, z) in ((-15.2, -7.13), (-12.75, -7.13)):
            # Guards can hold Max back in the upper return corridor.
            end = self.t + seconds + 1.5
            while self.t < end:
                if abs(self.f("player_x") - x) < .07 and abs(self.f("player_z") - z) < .10:
                    break
                keys = self.steer(x, z)
                if int(self.row["tick"]) % 14 < 7:
                    keys.append("space")
                yield keys
            return
        if self.room == "VATOR" and (x, z) == (127.75, -21.85):
            # On this approach the second ball rests farther north. Go around
            # the lift cage and roll the ball south to the original angled wall.
            yield from super().point(127.3, -21.85, 2.4)
            bx, bz = self.ball("PDPUSHB")
            yield from super().point(bx - 1.7, bz - 1.35, 2.0)
            yield from super().point(bx, bz - 1.35, 1.1)
            yield from self.push_ball("PDPUSHB", "z", -20.50, bx)
        yield from super().point(x, z, seconds)


route = RatPortable()


def control(frame):
    return route.control(frame)
