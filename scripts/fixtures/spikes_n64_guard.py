"""Normal T2 guard route with portable swimming and raised-plinth pursuit."""
from fixtures.spikes_guard_key import SpikesGuardKey
from fixtures.spikes_n64_well import SpikesN64Well


class SpikesN64Guard(SpikesGuardKey, SpikesN64Well):
    wait_south_wedges = SpikesN64Well.wait_south_wedges
    def leave_lower(self):
        yield from self.steer((73.93, 30.98), 3.46)
        yield from self.steer((73.94, 30.12), .55)
        yield from self.hold(.12, "ctrl")
        yield from self.steer((73.94, 28.25), 1.09, jump=True)
        yield from self.steer((73.94, 26.63), .92)
        self.checkpoint("returned through the raised HDKEE bars", ("FUNNEL",))

    def fight_guard(self):
        jump = -4
        for keys in SpikesGuardKey.fight_guard(self):
            enemy = self.enemy("SKG_GUARD")
            if enemy:
                dx = float(enemy["x"]) - self.f("player_x")
                dz = float(enemy["z"]) - self.f("player_z")
                # Recoil can push the portable sphere onto the key plinth.
                # Follow with the ordinary jump action rather than waiting
                # against its step below the guard's feet.
                if (float(enemy["y"]) - self.f("player_y") > .6
                        and dx * dx + dz * dz < 4.4 and self.t > jump + 1.0):
                    jump = self.t
                    keys = [*keys, "ctrl"]
            yield keys


control = SpikesN64Guard().control
