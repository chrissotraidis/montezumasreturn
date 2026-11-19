"""Observe the portable MZRIGHT skull phases before their narrow crossings."""

class SpikesN64Maze:
    def maze_turn(self, index, target, seconds):
        if index in (0, 4):
            x = 64.002426 if index == 0 else 67.605110
            rising = index == 4
            def height():
                return next(float(e["y"]) for e in self.frame.entities.get("", ())
                            if e["home_room"] == "MZRIGHT" and e["x"] and e["y"]
                            and abs(float(e["x"]) - x) < .02)
            self.phase = "time the MZRIGHT skull from its observed bounce"
            last = height()
            deadline = self.t + 4
            while self.t < deadline:
                now = height()
                if 14.16 < now < 14.47 and (now > last if rising else now < last):
                    self.checkpoint("observed MZRIGHT skull clearance window")
                    break
                last = now
                yield ()
            else:
                raise ValueError("missing MZRIGHT bounce window")
        yield from self.steer(target, seconds)
