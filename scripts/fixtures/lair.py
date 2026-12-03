"""Original normal Lair of the Lavalord route through the fuse pickup.

Run with verify_native_feedback.py, --guest-args='-wun.wpr un',
--clock-step 8, and --entity-ids='PLAYER,BOUNCEA,BOUNCEB'. This is a
direct start of the normal map, without the campaign frontend or a replay.
"""

import json

from fixtures.temple_waterway import Temple


class Lair(Temple):
    def __init__(self):
        super().__init__()
        self.start_lives = None
        self.start_score = None

    def control(self, frame):
        if (not frame.campaign or frame.campaign["level"] != "un" or
                "PLAYER" not in frame.entities):
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or self.row["level_mode"] != "0":
            raise ValueError("expected the normal original Lair map with live input")
        lives = int(self.row["lives"])
        if self.start_lives is None:
            self.start_lives = lives
            self.start_score = int(self.row["score"])
        elif lives < self.start_lives:
            self.checkpoint("lost a life in " + self.phase)
            raise ValueError("Lair rehearsal lost a life")
        return next(self.plan, None)

    def active(self, name):
        rows = self.frame.entities.get(name, ())
        if not rows:
            raise ValueError(f"include {name} in --entity-ids")
        return any(row["active"] == "1" for row in rows)

    def play(self):
        yield from self.hold(3)
        self.checkpoint("opening fall", ("ASTARTT",))
        if not self.active("BOUNCEA") or self.active("BOUNCEB"):
            raise ValueError("unexpected initial bouncer state")

        # Reach the switch from the upper floor of the east side passage.
        yield from self.wait_for(lambda: self.f("player_x") >= -47.9, 12, "up")
        yield from self.hold(.65)
        self.checkpoint("first lift", ("STBASK2T",))
        yield from self.hold(6)
        self.checkpoint("first lift descended", ("STBASK2T",))
        for x, z in ((-47.59, 14.10), (-44.30, 14.10), (-44.30, 16.72)):
            yield from self.go(x, z, 2, .24)
        yield from self.hold(6.5)
        self.checkpoint("second lift ascended", ("STBASK2T",))
        if self.f("player_y") < 25.3:
            raise ValueError("second lift did not reach its upper landing")
        yield from self.wait_for(lambda: self.f("player_x") < -46.29, 2, "down")
        yield from self.wait_for(lambda: self.f("player_x") < -49.3, 2, "down", "ctrl")
        yield from self.go(-53.10, 16.15, 2.5, .22)
        self.checkpoint("pressed the bouncer switch from the east", ("ASTARTT",))
        if self.active("BOUNCEA") or not self.active("BOUNCEB"):
            raise ValueError("the original switch did not enable the powered bouncer")

        yield from self.opening_bounce()
        self.checkpoint("powered bouncer reached the upper ledge", ("ASTARTT",))

        yield from self.go(-50.79, 25.20, 5, .23)
        yield from self.go(-50.81, 34.96, 5, .26)
        self.checkpoint("drop shaft portal", ("STBHAL2T",))
        yield from self.go(-43.66, 35.26, 3, .30)
        yield from self.hold(1)
        yield from self.approach_fuse_room()
        self.checkpoint("arrived at the fuse room", ("BEGINT",))
        if self.f("score") - self.start_score < 1000 or self.f("treasure") < 2:
            raise ValueError("expected the two upper ledge pearls")

        # Follow the lower slope west and jump onto the narrow fuse ledge.
        yield from self.go(-47.5, 42.5, 2, .30)
        yield from self.go(-52.5, 45.1, 2.5, .30)
        yield from self.go(-58.0, 49.0, 2.5, .30)
        yield from self.go(-69.81, 51.59, 4.5, .22)
        before_fuse = self.f("score")
        yield from self.go(-69.82, 51.59, 1, .17, jump=True)
        self.checkpoint("collected the bridge fuse", ("BEGINT",))
        if self.f("score") - before_fuse != 100:
            raise ValueError("missing the original 100-point fuse pickup")

    def opening_bounce(self):
        # Jump west onto the tilted plate, then steer east as it launches.
        yield from self.wait_for(lambda: self.f("player_x") < -61, 3, "down")
        yield from self.wait_for(lambda: self.f("player_y") > 24.65, 4, "down", "ctrl")
        yield from self.wait_for(lambda: self.f("player_x") > -52.95 and
                                self.f("player_y") > 29.3, 5, "up")
        yield from self.hold(.3)

    def approach_fuse_room(self):
        yield from self.go(-43.44, 42.20, 3, .22)


def verify(output):
    row = json.loads((output / "report.json").read_text())
    if (row["level"] != "un" or row["room"] != "BEGINT" or row["replay"] != "0" or
            float(row["player_x"]) > -69.3 or not 51 < float(row["player_z"]) < 52 or
            int(row["score"]) != 1100 or int(row["treasure"]) != 2 or int(row["lives"]) < 3):
        raise ValueError("did not collect the original fuse and two pearls with three lives")


control = Lair().control
