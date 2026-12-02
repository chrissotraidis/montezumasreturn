"""Complete normal Cat Caves with the playable cartridge's fixed 16 ms clock."""

from fixtures.cat_caves_n64_complete import CatCavesN64Complete


ENTITY_NAMES = ("CRUNCH", "PREVENT", "BLOWACT", "KEY0", "KEY1", "KEY2",
                "DOOR0", "DOOR1", "DOOR2", "BALLOON", "PZKEY", "KEY")


class CatCavesLive(CatCavesN64Complete):
    # Launch point for the first BALLY balloon handle (see point()).
    balloon_launch_x = 170.48

    def point(self, x, z, *args, **kwargs):
        if (x, z) == (169.81, 322.22):
            # Launch from the east edge to clear the first balloon handle.
            yield from self.air_point(self.balloon_launch_x, 322.28, duration=.68, jump_hold=0)
            return
        if (x, z) == (146.05, 305.86) and self.room == "LEDHALLZ" and self.wind_key_earned:
            yield from self.air_point(142.62, 308.75, duration=.62, jump_hold=0)
            yield from self.air_point(x, z, duration=1.43, jump_hold=.72)
            return
        if (x, z) == (60.8, 273.3) and self.room == "RPPUSHZ":
            yield from self.aim(2.558)
        yield from super().point(x, z, *args, **kwargs)
        if (x, z) == (61.78, 270.69) and self.room == "RPPUSHZ" and self.f("player_x") > 61.85:
            # Routes that pick up the key further east reach the doorway against
            # the blade edge; step back onto the opening's centre line.
            yield from super().point(61.70, 270.45, seconds=1.5)

    def bally_jump_slider(self, x, nominal_y):
        if x == 233.892:
            yield from super().bally_jump_slider(x, nominal_y)
            return
        # Once aboard, launch on contact before the previous deck moves away.
        yield from self.wait_for(lambda: abs(self.f("vy")) < .08, .7)
        yield from self.air_point(x, 316.44, duration=1.15, jump_hold=.83, heading=1.570796)
        yield from self.wait_for(lambda: abs(self.f("player_y") - nominal_y - .646) < .28
                                 and abs(self.f("vy")) < .08, .9)

    def fight(self, name, points, seconds=32, *, reentry=None):
        for keys in super().fight(name, points, seconds, reentry=reentry):
            if name == "JAG2" and self.f("player_z") < 355.4 and "down" in keys:
                keys.remove("down")
            yield keys

    def gate(self, threshold):
        yield from super().gate(threshold)
        if threshold > 352:
            yield from self.hold(.8, "up")

    def aim_rope(self, angle):
        if self.phase == "climb upper rope to the east exit":
            yield from self.hold(.36, "up")
        yield from super().aim_rope(angle)

    def hop(self, x, z, floor, label):
        if label != "stalactite 1":
            yield from super().hop(x, z, floor, label)
            return
        yield from self.air_point(92.075, 255.755, duration=1.30, jump_hold=0)
        yield from self.aim(-.081)
        yield from self.point(x, z, True, tol=.34, seconds=1.25)
        yield from self.hold(.25)
        self.checkpoint(label)
        if self.f("player_y") < floor:
            raise ValueError("missed the first stalactite")


control = CatCavesLive().control
