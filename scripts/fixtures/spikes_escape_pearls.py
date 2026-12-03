"""Collect the BEACH deck row, ESCAPE shaft column and skull arena drops."""
from fixtures.spikes_n64_combat_recovery import SpikesN64CombatRecovery

ENTITY_FRAMES = True
ENTITY_NAMES = ("SKG_ENTER", "WATWORKS", "FOYAMASK", "WORKSMASK", "EXITUP", "EXITDOWN",
                "SKIN", "SKINKEY", "SKDEND", "BULLRING", "BULLMASK", "KEY1", "KEY2",
                "RING", "BULLDOOR", "HDBAR", "APPROACH", "WATWHEEL", "HAMSTER")


class SpikesEscapePearls(SpikesN64CombatRecovery):
    collected_column = False

    def from_beach_respawn(self):
        for x, z, seconds in ((37.55, -7.5, 2), (37.55, -12.15, 2.1),
                              (37.55, -4.05, 3.2), (38.7, -7.53, 1.7)):
            yield from self.steer((x, z), seconds)
        yield from super().from_beach_respawn()

    def wheel_attempt(self, return_seconds):
        if not self.collected_column:
            for keys in super().wheel_attempt(return_seconds):
                if self.f("player_y") > 22 and self.f("player_z") > 72:
                    break
                yield keys
            else:
                # The tread can drop Max before he reaches the column top.
                # Let the normal wheel approach retry from the lower entrance.
                return False
            before = self.f("treasure")
            yield from self.steer((88.96, 80.29), 7.2, maximum=5.4)
            if self.f("treasure") != before + 28:
                raise ValueError("missed a pearl in the ESCAPE shaft")
            for x, z, seconds in ((86.2, 80, 1.2), (86.2, 69, 4), (88.93, 69.5, 1.3)):
                yield from self.steer((x, z), seconds)
            self.collected_column = True
        return (yield from super().wheel_attempt(return_seconds))

    def arena_treasure(self):
        return [e for e in self.frame.entities.get("TREASURE", ()) if e["home_room"] == "SKBROOM"]

    def steer(self, target, seconds, **options):
        if target == (148.91, 76.55) and self.room == "SWITCHD":
            yield from super().steer((147.7, 76.55), .62)
            yield from super().steer((151.19, 76.55), 1.65, jump=True, maximum=5.1)
        if target == (157.10, 74.95) and self.room == "SKBROOM":
            end = self.t + 36
            while self.t < end:
                left = self.arena_treasure()
                if not left:
                    break
                px, _, pz, _ = self.xyzh()
                gem = min(left, key=lambda e: (float(e["x"]) - px)**2 + (float(e["z"]) - pz)**2)
                yield from super().steer((float(gem["x"]), float(gem["z"])), .25)
            if left:
                # Approach the drops beyond the exit obstacle from its west side.
                for point in ((157.5, 79.5), (157.5, 74), (162, 73.8)):
                    yield from super().steer(point, 1.8)
                for gem in left:
                    yield from super().steer((float(gem["x"]), float(gem["z"])), 1.8)
        yield from super().steer(target, seconds, **options)


control = SpikesEscapePearls().control
