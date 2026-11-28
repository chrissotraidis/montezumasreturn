"""Load the Circus launcher, hit its west gong and wait for the ball to return."""

from fixtures.aztec_n64_butterfly import CircusButterfly, ENTITY_NAMES as BRIDGE_NAMES

ENTITY_NAMES = (*BRIDGE_NAMES, "TOSSBLOK", "WESTARG", "WLINK", "SHOTZONE")


class CircusWestGong(CircusButterfly):
    def entity_xyz(self, entity):
        if entity == "TOSSBLOK":
            # This movable has a null AI controller. Its event remains enabled
            # when the AI awake bit is clear, including while it rolls.
            for row in self.frame.entities.get(entity, ()):
                if row["enabled"] == "1" and row["x"]:
                    return tuple(float(row[k]) for k in ("x", "y", "z"))
        return super().entity_xyz(entity)

    def fire_west_gong(self):
        yield from self.reach_drop_hall()
        yield from self.cross_swings()
        yield from self.butterfly()
        yield from self.load_launcher()
        yield from self.fire_launcher()

    def play(self):
        yield from self.fire_west_gong()
        yield from self.wait_for(lambda: self.entity_xyz("TOSSBLOK")[2] > 126, 2)
        yield from self.wait_for(lambda: self.entity_xyz("TOSSBLOK")[2] < 110, 12)
        yield from self.hold(2.2)
        self.checkpoint("ball returned to the loading floor", ("BASHOOT2",))


control = CircusWestGong().control
