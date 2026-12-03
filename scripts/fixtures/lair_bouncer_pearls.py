"""Follow the opening pearl arc and bounce through both rotating BOUNCE rings."""
from fixtures.lair_pendulum_pearls import ENTITY_FRAMES, ENTITY_NAMES, LairPendulumPearls
from fixtures.temple_n64 import N64Temple


class LairBouncerPearls(LairPendulumPearls):
    def opening_bounce(self):
        yield from self.settle(-53.8, 16.15, .9)
        yield from self.aim(.7854)
        for _ in range(350):
            if self.f("player_x") < -60.9:
                break
            yield self.steer(-65, 16.15)
        for _ in range(200):
            if self.player_velocity("y") > 8:
                break
            yield self.steer(-65, 16.15) + ["ctrl"]
        yield from self.wait_for(lambda: self.f("player_x") > -50.95, 5, "up", "x")
        if self.f("treasure") != 7:
            raise ValueError("missed a pearl on the powered opening bounce")
        yield from self.aim(1.57)

    def exact(self, x, z, seconds):
        if (x, z) == (58.55, -8.44) and self.room in ("UPPLADOT", "YYYHALLT"):
            yield from self.settle(58.55, -1.2, 1.3)
            yield from N64Temple.fight_guard(self, "GYYY", 40)
            yield from self.aim(1.57)
        yield from super().exact(x, z, seconds)

    carrot_bouncer_x = 75.3

    def pick_up_carrot(self):
        initial = self.f("score")
        yield from self.settle(66.25, -8.36, 1.2)
        yield from self.aim(1.57)
        yield from self.wait_for(lambda: self.f("player_x") > 69.6, 3, "up")
        yield from self.wait_for(lambda: self.f("player_y") > 7.2, 2.5, "up", "ctrl")
        for tick in range(260):
            if self.f("player_x") > 84.45:
                break
            yield self.steer(84.77, -8.36) if tick < 12 else ["up"]
        yield from self.settle(84.77, -8.36, 2.2)
        if self.f("score") != initial + 1100:
            raise ValueError("missed the high gem or the carrot")
        x, z = self.bouncer()
        yield from self.settle(x + 1.95, z, 4.2)
        yield from self.push_bouncer_west(71.74)

    def push_block(self, direction, stop_z):
        for _ in range(900):
            x, z = self.bouncer()
            if direction * (z - stop_z) > 0:
                break
            yield self.steer(x, z + direction * 2.5)
        else:
            raise ValueError("missed the ring with the movable bouncer")
        yield from self.hold(.65)

    def take_ring(self, direction, center_z, launch_z):
        x, z = self.bouncer()
        for _ in range(120):
            if direction * (self.f("player_z") - launch_z) > 0:
                break
            yield self.steer(x, z)
        initial = self.f("treasure")
        for tick in range(2400):
            if self.f("treasure") == initial + 8:
                break
            keys = self.steer(x, z)
            if tick < 25:
                keys.append("ctrl")
            yield keys
        else:
            raise ValueError("missed a rotating bouncer pearl")
        for _ in range(420):
            if self.f("player_y") < 12 and self.player_velocity("y") > 8:
                break
            yield self.steer(x, z)
        for _ in range(300):
            if self.f("treasure") == initial + 9:
                break
            yield self.steer(69.68, center_z)
        else:
            raise ValueError("missed the center gem above the pearl ring")
        if direction < 0:
            # Catch the rope on the way down from the north gem.
            for _ in range(310):
                if self.row["locomotion"] == "5":
                    return
                yield self.steer(67.19, -12.61)
            raise ValueError("missed the exit rope below the north ring")
        for _ in range(400):
            if self.f("player_y") < 7 and self.player_velocity("y") < 0:
                break
            yield self.steer(x, z)
        for _ in range(350):
            if self.row["locomotion"] == "1" and self.f("player_y") < 4:
                break
            yield self.steer(x, z + direction * 2.35)

    def leave_carrot_room(self):
        x, z = self.bouncer()
        yield from self.settle(x + 2.5, z - 2.2, 5)
        yield from self.settle(x, z - 2.2, 1.4)
        yield from self.push_block(1, -3.30)
        yield from self.settle(73.4, -4, 2)
        yield from self.settle(73.4, -12.4, 3.2)
        yield from self.settle(67.6, -12.25, 2.6)
        yield from self.ride_exit_rope()
        yield from self.settle(68.9, -7.25, 1.5)
        yield from self.aim(3.14159)
        yield from self.take_ring(1, -.81, -6.35)
        yield from self.aim(1.57)
        x, z = self.bouncer()
        yield from self.settle(x, z + 2.1, 1.1)
        yield from self.push_block(-1, -13.28)
        yield from self.settle(73.4, -11.75, 1.4)
        yield from self.settle(73.4, -12.4, 1)
        yield from self.settle(67.6, -12.25, 2.6)
        yield from self.ride_exit_rope()
        yield from self.settle(68.9, -9.15, 1.5)
        yield from self.aim(0)
        yield from self.take_ring(-1, -15.81, -10.25)
        yield from self.aim(0)
        yield from self.dismount_to_entrance_ledge()
        yield from self.return_through_guard_hall()


control = LairBouncerPearls().control
