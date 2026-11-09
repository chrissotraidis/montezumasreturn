"""Cross the original STREAMER current by the five sinking stones.

Use the same anonymous-room and entity filters as DragonflyLifts.
"""

from fixtures.dragonfly_lifts import DragonflyLifts


class DragonflyStreamer(DragonflyLifts):
    def first_stone(self):
        yield from self.steer((-39.35, -13.79), 1.15, jump=True, maximum=4.25)
        yield from self.steer((-39.23, -14.91), .49)

    def stone_jump(self, x, z, duration):
        yield from self.steer((x, z), duration, jump=True, maximum=4.25)

    def play(self):
        yield from super().play()
        for x, z, duration in ((-17.14, 2.80, .98), (-18.77, .25, 1.15), (-19.5, -2.74, 1.11),
                             (-19.57, -5.87, 1.10), (-21.52, -6.46, .86), (-24.2, -7.22, 1.07),
                             (-27.14, -7.72, 1.10), (-31.0, -7.78, 1.42)):
            yield from self.steer((x, z), duration)
        self.checkpoint("entered STREAMER", ("STREAMER",))
        yield from self.steer((-36.0, -7.8), 1.90)
        yield from self.steer((-37.0, -10.65), 1.20)
        self.checkpoint("at the STREAMER jumping bank")
        yield from self.first_stone()
        self.checkpoint("near the north edge of the first STREAMER stone")
        for x, z, duration, minimum_height in (
            (-37.34, -17.91, 1.13, 33.85),
            (-40.20, -20.96, 1.16, 33.75), (-40.78, -24.52, 1.18, 34.28),
            (-41.36, -28.0, 1.15, 33.75), (-39.32, -31.81, 1.18, 33.75),
            (-40.0, -36.43, 1.45, 33.92),
        ):
            yield from self.stone_jump(x, z, duration)
            yield from self.steer((x, z), .21)
            self.checkpoint(f"STREAMER stepping stone near {z}")
            if self.f("player_y") < minimum_height:
                raise ValueError(f"missed stepping stone near {z}")
        yield from self.steer((-44.58, -39.64), 1.75, jump=True)
        yield from self.steer((-47.93, -40.06), 1.4, jump=True)
        self.checkpoint("left STREAMER", ("L",))


control = DragonflyStreamer().control
