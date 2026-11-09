"""Continue the earned Dragonfly run through the pipe and east bouncers."""

import json

from fixtures.dragonfly_campaign_return import DragonflyCampaignReturn
from fixtures.dragonfly_gun import DragonflyGunRoute


class DragonflyCampaignEast(DragonflyGunRoute, DragonflyCampaignReturn):
    def gun_from_dive(self):
        yield from self.steer((-4.51, -15.82), 1.13)
        self.phase = "braking over the center of the original PLUNGE shaft"
        for keys in self.steer((-5.96, -19.58), 6):
            if self.room=="PLUNGE":
                break
            yield keys
        else:
            raise ValueError("did not enter the original PLUNGE shaft")
        self.checkpoint("entered PLUNGE from the earned route")
        yield from self.hold(.22)
        if self.f("player_y") > -10 and self.velocity("vy") > -7:
            self.phase = "diving into the original PLUNGE shaft"
            yield from self.swim_to(-5.94, -12.2, -19.57, 8, .48,
                                    lambda: self.f("player_y") < -11.10)
        yield from self.swim_pipe_fast()
        yield from self.surface_gun()
        yield from self.leave_gun_pool()
        yield from self.move_gun_block()
        yield from self.reach_nj()
        yield from self.rise_nj()

    def play(self):
        yield from super().play()
        yield from self.gun_from_tsquare()
        self.checkpoint("reached the east key approach with the original west key", ("NJ",))


control = DragonflyCampaignEast().control


def verify(output):
    end = json.loads((output / "report.json").read_text())
    if (end["level"] != "water" or end["room"] != "NJ" or end["campaign_index"] != "3"
            or end["campaign_enabled"] != "1" or end["level_mode"] != "0"
            or end["replay"] != "0" or float(end["player_y"]) < 25):
        raise ValueError("expected the original earned campaign on the high NJ shelf")
