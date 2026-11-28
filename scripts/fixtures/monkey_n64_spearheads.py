"""Collect both spearheads and return to HUB from normal Monkey Madness entry."""

from fixtures.monkey_longpoke import MonkeyLongpoke
from fixtures.monkey_n64_first_tooth import ENTITY_NAMES, MonkeyPortableFirstTooth


class MonkeyPortableSpearheads(MonkeyPortableFirstTooth, MonkeyLongpoke):
    # Jump between the Hub ledges and leave the descending lift slightly later.
    jump_hub_approach = True
    spearhead_takeoff_height = -5.45


control = MonkeyPortableSpearheads().control
