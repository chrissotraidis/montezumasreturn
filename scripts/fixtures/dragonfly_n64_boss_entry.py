"""Drive the normal Dragonfly route with portable actor and rope observations."""
import math
from dataclasses import replace

from fixtures.dragonfly_campaign_finish import DragonflyCampaignFinish
from fixtures.dragonfly_n64_west_return import DragonflyN64WestReturn, ENTITY_NAMES as WEST_ENTITIES


class DragonflyN64BossEntry(DragonflyCampaignFinish, DragonflyN64WestReturn):
    def finish_dragonfly(self):
        yield from self.use_octopus_sockets()
        yield from self.take_updraft()

    def swim_to(self, tx, ty, tz, seconds, tolerance, finished=None):
        for keys in super().swim_to(tx, ty, tz, seconds, tolerance, finished):
            if self.room in ("PLUNGE", "PLDOWN", "PL2DOWN", "PL2UP", "PLUP"):
                # Keep thrust on through the curved pipe while turning toward its next bend.
                x, y, z, yaw = self.xyzh()
                turn = math.remainder(math.atan2(tx-x, z-tz)-yaw, math.tau)
                tilt = math.atan2(ty-y, math.hypot(tx-x, tz-z))-self.f("pitch")
                if abs(turn) < 1.36 and abs(tilt) < .8 and "ctrl" not in keys:
                    keys = [*keys, "ctrl"]
            yield keys

    def leave_gun_pool(self):
        yield from self.aim(0)
        yield from self.steer_water(24.62, -18.40, 2.30, True)
        yield from self.steer((25.90, -17.69), .90)
        for _ in range(2):
            yield from self.steer((28.58, -17.57), 1.31)
            yield from self.hold(1.4)
            if self.f("player_y") < -8.90:
                self.checkpoint("settled on the GUN ramp", ("GUN",))
                return
        raise ValueError("did not reach the GUN ramp from the bank")

    def find_gun_block(self):
        return next((row for row in self.frame.entities.get("", ())
                     if row["home_room"] == "GUN" and row["kind"] == "3"
                     and float(row["x"]) > 26.90 and -9.50 < float(row["y"]) < -7.90), None)

    def land_nj_shelf(self):
        yield from self.hold(5.0, "up")
        if self.f("player_y") < 25:
            raise ValueError("missed the north NJ shelf")
        yield from self.steer((40.38, -72.25), 2, maximum=5.9)
        self.checkpoint("crossed the high NJ shelf", ("NJ",))

    def step_off_nj_shelf(self):
        yield from self.steer((56.83, -56.09), .026, jump=self.f("player_y") > 24)

    def control(self, frame):
        # Native active means enabled even before a statue guard wakes its AI.
        if frame.campaign and frame.campaign["room"] == "STATUES":
            entities = frame.entities.copy()
            for name in ("NICKDY1", "NICKDY2"):
                entities[name] = [dict(row, active=row["enabled"]) for row in entities.get(name, ())]
            frame = replace(frame, entities=entities)
        return super().control(frame)


ENTITY_NAMES = (*WEST_ENTITIES, "NICKDY1", "NICKDY2", "NKDOOR", "VENTOR",
                *(f"SPIKE{i}" for i in range(6)), "OCF2", "OCTZ2", "OCF1", "FANFORCE", "WEXIT")
control = DragonflyN64BossEntry().control
