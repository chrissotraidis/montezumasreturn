r"""Play the original Temple through Jeffer and raise SouthBridge using keys.

Run through the normal retail menus with the private feedback fixture:

    MONTE_ENTITY_ANONYMOUS_ROOM=JEFFER scripts/verify_native_feedback.py \
      build/native/jeffer --route scripts/fixtures/temple_jeffer.py \
      --entity-ids 'PLAYER,EAGLEX*,WATGEO,GOG,JEFFRAT,SOUTHBRIDGE' --clock-step 8 --seconds 120
"""
import math

from fixtures.temple_to_rope import TempleToRope


class TempleJeffer(TempleToRope):
    def steer(self, target, seconds, *, jump=False, maximum=3.8):
        """Brake toward a static or moving world XZ target using ordinary keys."""
        end = self.t + seconds
        while self.t < end:
            tx, tz = target() if callable(target) else target
            x, _, z, yaw = self.xyzh()
            p = self.frame.entities["PLAYER"][0]
            vx, vz = float(p["vx"]), float(p["vz"])
            dx = max(-maximum, min(maximum, 5.5 * (tx - x))) - vx
            dz = max(-maximum, min(maximum, 5.5 * (tz - z))) - vz
            forward = dx * math.sin(yaw) - dz * math.cos(yaw)
            right = dx * math.cos(yaw) + dz * math.sin(yaw)
            keys = []
            if abs(forward) > .23:
                keys.append("up" if forward > 0 else "down")
            if abs(right) > .23:
                keys.append("x" if right > 0 else "z")
            if jump:
                keys.append("ctrl")
            yield keys

    def model(self, which):
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "JEFFER" or not row["x"]:
                continue
            x, y, z = (float(row[k]) for k in ("x", "y", "z"))
            if which == "platter" and abs(z + 121.039) < .14 and -47.1 < y < -35.7:
                return x, y, z
            if which == "whiz" and abs(y + 41.104) < .14 and -130.15 < z < -126.70:
                return x, y, z
        return None

    def deck(self, which):
        row = self.model(which)
        if row is None:
            raise ValueError(f"missing original {which} entity trace")
        return row

    def ride_point(self, which):
        x, _, z = self.deck(which)
        if which == "whiz":
            # The centre is itself at 3.25 from the pivot. A point on the
            # deck's outward half shares that angle at radius 3.25+2.55.
            x += (x + 39.864773) * (2.55 / 3.25)
            z += (z + 126.808934) * (2.55 / 3.25)
        return x, z

    def play(self):
        yield from super().play()
        yield from self.enter_jeffer()
        yield from self.raise_south_bridge()

    def enter_jeffer(self):
        # Bypass the pillar rather than colliding with its lower side.
        yield from self.steer((-49.8, -131.05), 6.0)
        yield from self.steer((-46.45, -131.2), 1.65)
        self.checkpoint("east pillar floor bypass", ("EXIT",))
        yield from self.steer((-46.4, -133.25), 1.30)
        yield from self.steer((-39.45, -133.25), 2.45)
        self.checkpoint("entered Jeffer at floor height", ("JEFFER",))

    def raise_south_bridge(self):
        yield from self.steer((-36.2, -131.5), 1.7)
        if self.model("platter") is None:
            raise ValueError("expected Jeffer's original counterrotating platter")
        # Lead the rat around the room until the lift is near the bottom.
        # Boarding on the rising leg puts Max out of reach quickly.
        waypoints = ((-34.5, -123.6), (-33.7, -118.75), (-38.1, -118.75),
                     (-39.8, -125.0), (-36.5, -130.3), (-34.2, -125.0))
        end = self.t + 27
        index = 0
        while self.t < end and self.deck("platter")[1] > -46.87:
            x, _, z, _ = self.xyzh()
            tx, tz = waypoints[index]
            if math.hypot(tx - x, tz - z) < .8:
                index = (index + 1) % len(waypoints)
            yield from self.steer(waypoints[index], .14)
        self.checkpoint("Jeffer lift is near its lower turnaround", ("JEFFER",))
        yield from self.steer((-35.6, -122.54), 2.0)
        for _ in range(3):
            prior = self.deck("platter")[1]
            end = self.t + 23
            while self.t < end:
                _, py, _ = self.deck("platter")
                if -46.84 < py < -46.52 and py > prior + .0001:
                    break
                prior = py
                yield ()
            else:
                raise ValueError("Jeffer platter did not reach its lower pickup")
            yield from self.steer(lambda: self.ride_point("platter"), 1.05, jump=True)
            yield from self.steer(lambda: self.ride_point("platter"), .13, maximum=2.1)
            py = self.deck("platter")[1]
            self.checkpoint(f"Jeffer lift boarding, deck center y={py:.2f}")
            if abs(self.f("player_y") - py - .88) < .5:
                break
            yield from self.steer((-34.32, -122.58), 2)
        else:
            raise ValueError("could not land on the original Jeffer platter")
        end = self.t + 17
        while self.t < end:
            x, y, z, _ = self.xyzh()
            px, py, pz = self.deck("platter")
            if y > -35.35 and px > -34.85:
                break
            if y < py + .4:
                raise ValueError("fell from the Jeffer platter")
            if abs(x - px) > .28 or abs(z - pz) > .28:
                yield from self.steer(lambda: self.ride_point("platter"), .10, maximum=2.1)
            else:
                yield ()
        else:
            raise ValueError("Jeffer platter did not reach its upper dismount")
        self.checkpoint("top of the Jeffer lift")
        yield from self.steer((-31.56, -121.04), 1.12, jump=True)
        yield from self.hold(.30)
        self.checkpoint("Jeffer high catwalk")
        if self.f("player_y") < -35.2:
            raise ValueError("did not land on the high catwalk")
        yield from self.steer((-31.88, -126.85), 2.3)
        self.checkpoint("waiting for the Whiz walkway")
        yield from self.wait_for(lambda: self.deck("whiz")[2] > -127.20, 15)
        yield from self.steer(lambda: self.ride_point("whiz"), 1.08, jump=True)
        self.checkpoint("boarded the Whiz walkway")
        end = self.t + 14
        while self.t < end and self.deck("whiz")[2] > -129.98:
            if self.f("player_y") < -36.0:
                raise ValueError("fell from the Whiz walkway")
            yield from self.steer(lambda: self.ride_point("whiz"), .14, maximum=2.5)
        yield from self.steer((-43.1, -133.24), 1.32, jump=True)
        yield from self.hold(.26)
        self.checkpoint("returned to Exit on the upper east walkway", ("EXIT",))
        if self.f("player_y") < -35.5:
            raise ValueError("missed the upper east walkway")
        yield from self.steer((-47.27, -133.22), 1.72)
        yield from self.steer((-48.9, -133.22), .95, jump=True)
        self.checkpoint("SouthBridge trigger pillar", ("EXIT",))
        yield from self.wait_for(self.bridge_raised, 13)
        self.checkpoint("original SouthBridge is rising", ("EXIT",))

    def bridge_raised(self):
        return any(row["x"] and abs(float(row["x"]) + 55.56) < .3 and float(row["y"]) > -50
                   for row in self.frame.entities.get("SOUTHBRIDGE", ()))


control = TempleJeffer().control
