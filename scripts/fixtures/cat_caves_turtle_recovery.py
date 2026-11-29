"""Take the turtle rings and recover the earned pipe checkpoint after losing a hat."""

from fixtures.cat_caves_turtle_pearls import CatCavesTurtlePearls, ENTITY_NAMES


class CatCavesTurtleRecovery(CatCavesTurtlePearls):
    pipe_aim_lead = 0


control = CatCavesTurtleRecovery().control
