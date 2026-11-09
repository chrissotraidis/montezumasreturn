"""Defeat the original elevator guard after opening the three Aztec gates.

Use aztec_circus_east.py's feedback settings and trace SQGLEN. The route
uses one original launcher checkpoint respawn; the game retains damage.
"""

import math

from fixtures.aztec_circus_east import AztecCircusEast


class AztecCircusGuard(AztecCircusEast):
    def control(self, frame):
        if (not frame.campaign or frame.campaign["level"] != "flingy" or
                "PLAYER" not in frame.entities):
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or self.row["level_mode"] != "0":
            raise ValueError("expected the original normal map with live input")
        if int(self.row["lives"]) <= 0:
            raise ValueError("no lives remain in the original normal map")
        return next(self.plan, None)

    def return_from_checkpoint(self):
        self.checkpoint("returned to the original launcher checkpoint", ("BASHOOT2",))
        yield from self.hold(.55)
        yield from self.drive(28.17, 105.50, 1.35)
        if any(self.active(gate) for gate in ("WLINK", "SLINK", "ELINK")):
            raise ValueError("the original checkpoint did not retain the launcher gates")
        yield from self.enter_south_hall()
        yield from self.cross_south_hall()

    def fight_elevator_guard(self):
        self.phase = "fighting the original elevator guard"
        previous_lives = int(self.row["lives"])
        deadline = self.t + 65
        next_hit = press_until = 0
        key = "shift"
        attacks = 0
        while self.t < deadline:
            lives = int(self.row["lives"])
            if lives < previous_lives:
                if lives < 2:
                    raise ValueError("lost a second life during the elevator fight")
                previous_lives = lives
                yield from self.return_from_checkpoint()
                self.phase = "fighting the damaged original elevator guard"
                next_hit = press_until = 0
            rows = self.frame.entities.get("SQGLEN", ())
            if not rows or not rows[0]["health"]:
                raise ValueError("include SQGLEN in the live entity trace")
            target = rows[0]
            if float(target["health"]) <= 0:
                yield from self.hold(.85)
                self.checkpoint("defeated the original elevator guard", ("SQUIRTUP",))
                return
            x, _, z, yaw = self.xyzh()
            dx = float(target["x"]) - x
            dz = float(target["z"]) - z
            angle = math.remainder(math.atan2(dx, -dz) - yaw, math.tau)
            distance = math.hypot(dx, dz)
            keys = []
            if abs(angle) > .11:
                keys.append("right" if angle > 0 else "left")
            if abs(angle) < .9 and distance > 1.04:
                keys.append("up")
            if abs(angle) < .48 and distance < 1.27 and self.t >= next_hit:
                attacks += 1
                next_hit = self.t + .31
                press_until = self.t + .10
                key = "space" if attacks % 3 == 1 else "shift"
            if self.t < press_until:
                keys.append(key)
            yield keys
        raise ValueError("did not defeat the original elevator guard")

    def play(self):
        yield from super().play()
        yield from self.fight_elevator_guard()


control = AztecCircusGuard().control
