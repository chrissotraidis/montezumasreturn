"""Complete Cat Caves after the downward-looking shaft entrance."""
from fixtures.cat_caves_n64_live import CatCavesLive, ENTITY_NAMES
from fixtures.cat_caves_wind_return import CatCavesWindReturn


class CatCavesShaftCamera(CatCavesLive):
    def board_south_wind(self):
        yield from CatCavesWindReturn.board_south_wind(self, dwell=.82)

    def take_exit(self):
        # Approach the exit along its centre line after the third jaguar.
        yield from self.go(247.35, 359.4, 9, .25)
        yield from self.aim(3.14)
        yield from super().take_exit()


control = CatCavesShaftCamera().control
