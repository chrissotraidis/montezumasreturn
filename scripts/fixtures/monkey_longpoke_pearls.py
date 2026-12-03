"""Collect the six rotating pearl rings from the three LONGPOKE floaters."""
from fixtures.monkey_fire_ring import MonkeyFireRing, ENTITY_NAMES


class MonkeyLongpokePearls(MonkeyFireRing):
    def land_on_return_beam(self, beam):
        yield from super().land_on_return_beam(beam)
        # Walk across each beam while the float is away, then jump for the
        # high middle pearl before returning to meet the westbound float.
        for z, seconds, jump in ((23.90, 1.45, False), (25.55, .85, False),
                                 (25.55, 1.1, True), (26.25, .71, False)):
            yield from self.drive((beam, z), seconds, jump=jump)

    def platform_positions(self):
        decks = [(float(e["x"]), float(e["z"])) for e in self.frame.entities.get("", ())
                 if e["home_room"] == "LONGPOKE" and e["y"] and abs(float(e["y"]) + 8.2993) < .01]
        return (max(z for x, z in decks if x < 22), next(z for x, z in decks if x > 22),
                min(z for x, z in decks if x < 22))

    def ride_and_transfer(self, current, following):
        start = self.t
        while self.t < start + 80:
            if self.f("player_y") < -8.4:
                raise ValueError("fell off the LONGPOKE floater")
            positions = self.platform_positions()
            elapsed = self.t - start
            x = 23.55 if current == 1 else 21.8
            if current == 0 and elapsed < 1.8:
                x = 21.0
            ready = elapsed > 35 and abs(positions[current] - positions[following]) < .55
            velocity = float(self.frame.entities["PLAYER"][0]["vy"])
            if ready and abs(velocity) < .2 and -7.5 < self.f("player_y") < -7:
                break
            keys = list(next(self.drive((x, positions[current]), .008, maximum=5.2)))
            if not ready and (current != 0 or elapsed > 2.3) and int(self.row["tick"]) % 60 < 28:
                keys.append("ctrl")
            yield keys
        else:
            raise ValueError("missed the floater transfer window")
        for tick in range(70):
            target = (23.55 if following == 1 else 21.65, self.platform_positions()[following])
            keys = list(next(self.drive(target, .008, maximum=5.3)))
            if tick < 35:
                keys.append("ctrl")
            yield keys
        if self.f("player_y") < -8:
            raise ValueError("missed the next LONGPOKE floater")

    def collect_spearhead(self):
        treasure = int(self.row["treasure"])
        for current, following in ((0, 1), (1, 2), (2, 1), (1, 0)):
            yield from self.ride_and_transfer(current, following)
        if int(self.row["treasure"]) != treasure + 48:
            raise ValueError("missed a LONGPOKE ring pearl")
        score = self.f("score")
        start = self.t
        while self.t < start + 60:
            z = self.platform_positions()[0]
            if self.t - start > 1 and z > 18.65 and self.poke_lift() < -4.4:
                break
            keys = list(next(self.drive((21.8, z), .008, maximum=5.2)))
            if int(self.row["tick"]) % 60 < 28:
                keys.append("ctrl")
            yield keys
        for tick in range(240):
            target = (21.02, 19.14) if tick < 55 else (24.15, 19.41)
            for keys in self.drive(target, .008, maximum=5.3):
                if 15 < tick < 43 or 55 < tick < 111:
                    keys = [*keys, "ctrl"]
                yield keys
            if self.f("score") > score and self.f("player_x") > 23.5 and self.f("player_y") > -7.15:
                return
        raise ValueError("missed the return lift after the spearhead")


control = MonkeyLongpokePearls().control
