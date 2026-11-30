"""Ordinary Spikes regression after correcting punch interruption.

Observe moving hazards rather than inheriting the previous fight's timing.
The skull fight keeps distance using movement and attack buttons only.
The pad approach requires MR64_ENTITY_FRAMES=1 to observe its orientation.
"""
from fixtures.spikes_n64_complete import SpikesN64Complete


class SpikesN64CombatRecovery(SpikesN64Complete):
    first_pad_threshold = .54
    skull_approach = 1.8
    skull_retreat = 1.5
    skull_strike = 2.1

    def first_pad_normal(self):
        rows = [e for e in self.frame.entities.get('', ()) if
                e['home_room'] == 'BOOJUMP' and float(e['y']) < -3 and
                45.2 < float(e['z']) < 45.5 and 'm11' in e]
        if not rows:
            raise ValueError('BOOJUMP orientation observations require MR64_ENTITY_FRAMES=1')
        return float(rows[0]['m11'])

    def wait_first_pad(self):
        self.phase = 'observe first rotating pad opening north'
        prior, end = self.first_pad_normal(), self.t + 14
        while self.t < end:
            now = self.first_pad_normal()
            if prior < self.first_pad_threshold <= now:
                break
            prior = now
            yield ()
        else:
            raise ValueError('first rotating pad phase not observed')
        self.checkpoint('observed first pad opening north')

    def wait_for(self, predicate, seconds, *keys):
        if self.phase != "jump from the second pad to the north ledge":
            yield from super().wait_for(predicate, seconds, *keys)
            return
        start = self.t
        while not predicate() and self.t < start + 12:
            if self.f("player_y") < -7.15:
                raise ValueError("fell below second rotating pad")
            yield from self.steer((73.79, 39.27), .026,
                                  jump=(self.t-start) % .7 < .3, maximum=4.25)
        if not predicate():
            raise ValueError("second pad ordinary jump retries exhausted")

    def west_hammers(self, *, reverse):
        if reverse:
            yield from super().west_hammers(reverse=True)
            return
        yield from self.steer((75.92, 26.9), .65)
        for z, target, seconds, increasing in ((28.0081, 30.0, 1.4, True),
                                               (31.2402, 33.85, 1.65, False)):
            def x():
                return next(float(e["x"]) for e in self.frame.entities.get("", ())
                            if e["home_room"] == "MCWEST" and e["z"]
                            and abs(float(e["z"])-z) < .01)
            last, deadline = x(), self.t + 5
            while self.t < deadline:
                now = x()
                clear = now > 76.15 and now > last if increasing else now < 74.75 and now < last
                if clear:
                    break
                last = now
                yield ()
            else:
                raise ValueError("missing forward hammer clearance")
            self.checkpoint("observed forward hammer clearance")
            yield from self.steer((75.92, target), seconds)


control = SpikesN64CombatRecovery().control
