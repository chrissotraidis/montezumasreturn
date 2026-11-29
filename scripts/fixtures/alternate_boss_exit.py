"""Drive directly selected retail boss layouts from their authored entrances to results."""
from fixtures.cat_caves import CatCaves
from fixtures.cat_caves_boss import CatCavesBoss
from fixtures.halls_boss_exit import HallsBossExit
from fixtures.halls_boss_fight import HallsAlternateFight
from fixtures.halls_complete import HallsComplete
from fixtures.halls_n64_complete import HallsPortableComplete
from fixtures.halls_north_return import HallsNorthReturn
from fixtures.lair_boss import LairBoss
from fixtures.lair_n64_complete import LairPortable
from fixtures.monkey_boss import MonkeyBoss
from fixtures.monkey_n64_arrow import MonkeyPortableGuards
from fixtures.rat_boss import RatBoss
from fixtures.rat_n64_complete import RatPortable
from fixtures.temple_boss import TempleBoss


class CatAlternate(CatCavesBoss):
    enemy = CatCaves.enemy

    def fight_limits(self, name):
        return 1.8, 1.45, 2.1

    def fight(self, name, seconds, *, reentry=None):
        yield from CatCaves.fight(self, name, self.f("score") + 5000, seconds)


class LairAlternate(LairBoss):
    fight_hot = LairPortable.fight_hot


class MonkeyAlternate(MonkeyBoss):
    enemy = CatCaves.enemy
    fight_limits = MonkeyPortableGuards.fight_limits

    def play(self):
        yield from self.wait_for(lambda: self.room == "TAYCRIBX", 10)
        yield from self.drive((-69.4, 5.02), 2.1)
        yield from CatCaves.fight(self, "TAYLOR", 5000, 125)
        yield from self.drive((-79.95, 5.1), 4.2)
        yield from self.drive((-83.85, 5.1), 2.4, jump=True)


class RatAlternate(RatBoss):
    enemy = CatCaves.enemy
    fight_limits = RatPortable.fight_limits

    def play(self):
        yield from self.point(140.1, 13.1, 1.3)
        yield from self.point(142.1, 4.22, 2.7)
        yield from CatCaves.fight(self, "BOSSRAT", 5000, 80)
        yield from self.exit_arena("RATENDX")


class HallsAlternate(HallsAlternateFight):
    head_kicks = HallsPortableComplete.head_kicks
    visible_arena_objects = HallsComplete.visible_arena_objects
    object_enabled = HallsNorthReturn.object_enabled

    def play(self):
        yield from self.hold(.85)
        yield from self.approach()
        yield from HallsComplete.take_montezuma_key(self)
        yield from HallsBossExit.return_boss_key(self)
        yield from HallsBossExit.finish_halls(self)


ENTITY_NAMES = ("HATCH", "LAVABALLPARENT", "HOT", "MBKEY", "ENDGAME", "MBKEYRING")
ROUTES = {
    "t1x": (TempleBoss, "SEEYAX", 6000),
    "recx": (CatAlternate, "ENDITX", 15000),
    "unx": (LairAlternate, "UNDONEX", 5000),
    "platterx": (MonkeyAlternate, "GONERX", 6000),
    "christx": (RatAlternate, "RATENDX", 5000),
    "woodx": (HallsAlternate, "WSTARTX", 11000),
}
route = None


def control(frame):
    global route
    row = frame.campaign
    if not row:
        return ()
    controller, exit_room, score = ROUTES[row["level"]]
    if row["state"] == "4":
        if row["room"] != exit_room or int(row["score"]) != score or int(row["lives"]) <= 0:
            raise ValueError("unexpected alternate exit room, score or hats")
        return None
    if route is None:
        route = controller()
    # Some original controllers release their keys during the final fall.
    return route.control(frame) or ()
