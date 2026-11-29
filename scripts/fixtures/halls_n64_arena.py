"""Seat both earned cubes and enter the normal Halls final arena."""
from fixtures.halls_n64_cubes import HallsPortableCubes, ENTITY_NAMES as CUBE_NAMES
from fixtures.halls_north_return import HallsNorthReturn

NATIVE_MATRIX_ORDER = True
ENTITY_FRAMES = True
ENTITY_NAMES = (*CUBE_NAMES, "CUBE1", "CUBE2", "MBDOOR", "WSTMASK", "MBOSS")


class HallsPortableArena(HallsPortableCubes, HallsNorthReturn):
    def reverse_rings(self):
        # Let the first rotating ring clear the return walkway before approach.
        yield from self.hold(1.6)
        yield from super().reverse_rings()


control = HallsPortableArena().control
