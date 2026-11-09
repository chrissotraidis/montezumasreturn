"""Defeat the three Jaguars in the stock RECX diagnostic by ordinary keys."""

import csv

from fixtures.temple_boss import TempleBoss


class CatCavesBoss(TempleBoss):
    def gate(self, threshold):
        # A raised cage still has a lip in the floor. Hop over it.
        yield from self.go(247.28, threshold - 1.38, 4, .20)
        self.checkpoint("approaching raised gate")
        yield from self.aim(3.1416)
        yield from self.hold(.14, "up")
        yield from self.hold(.97, "up", "ctrl")
        self.checkpoint("crossed raised gate threshold")

    def enter_arena(self):
        yield from self.go(247.25, 337.7, 3.4, .21)
        self.checkpoint("reached first Jaguar", ("NEWJAG", "NEWJAGX"))

    def reenter(self, enemy):
        if self.room not in ("Z", "ZX"):
            return
        yield from self.enter_arena()
        if enemy != "JAG0":
            yield from self.gate(346.31)
        if enemy == "JAG2":
            yield from self.gate(352.87)

    def fight_jaguars(self):
        initial_score = self.f("score")
        for index, enemy in enumerate(("JAG0", "JAG1", "JAG2")):
            if index:
                yield from self.gate(346.31 if index == 1 else 352.87)
            self.phase = f"fighting {enemy}"
            yield from self.fight(enemy, 116, reentry=self.reenter)
            yield from self.hold(3.7)
            if self.f("score") < initial_score + 5000 * (index + 1):
                raise ValueError(f"original {enemy} defeat did not award 5,000 points")
            self.checkpoint(f"defeated {enemy}")

    def take_exit(self):
        yield from self.go(247.35, 369.17, 6.6, .21)
        self.phase = "dropping into Cat Caves exit"
        yield from self.wait_for(lambda: self.room in ("ENDIT", "ENDITX")
                                 and self.f("player_y") < -24, 12)
        self.checkpoint("dropping into original Cat Caves exit")

    def play(self):
        yield from self.hold(1)
        self.checkpoint("stock Cat Caves boss start", ("ZX",))
        yield from self.enter_arena()
        yield from self.fight_jaguars()
        yield from self.take_exit()


control = CatCavesBoss().control


def verify(output):
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "recx" and row["room"] == "ENDITX"
                   and row["campaign_enabled"] == "0" and row["replay"] == "0"
                   and row["exit_flag"] == "1" and row["state"] == "4"
                   and int(row["score"]) >= 15000 for row in csv.DictReader(file)):
            raise ValueError("the original alternate Cat Caves finish did not fire")
