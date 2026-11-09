"""Beat King George in the stock FLINGYX boss layout with ordinary keys.

Use the private feedback runner with --guest-args='-wflingy.wpr flingyx',
--clock-step 8, --seconds 45 and --entity-ids='PLAYER,KINGG,KGHAM,KGBUT0S,KGBUT1S'.
Allow the original shaft fall to finish: leave MONTE_FEEDBACK_CLOSE_ON_STOP unset.
This test covers the shipped alternate layout, not the normal campaign handoff.
"""

import csv

from fixtures.aztec_circus_launcher import AztecCircusLauncher


class AztecCircusBoss(AztecCircusLauncher):
    def control(self, frame):
        if (not frame.campaign or frame.campaign["level"] != "flingyx" or
                "PLAYER" not in frame.entities):
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or self.row["level_mode"] != "0":
            raise ValueError("expected the original live boss layout")
        return next(self.plan, None)

    def king_health(self):
        return float(self.frame.entities["KINGG"][0]["health"])

    def checkpoints(self, targets):
        for x, z, duration in targets:
            yield from self.drive(x, z, duration)

    def press_hammer(self, index, *, wait=True):
        front = 27.24 if index == 0 else 45.0
        back = 25.57 if index == 0 else 46.74
        if wait:
            # The king moves even when Max is behind the guard posts. Start
            # the jump while he is close to the hammer's sweep at Z 36.12.
            deadline = self.t + 9
            while self.t < deadline:
                x, _, z = self.entity_xyz("KINGG")
                if -42 < x < -34.9 and abs(z - 36.12) < 1.9:
                    break
                yield ()
        initial = self.king_health()
        yield from self.drive(-38.45, front, 1.15, jump=True)
        yield from self.hold(.48)
        self.checkpoint(f"hammer {index}: King George health {self.king_health():g}")
        if self.king_health() != initial - 3:
            raise ValueError("the original hammer did not hit King George")
        yield from self.drive(-38.45, back, .72, jump=True)

    def play(self):
        self.checkpoint("stock Aztec Circus boss start", ("KGROOMX",))
        # The front gap between the guard posts is narrower than Max's
        # collision shape. Approach each raised switch from behind it.
        yield from self.checkpoints(((-35.86, 30.3, 2.1), (-36.25, 25.57, 1.8),
                                     (-38.45, 25.57, 1)))
        yield from self.press_hammer(0, wait=False)
        yield from self.checkpoints(((-36.18, 25.57, 1), (-35.7, 31, 1.8),
                                     (-33, 39.2, 2.55), (-36.22, 46.7, 2.35),
                                     (-38.45, 46.75, 1)))
        yield from self.press_hammer(1)
        yield from self.checkpoints(((-36.19, 46.75, 1), (-35.7, 40.2, 2),
                                     (-33, 32.5, 2.4), (-36.24, 25.57, 2.35),
                                     (-38.45, 25.57, 1)))
        yield from self.press_hammer(0)

        # The arena permits an original life loss and keeps the damaged king
        # and active switch. Recheck the current position on the approach.
        for _ in range(3):
            if self.f("player_z") < 31:
                yield from self.checkpoints(((-36.18, 25.57, 1), (-35.66, 32, 2.1)))
            if self.f("player_z") < 42:
                yield from self.checkpoints(((-34.1, 39.95, 2.45), (-36.05, 43.33, 1.42)))
            yield from self.checkpoints(((-36.25, 46.73, 1.32), (-38.45, 46.74, 1.02)))
            if self.f("player_z") > 46 and abs(self.f("player_x") + 38.45) < .8:
                yield from self.press_hammer(1)
                break
        else:
            raise ValueError("did not reach the final hammer switch")

        yield from self.hold(3)
        if self.f("score") != 5000:
            raise ValueError("the original King George defeat did not award 5,000 points")
        self.checkpoint("defeated King George in the stock boss layout")
        yield from self.checkpoints(((-36.25, 46.8, 1), (-35.7, 40.95, 1.85),
                                     (-40.3, 36.12, 2.05), (-47.35, 36.13, 2.42)))
        yield from self.wait_for(lambda: self.room == "ENDIT" and self.f("player_y") < 74, 8)
        self.checkpoint("falling toward the original Aztec Circus finish", ("ENDIT",))


def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "flingyx" and row["room"] == "ENDIT" and
                   row["replay"] == "0" and row["campaign_enabled"] == "0" and
                   row["exit_flag"] == "1" and row["state"] == "4" and
                   int(row["score"]) == 5000 for row in csv.DictReader(file)):
            raise ValueError("the original Aztec Circus boss-layout finish did not fire")


control = AztecCircusBoss().control
