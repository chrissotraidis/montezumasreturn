"""Complete normal Temple and verify the original campaign save.

Use the default menu script, an eight ms test clock, and
MONTE_ENTITY_ANONYMOUS_ROOM=JEFFER. Do not close on controller stop: the
original end action and results save follow the last directional input.
"""

import csv

from audit_profile import inspect, read_profile
from fixtures.temple_boss import TempleBoss
from fixtures.temple_drum import TempleDrum
from fixtures.temple_jeffer import TempleJeffer
from fixtures.temple_rope_climb import TempleRopeClimb
from fixtures.temple_to_rope import TempleToRope
from verify_native_profile import PLAYER


class CompleteTemple(TempleJeffer, TempleDrum, TempleRopeClimb):
    def play(self):
        yield from TempleToRope.play(self)
        yield from self.enter_jeffer()
        yield from self.raise_south_bridge()

        # Walk around the raised lip of the still-lowered west bridge.
        yield from self.aim(0)
        yield from self.steer_water(-49.05, -121.31, 4.00)
        yield from self.steer_water(-55.73, -121.32, 2.33)
        self.checkpoint("floor approach south of the lowered bridge", ("EXIT",))
        yield from self.drum_bridge()

        yield from self.steer_water(-55.74, -124.2, 3)
        yield from self.steer_water(-55.73, -121.05, 1.15)
        yield from self.climb_rope()
        yield from self.dismount_to_pad()
        yield from self.cross_raised_bridges()
        yield from self.walk_to_gog()
        yield from self.finish_temple()

    def cross_raised_bridges(self):
        # Jump beside the rope. The center line catches it again.
        yield from self.steer_water(-54.66, -121.56, .62)
        yield from self.steer_water(-54.66, -125.34, 1.12, True)
        if (self.f("player_y") < -35.55 or self.f("player_z") > -124.50
                or self.row["locomotion"] == "4"):
            raise ValueError("missed the first raised bridge")
        self.checkpoint("landed on first raised Exit bridge")
        yield from self.steer_water(-55.56, -134.7, 3.15)
        if self.f("player_y") < -35.55:
            raise ValueError("fell off a raised bridge segment")
        self.checkpoint("crossed both original raised bridge segments")
        yield from self.steer_water(-55.57, -137.28, .97, True)
        yield from self.steer_water(-55.64, -146.80, 2.85)
        self.checkpoint("entered TOJAG", ("TOJAG",))

    def walk_to_gog(self):
        for x, z, seconds in (
            (-56.42, -149.0, .75), (-57.16, -151.43, .77),
            (-57.79, -153.22, .60), (-59.52, -155.03, .74),
            (-61.37, -156.86, .74), (-63.01, -157.86, .57),
            (-65.15, -158.69, .72), (-67.26, -159.24, .74),
            (-69.63, -159.24, .82), (-78.08, -159.26, 2.48),
            (-80.44, -164.78, 1.82), (-81.08, -165.32, .49),
        ):
            yield from self.steer_water(x, z, seconds)
        self.checkpoint("original campaign boss checkpoint", ("PLACE",))
        self.phase = "Gog checkpoint"
        yield from self.wait_for(lambda: self.row["checkpoint"] == "1", 4)
        yield from self.aim(-1.57)
        yield from self.go(-83.05, -165.43, 3.3, .27)
        self.checkpoint("touched Gog button")
        yield from self.hold(3.20)

    def finish_temple(self):
        score = self.f("score")
        yield from TempleBoss.fight(self, "GOG", 126)
        self.phase = "waiting for Gog's original death action"
        yield from self.wait_for(lambda: self.f("score") >= score + 5000, 8)
        self.checkpoint("Gog defeat awarded 5,000 points")
        yield from self.aim(-1.57)
        yield from self.go(-92.6, -165.35, 4, .31)
        yield from self.go(-105, -165.80, 4.5, .32)
        yield from self.go(-121.60, -165.94, 6, .25)
        self.phase = "dropping into the Temple finish zone"
        yield from self.wait_for(lambda: self.room == "SEEYA" and self.f("player_y") < -54, 9)
        self.checkpoint("falling toward original normal Temple finish trigger")

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["campaign_enabled"] != "1" or self.row["replay"] != "0":
            raise ValueError("expected original campaign gameplay")
        if self.f("lives") == 0:
            raise ValueError("Temple run lost its last life")
        if self.opening is not None:
            keys = self.opening(frame)
            if keys is not None:
                return keys
            self.opening = None
        return next(self.plan, None)


control = CompleteTemple().control


def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        rows = csv.DictReader(file)
        first = next(rows, None)
        if not first or first["room"] != "CANNY" or first["checkpoint"] != "0":
            raise ValueError("expected to start from the unearned Temple entrance")
        finish = next((row for row in rows
                       if row["level"] == "t1" and row["room"] == "SEEYA"
                       and row["campaign_index"] == "0" and row["campaign_enabled"] == "1"
                       and row["replay"] == "0" and row["exit_flag"] == "1"
                       and row["state"] == "4" and row["checkpoint"] == "1"), None)
        if not finish or int(finish["score"]) < 8200:
            raise ValueError("the original normal Temple exit did not fire after Gog")
    saved = inspect(read_profile(output / "profile" / PLAYER))
    stage = saved["stages"][0]
    if (saved["highest_unlocked_stage_index"] != 1
            or stage["best_score"] < int(finish["score"])
            or not stage["boss_start"]["available"]
            or stage["boss_start"]["treasures_found"] < 1):
        raise ValueError("the original game did not persist the earned checkpoint and unlock")
