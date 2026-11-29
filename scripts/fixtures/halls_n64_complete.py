"""Reach the normal portable Halls exit using the two cubes and Montezuma's key."""
from fixtures.guard_fight import punch_guard
from fixtures.halls_complete import HallsComplete
from fixtures.halls_n64_arena import HallsPortableArena, ENTITY_NAMES as ARENA_NAMES

ENTITY_FRAMES = True
NATIVE_MATRIX_ORDER = True
ENTITY_NAMES = (*ARENA_NAMES, "MSLAMB", "MBKEYRING", "ENDGAME", "MBKEY")


class HallsPortableComplete(HallsPortableArena, HallsComplete):
    def head_kicks(self, seconds):
        # The portable land controller currently accepts regular melee strikes.
        yield from punch_guard(self, "MBOSS", seconds, gap=1.12, attacks=("space", "shift"))

    def finish_halls(self):
        yield from super().finish_halls()
        yield from self.wait_for(lambda: self.row["state"] == "4", 5, "up")
        self.checkpoint("completed normal Halls", ("WSTART",))


control = HallsPortableComplete().control
