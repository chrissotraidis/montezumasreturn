"""Ride the moving JAMES handle through its eleven pearls and return to the main Temple."""
from fixtures.temple_entrance_treasure import EntranceTreasure
from fixtures.temple_secret_gem import SecretGem
from fixtures.temple_side_loop_n64 import TempleSideLoop


class HandleFinish(EntranceTreasure):
    cross_ac_rail = TempleSideLoop.cross_ac_rail
    cross_baffle = TempleSideLoop.cross_baffle
    ride_lift = TempleSideLoop.ride_lift

    def enter_jeffer(self):
        yield from super().enter_jeffer()
        yield from SecretGem.collect_secret_gem(self)
        yield from self.collect_side_loop()
        yield from self.steer((-22.5, -126.6), 2.5)
        yield from self.steer((-30.0, -126.6), 4)
        yield from self.steer((-36.2, -131.5), 4)
        # The rat can take the remaining health on the return passage.
        if self.room == "EXIT":
            yield from super().enter_jeffer()
        self.checkpoint("returned from the secret loop", ("JEFFER",))

    def collect_side_loop(self):
        yield from TempleSideLoop.traverse_side_loop(self)

    def descend_james(self):
        approach = self.steer((-22.5, -196.3), 2.3, jump=True)
        while self.f("player_z") < -196.74:
            try:
                keys = next(approach)
            except StopIteration as exc:
                raise ValueError("missed the JAMES takeoff") from exc
            yield keys
        before = int(self.row["treasure"])
        # The rail can leave Max facing east or west. Strafe toward increasing Z.
        toward_gap = "x" if self.f("yaw") > 0 else "z"
        for tick in range(150):
            if self.row["locomotion"] == "4":
                break
            yield (toward_gap, "ctrl") if 18 <= tick < 36 else (toward_gap,)
        else:
            raise ValueError("missed the JAMES handle")
        yield from self.wait_for(lambda: self.f("player_z") > -147.25, 16)
        if int(self.row["treasure"]) != before + 11:
            raise ValueError("missing pearls on the JAMES descent")
        self.checkpoint("rode the JAMES handle through eleven pearls", ("JAMES",))
        yield from self.hold(.15, "ctrl")
        # Settle after detaching before steering for the exit lip.
        yield from self.hold(.2)


control = HandleFinish().control
