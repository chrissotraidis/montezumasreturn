"""Ride the wind shaft to the two gem stacks above the circus boss approach."""
from fixtures.aztec_live_finish import CircusLiveFinish, ENTITY_NAMES


class CircusWindTreasure(CircusLiveFinish):
    def drive(self, x, z, seconds, **options):
        if (x, z, seconds) != (-3.68, 36.42, 1.1) or self.room != "TOBOSS":
            yield from super().drive(x, z, seconds, **options)
            return
        initial = int(self.row["treasure"])
        for target_z in (41.06, 41.56, 41.56, 30.56, 30.56, 30.56):
            yield from super().drive(.22, target_z, 2.6, maximum=5.7)
            for _ in range(220):
                yield self.steering(-3.68, 36.42, maximum=4.5)
                if self.f("player_y") > 101.4 and self.player_velocity("y") > 10:
                    break
        if int(self.row["treasure"]) != initial + 6:
            raise ValueError("missed a boss approach gem")
        yield from super().drive(-9.0, 36.06, 2.55, maximum=5)


control = CircusWindTreasure().control
