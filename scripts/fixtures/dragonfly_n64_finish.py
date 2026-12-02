"""Complete WATER from the normal spawn, through the key routes and swarm."""
from fixtures.dragonfly_boss import FIGHT_ORDER
from fixtures.dragonfly_n64_boss_entry import DragonflyN64BossEntry, ENTITY_NAMES as ENTRY_ENTITIES
from fixtures.dragonfly_n64_swarm import SwarmEvidence
from fixtures.guard_fight import punch_guard


class DragonflyN64Finish(SwarmEvidence, DragonflyN64BossEntry):
    swarm_gap = 1.05

    def cross_guard_hall(self):
        yield from punch_guard(self, "LNICK", 35, gap=1.13)
        yield from super().cross_guard_hall()

    def leave_guard_hall(self):
        yield from self.hold(.85)
        yield from super().leave_guard_hall()

    def cross_west_key_corridor(self):
        # Leave the bananas on the ground until the return from NICKPIT.
        for x, z, seconds in ((-50.7, -80.94, 1.4), (-48.6, -82, 1.48),
                              (-45.9, -85.05, 1.65), (-45.25, -87.82, 2.2),
                              (-44.65, -89.8, 1.05), (-44.65, -92.5, 1),
                              (-45.25, -94.71, 2.4)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("entered the original pit", ("NICKPIT",))

    def return_west_key_corridor(self):
        for x, z, seconds in ((-45.65, -91.37, 1.4), (-45.23, -87.79, 2.15),
                              (-46.89, -85.74, 1.12), (-48.62, -82, 2.18),
                              (-51.75, -82.01, 1.36), (-52.57, -81.72, 1.53)):
            yield from self.steer((x, z), seconds)
        self.checkpoint("recovered health for the pipe swim", ("TOKEY2",))

    def move_gun_block(self):
        yield from punch_guard(self, "GNICK", 40, gap=1, attacks=("space", "shift"))
        yield from super().move_gun_block()

    def land_nj_shelf(self):
        yield from self.hold(5, "up")
        yield from self.steer((57.94, -72.55), 4.75, maximum=5.9)

    def reach_statues(self):
        yield from self.steer((58.29, -74.2), .95, jump=True, maximum=5)
        self.checkpoint("cleared the high NJ guard", ("TOKEY1",))
        yield from self.follow_statues_corridor()

    def defeat_vent_guard(self):
        yield from punch_guard(self, "NICKEL", 25, gap=1.13, attacks=("shift", "space"))

    def return_from_upper_vent(self):
        yield from self.defeat_vent_guard()
        yield from super().return_from_upper_vent()

    def finish_dragonfly(self):
        yield from self.use_octopus_sockets()
        yield from self.take_updraft()
        yield from self.clear_arena()

    def clear_arena(self):
        straight = getattr(self, "straight_strikes", False)
        # With straight strikes a wider gap keeps Max out of the swarm's reach.
        gap = .9 if straight else self.swarm_gap
        yield from self.go(-21, -47.8, 4, .25)
        for name in FIGHT_ORDER:
            if name == "MMIKE1":
                # Pull the remaining medium guard away from the door jamb.
                yield from self.steer((-20.6, -52.8), 5.5)
            yield from punch_guard(self, name, 90, gap=gap, attacks=("shift", "space"), straight=straight)
        self.verify_swarm()
        yield from self.wait_for(lambda: float(self.frame.entities["WEXIT"][0]["y"]) > 11.8, 12)
        yield from self.aim(0)
        yield from self.approach_boss_door()
        yield from self.hold(.16)
        yield from self.hold(1.12, "up", "ctrl")
        yield from self.wait_for(lambda: self.row["state"] == "4", 6)
        self.checkpoint("completed normal WATER", ("WATEND",))


ENTITY_NAMES = (*ENTRY_ENTITIES, "LNICK", "GNICK", "NICKEL")
control = DragonflyN64Finish().control
