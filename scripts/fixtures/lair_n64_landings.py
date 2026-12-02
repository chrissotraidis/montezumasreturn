"""Normal Lair route with the original hard-landing damage enabled."""
from fixtures.lair_n64_live import ENTITY_FRAMES, ENTITY_NAMES, LairLive
from fixtures.temple_n64 import N64Temple


class LairLandings(LairLive):
    def face_fuse_guard(self):
        yield from self.go(-43.44, 39.7, 2, .22)

    def approach_fuse_room(self):
        yield from self.wait_for(lambda: self.f("locomotion") != 6, 3.2)
        # Draw the guard back to the shaft while Max still has health.
        yield from self.face_fuse_guard()
        yield from N64Temple.fight_guard(self, "BEGIN2", 45)
        yield from self.aim(1.57)
        yield from self.exact(-43.45, 35.26, 2.5)
        yield from self.hold(.67, "x", "ctrl")
        self.checkpoint("defeated fuse guard on first visit")
        yield from super().approach_fuse_room()

    def return_to_spiral_lift(self):
        for z in (-11.76, .72):
            yield from self.exact(-6.70, z, 4.5)
        self.checkpoint("crossed both west melon pedestals", ("SPIRBRIT",))
        yield from super().return_to_spiral_lift()

    def enter_balance_gate(self):
        for keys in super().enter_balance_gate():
            if self.room == "EXBASKT":
                break
            yield keys

    def fight_guard(self, enemy, *bounds):
        if enemy in ("BEGIN2", "GBASK"):
            yield from N64Temple.fight_guard(self, enemy, 45)
        else:
            yield from super().fight_guard(enemy, *bounds)

    def vertical_approach_key(self):
        # Brake as the rope comes within reach so Max stays beside it while
        # the half-second release cooldown expires.
        gap = self.f("player_z") - 150.58
        return "down" if self.player_velocity("z") < -min(2.1, max(.22, gap * 1.8)) else "up"

    def north_transfer(self):
        return (self.f("player_y") > 39.2 and self.f("player_z") < 151.9 and
                self.player_velocity("z") < -.4 and self.player_velocity("y") > 3.4)

    def west_release(self):
        return (self.f("player_x") < -59.32 and self.f("player_y") > 27.5 and
                self.player_velocity("x") < -2.5)


control = LairLandings().control
