"""Collect all sixty treasures with hard landings enabled."""
import os

from fixtures.dragonfly_perfect import DragonflyPerfect, ENTITY_NAMES
from fixtures.dragonfly_live_finish import DragonflySafeLandings


class DragonflyPerfectLandings(DragonflySafeLandings, DragonflyPerfect):
    # With Max's playable body (MR64_PLAYER_OPENING=1, the release campaign) the
    # cartridge samples turn input when a strike starts, as the retail game
    # does; keep the guard fights' strikes straight there.
    straight_strikes = os.environ.get("MR64_PLAYER_OPENING") == "1"


control = DragonflyPerfectLandings().control
