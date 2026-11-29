"""Collect all eight BLOWHALZ treasures from the moving wind platforms."""

from fixtures.cat_caves_cart_pearls import CatCavesCartPearls, ENTITY_NAMES


class CatCavesWindPearls(CatCavesCartPearls):
    def enter_pipe_hatch(self):
        # Brake over the center of the hatch as Max falls past its treasure.
        deadline = self.t + 6
        while self.f("player_y") > 20:
            if self.t >= deadline:
                raise ValueError("missed the open CPPUSHZ hatch")
            yield next(self.air_point(55.37, 348.18, duration=.03, jump_hold=0))

    def climb_wind_platforms(self):
        last_jump = -100
        previous_x = None
        deadline = self.t + 48
        while self.t < deadline:
            x, z = self.wind_platform(36.349)
            pearl = next((row for row in self.frame.entities.get("TREASURE", ())
                          if row["home_room"] == "BLOWHALZ" and int(row["object"]) == 17), None)
            if (pearl is None and previous_x is not None and x > previous_x
                    and 116.33 < x < 116.40 and abs(self.f("vy")) < .05):
                break
            target_x, target_z = x - 1.55, z + .12
            if pearl is not None and abs(float(pearl["x"]) - x) < 3.25:
                target_x = max(x - 2.2, float(pearl["x"]))
                target_z = float(pearl["z"])
                if self.t - last_jump > 1:
                    last_jump = self.t
            if self.f("player_y") < 36.8:
                raise ValueError("fell from the lower wind platform")
            previous_x = x
            yield next(self.air_point(target_x, target_z, duration=.03, jump_hold=self.t - last_jump < .4))
        else:
            raise ValueError("missed the low wind gem or return transfer")
        yield from super().climb_wind_platforms()

    def leave_west_wind_platform(self):
        last_jump = -100
        deadline = self.t + 110
        while self.t < deadline:
            pearls = [row for row in self.frame.entities.get("TREASURE", ())
                      if row["home_room"] == "BLOWHALZ" and int(row["object"]) in range(18, 25)]
            if not pearls:
                break
            if self.f("player_y") < 40.75:
                raise ValueError("fell from the upper wind platform")
            deck_x, deck_z = self.wind_platform(40.208)
            target = min(pearls, key=lambda row: abs(float(row["x"]) - deck_x))
            x, z = float(target["x"]), float(target["z"])
            if abs(deck_x - x) < 2:
                if self.t - last_jump > 1.1:
                    last_jump = self.t
            else:
                x, z = deck_x, deck_z
            yield next(self.air_point(x, z, duration=.03, jump_hold=self.t - last_jump < .4))
        else:
            raise ValueError("upper wind pearls remain")

        # Stay over the returning deck until Max can jump to the west exit.
        deadline = self.t + 22
        while self.t < deadline:
            if self.f("player_y") < 40.4:
                raise ValueError("missed the deck after the final pearl")
            if self.f("player_x") < 112.6 and abs(self.f("vy")) < .08:
                break
            x, z = self.wind_platform(40.208)
            yield next(self.air_point(x, z, duration=.03, jump_hold=0))
        else:
            raise ValueError("west wind platform did not reach the exit")
        yield from super().leave_west_wind_platform()


control = CatCavesWindPearls().control
