"""Return to the Dragonfly junction with the original west key."""

import json

from fixtures.dragonfly_campaign_west import DragonflyCampaignWest


class DragonflyCampaignReturn(DragonflyCampaignWest):
    def leave_nickpit(self):
        self.phase = "waiting for the original pit floor to reach the top"
        yield from self.wait_for(lambda: self.f("player_y") > 35.83, 10)
        self.checkpoint("rode the original NICKPIT floor back up")
        yield from self.steer((-45.20, -101.92), 1.68)
        yield from self.steer((-45.20, -95.25), 2.26)
        self.checkpoint("at the original NICKPIT exit takeoff")
        yield from self.steer((-45.20, -93.48), 1.16, jump=True)
        if self.room == "NICKPIT":
            yield from self.hold(.22)
            yield from self.steer((-45.20, -93.38), 1.10, jump=True)
        if self.room == "NICKPIT":
            # A higher lift phase leaves Max on the portal sill after the
            # second jump. Finish crossing before the pit floor sinks.
            yield from self.steer((-45.20, -93.33), 1.10)
        if self.room == "NICKPIT":
            yield from self.hold(.15)
            yield from self.steer((-45.20, -93.25), 1.22, jump=True)
        self.checkpoint("returned to TOKEY2", ("TOKEY2", ))

    def play(self):
        yield from super().play()
        yield from self.leave_nickpit()
        yield from self.return_west_key_corridor()
        # Turn while still behind the doorway, then stay clear of the guard.
        yield from self.aim(0)
        yield from self.steer((-54.12, -81.67), .84)
        self.checkpoint("returned to SHSWING", ("SHSWING",))
        yield from self.steer((-55.81, -77.91), 1.52)
        self.checkpoint("at the original reverse SHSWING drop")
        self.phase = "returning downstream in SHSWING"
        yield from self.wait_for(lambda: self.f("player_z") > -61, 9, "down")
        self.checkpoint("arrived at the south SHSWING current edge")
        yield from self.steer_water(-58.06, -57.15, 1.55, True)
        if self.room == "SHSWING":
            yield from self.hold(.20)
            yield from self.steer_water(-58.06, -56.93, 1.10, True)
        self.checkpoint("returned from SHSWING to L", ("L", ))
        for x, z, secs in ((-57.35, -55.3, 1.05), (-55.95, -52.2, 1.4), (-56.16, -48.1, 1.5),
                         (-53.8, -44.22, 1.6)):
            yield from self.steer((x, z), secs, jump=True)
        yield from self.leave_guard_hall()
        self.checkpoint("returned to STREAMER", ("STREAMER", ))
        yield from self.steer((-40, -36.05), 2.25)
        self.checkpoint("reached the downstream bank", ("STREAMER", ))
        for x, z, secs in ((-39.32, -32.12, 1.05), (-41.36, -28.35, 1.18),
                         (-40.78, -24.52, 1.18), (-40.20, -20.96, 1.18),
                         (-37.34, -17.91, 1.18), (-39.35, -13.79, 1.18),
                         (-37.0, -10.65, 1.20)):
            yield from self.steer((x, z), secs, jump=True, maximum=4.45)
            yield from self.steer((x, z), .09 if z == -32.12 else .15)
            self.checkpoint(f"reverse STREAMER stone near {z}")
            if self.f("player_y") < 33.65:
                raise ValueError("missed a reverse STREAMER stepping stone")
        yield from self.steer((-38.21, -10.58), .65)
        yield from self.steer((-38.23, -4.02), 2.25)
        yield from self.steer((-36.11, -4.06), .97, jump=True)
        yield from self.hold(.17)
        self.checkpoint("at the low end of the original STREAMER ramp")
        yield from self.steer((-35.95, -7.55), 1.42)
        self.checkpoint("reached the STREAMER ramp top")
        yield from self.steer((-33.45, -7.70), 1.08, jump=True, maximum=4.45)
        self.checkpoint("jumped onto the TSQUARE return shelf")
        yield from self.steer((-30.10, -7.79), 1.40)
        self.checkpoint("returned with the west key", ("TSQUARE", ))

    def leave_guard_hall(self):
        yield from self.steer((-51.2, -40.25), 1.65, jump=True)
        yield from self.steer((-46.9, -40.24), 1.55, jump=True)

    def return_west_key_corridor(self):
        for x, z, secs in ((-45.23, -87.79, 2.15), (-48.62, -82.0, 2.18), (-52.57, -81.72, 1.53)):
            yield from self.steer((x, z), secs)


control = DragonflyCampaignReturn().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    expected = {"room": "TSQUARE", "level": "water", "campaign_index": "3",
                "campaign_enabled": "1", "level_mode": "0", "replay": "0", "exit_flag": "0"}
    if any(end[key] != value for key, value in expected.items()) or int(end["score"]) != 7500:
        raise ValueError("expected to return to the original junction with the west key")
