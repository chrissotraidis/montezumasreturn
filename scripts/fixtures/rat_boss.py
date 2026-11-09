"""Defeat the original Rat Boss and exit the alternate CHRISTX layout."""

import csv
import math

from fixtures.rat_opening import RatOpening


class RatBoss(RatOpening):
    def control(self, frame):
        if not frame.campaign or frame.campaign["level"] != "christx" or "PLAYER" not in frame.entities:
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or not self.f("lives"):
            raise ValueError("expected a live original Rat Race boss run")
        return next(self.plan, None)

    def play(self):
        yield from self.hold(1)
        self.checkpoint("started original alternate Rat Race arena", ("RBOSSX",))
        yield from self.mount_island()
        yield from self.fight_on_island()
        self.phase = "waiting for the original Boss Rat death"
        yield from self.wait_for(lambda: self.f("score") >= 5000, 7)
        self.checkpoint("defeated the original Boss Rat")
        yield from self.exit_arena("RATENDX")

    def exit_arena(self, room):
        if self.f("player_y") < 6 or self.f("player_z") < 6.4:
            yield from self.remount_island()
        # Wait on the island beside the hatch. Standing on it carries Max
        # upward when the original death action raises it.
        yield from self.point(148.82, 12.04, 2.45)
        self.phase = "waiting beside the hatch for its original lift"
        yield from self.wait_for(lambda: any(r["active"] == "1" and r["y"] and float(r["y"]) > 6.96
                                            for r in self.frame.entities.get("HATCH", ())), 42)
        self.checkpoint("original hatch raised clear of the exit shaft")
        self.phase = "dropping into the original open hatch"
        end = self.t + 42
        while self.t < end and not (self.room == room and self.f("player_y") < -3):
            yield self.steer(150.90, 12.05)
        self.checkpoint("fell into the original Rat Race exit", (room,))

    def fight_on_island(self, initial_score=0):
        self.phase = "aiming at the boss from the raised island"
        end = self.t + 145
        kick_at = -4
        health = 8.0
        saw = False
        while self.t < end:
            if self.f("score") >= initial_score + 5000:
                return
            x, y, z, yaw = self.xyzh()
            if y < 5.55:
                self.checkpoint("returning after a knockback from the island")
                yield from self.remount_island()
                continue
            target = next((r for r in self.frame.entities.get("BOSSRAT", ())
                           if r["active"] == "1" and r["x"]), None)
            if target is None:
                if saw:
                    return
                yield ()
                continue
            saw = True
            bx, bz, bvx, bvz = (float(target[k]) for k in ("x", "z", "vx", "vz"))
            hp = float(target["health"])
            if hp < health:
                self.checkpoint(f"Boss Rat health fell to {hp:.2f}")
                health = hp
            if hp <= 0:
                return
            dx, dz = bx - x, bz - z
            distance = max(.05, math.hypot(dx, dz))
            face = math.remainder(math.atan2(dx + .06 * bvx, -dz - .06 * bvz) - yaw, math.tau)
            tx = max(145.93, min(155.87, bx - .52 * dx / distance + .09 * bvx))
            tz = max(7.04, min(17.02, bz - .52 * dz / distance + .09 * bvz))
            keys = self.steer(tx, tz)
            if abs(face) > .095:
                keys.append("right" if face > 0 else "left")
            if (distance < 2.30 and abs(face) < .47 and self.t >= kick_at + .24 and
                    self.row["combat_phase"] == "0"):
                kick_at = self.t
            if 0 <= self.t - kick_at < .12:
                keys.append("space")
            yield keys
        raise ValueError("original Boss Rat was not defeated")

    def remount_island(self):
        x, _, z, _ = self.xyzh()
        if z > 17.8:
            side = 157.35 if x > 150.9 else 143.35
            yield from self.point(side, max(18.38, z), abs(x - side) / 2.8 + .55)
        else:
            side = 157.35 if x > 151.0 else 143.35
        if self.f("player_z") > 5.5:
            yield from self.point(side, 3.44, abs(self.f("player_z") - 3.44) / 2.8 + .58)
        distance = math.hypot(150.91 - self.f("player_x"), .95 - self.f("player_z"))
        yield from self.point(150.91, .95, distance / 2.9 + .65)
        yield from self.jump((150.91, .51), (150.91, 1.14), (150.91, 2.80), .93)
        yield from self.jump((150.91, 2.72), (150.91, 3.25), (150.91, 6.93), 1.16)
        if self.f("player_y") < 6.0:
            raise ValueError("could not reenter the raised island")

    def mount_island(self):
        yield from self.point(140.1, 13.1, 1.3)
        yield from self.point(142.1, 4.22, 2.7)
        yield from self.point(146.7, 1.02, 1.75)
        yield from self.point(150.91, .95, 1.6)
        self.checkpoint("at the north launch wedge")
        yield from self.jump((150.91, .51), (150.91, 1.14), (150.91, 2.80), .93)
        self.checkpoint("on the original north wedge")
        if self.f("player_y") < 5:
            raise ValueError("did not mount the north wedge")
        yield from self.jump((150.91, 2.72), (150.91, 3.25), (150.91, 6.93), 1.16)
        self.checkpoint("mounted the original Boss Rat island")
        if self.f("player_y") < 6.0:
            raise ValueError("did not land on the original Rat Race island")


def verify(output):
    with (output / "campaign.csv").open(newline="") as source:
        if not any(row["level"] == "christx" and row["room"] == "RATENDX" and row["replay"] == "0" and
                   row["state"] == "4" and row["exit_flag"] == "1" and int(row["score"]) == 5000
                   for row in csv.DictReader(source)):
            raise ValueError("the original alternate Rat Race exit did not fire")


control = RatBoss().control
