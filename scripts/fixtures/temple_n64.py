"""The Temple route for the N64 port: the native temple_complete fixture,
with waits where the original's timing relied on object phases.

The N64 engine runs a room's object clocks only while the room is seen (as
the original does), so after small timing differences a platform can be at
another point of its cycle when Max arrives. Each wait below holds the
route until the platform reaches the phase the native run met it in
(measured in build/n64/ref/vis-tc). Drive it with n64/tools/sim_feedback.py.
"""
import math
from fixtures.cat_caves_turtle import CatCavesTurtle

from fixtures.temple_boss import TempleBoss
from fixtures.temple_complete import CompleteTemple, verify  # noqa: F401

# FALL's bouncing skulls (x, z of their origins).
SKULL_NEAR = (-51.256, -6.825)
SKULL_MIDDLE = (-48.158, -13.701)


class N64Temple(CompleteTemple):
    def seq(self, *steps):
        if len(steps) == 8 and steps[0] == (.97, "up") and self.phase == "both entrance buttons":
            # Centre the approach: the original aim tolerance can leave Max
            # on the left edge of the eye gate after small math differences.
            yield from self.nudge(-17.55, 103.35, seconds=1.5)
            # The falling panel moves continuously after both buttons. Keep
            # taking fresh jumps until its actual phase permits passage.
            end, jump_at = self.t + 18, self.t
            while self.room != "FLEX":
                if self.t > end:
                    raise ValueError("could not pass the moving eye gate")
                if self.t >= jump_at + .6:
                    jump_at = self.t
                yield ("up", "ctrl") if self.t < jump_at + .4 else ("up",)
            return
        if self.room == "FLEX" and any("shift" in s for s in steps) and self.f("score") == self.flex_entry_score:
            # The native run defeats EAGLEX2 before EAGLEX1. Aim at that
            # bird and wait for a clear strike, using controller inputs.
            end, release, next_attack = self.t + 25, 0, 0
            while self.t < end:
                target = self.frame.entities["EAGLEX2"][0]
                if float(target["health"]) <= 0:
                    break
                x, y, z, h = self.xyzh()
                dx, dz = float(target["x"]) - x, float(target["z"]) - z
                angle = math.remainder(math.atan2(dx, -dz) - h, math.tau)
                other = self.frame.entities["EAGLEX1"][0]
                ox, oz = float(other["x"]) - x, float(other["z"]) - z
                oa = math.remainder(math.atan2(ox, -oz) - h, math.tau)
                clear = math.hypot(ox, oz) > 2.1 or abs(oa) > 1.2
                keys = []
                if abs(angle) > .12:
                    keys.append("right" if angle > 0 else "left")
                if abs(angle) < .3 and math.hypot(dx, dz) < 1.8 and clear and self.t >= next_attack:
                    release, next_attack = self.t + .09, self.t + .4
                if self.t < release:
                    keys.append("shift")
                yield keys
            else:
                raise ValueError("could not defeat EAGLEX2 first")
            yield from self.aim(-1.57)
        yield from super().seq(*steps)

    def fight(self,enemy,seconds=38):
        if enemy!="WATGEO":
            yield from super().fight(enemy,seconds)
            return
        yield from self.fight_guard(enemy, seconds)

    def fight_guard(self, enemy, seconds, straight=False):
        end=self.t+seconds;release=next_attack=0;saw=False
        while self.t<end:
            rows=self.frame.entities.get(enemy,[])
            if not rows:
                if saw:return
                yield ();continue
            target=rows[0];saw|=target["active"]=="1"
            if float(target.get("health") or 0)<=0:
                yield from self.hold(1);return
            x,_,z,yaw=self.xyzh();dx,dz=float(target["x"])-x,float(target["z"])-z
            distance=math.hypot(dx,dz);angle=math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
            keys=[]
            if abs(angle)>.12:keys.append("right" if angle>0 else "left")
            if abs(angle)<.5:
                if distance>1.65:keys.append("up")
                elif distance<1.4:keys.append("down")
            # The existing strike box reaches beyond this guard's authored
            # 1.12-unit defense radius. Avoid standing inside it during recovery.
            if abs(angle)<.3 and distance<1.9 and self.t>=next_attack:
                release,next_attack=self.t+.105,self.t+.38
                # Turn input sampled with the press makes a turning strike.
                if straight:keys=[k for k in keys if k not in ("left","right")]
            if self.t<release:keys.append("shift")
            yield keys
        raise ValueError(f"{enemy} standoff fight timed out")

    def steer_water(self, *args, **kwargs):
        if self.phase == "jump toward the far edge of the first drum":
            # Match the pearl phase at the native takeoff. The preceding
            # platform waits change arrival time; pickup centres bob too.
            end, prior = self.t + 7, None
            while True:
                pearl = next((r for r in self.frame.entities.get("", ())
                              if r.get("home_room") == "DRUM"
                              and abs(float(r["x"]) + 93.8854) < .01
                              and abs(float(r["z"]) + 116.9306) < .01), None)
                if pearl is None:
                    raise ValueError("expected DRUM's first bobbing pearl")
                y = float(pearl["y"])
                if prior is not None and y < prior and abs(y + 37.8511) < .008:
                    break
                if self.t > end:
                    raise ValueError("DRUM pearl phase timed out")
                prior = y
                yield ()
            self.checkpoint("matched native pearl phase at first drum takeoff")
        yield from super().steer_water(*args, **kwargs)
        if len(args)>=2 and args[1]<-146 and self.room=="EXIT":
            yield from self.wait_for(lambda:self.room=="TOJAG",1.5,"up")

    def nudge(self, tx, tz, seconds=2.5, tol=.07):
        """Creep onto (tx, tz) with key taps (go overshoots at tight tolerances)."""
        end, tick = self.t + seconds, 0
        while self.t < end:
            x, _, z, h = self.xyzh()
            dx, dz = tx - x, tz - z
            if math.hypot(dx, dz) < tol:
                break
            f = dx * math.sin(h) - dz * math.cos(h)
            r = dx * math.cos(h) + dz * math.sin(h)
            keys = []
            if tick % 3 == 0:
                if abs(f) > tol * .5:
                    keys.append("up" if f > 0 else "down")
                if abs(r) > tol * .5:
                    keys.append("x" if r > 0 else "z")
            tick += 1
            yield keys
        yield from self.hold(.25)

    def skull_y(self, where):
        x, z = where
        for row in self.frame.entities.get("", ()):
            if row.get("home_room") == "FALL" and abs(float(row["x"]) - x) < .3 \
                    and abs(float(row["z"]) - z) < .3:
                return float(row["y"])
        raise ValueError("expected FALL's bouncing skull")

    def wait_skull(self, where, level, rising, seconds=4):
        """Hold until the skull passes level going up (rising) or down."""
        self.phase = f"waiting for the FALL skull at {where} to pass {level}"
        end = self.t + seconds
        prior = self.skull_y(where)
        while True:
            y = self.skull_y(where)
            if (y > prior if rising else y < prior) and abs(y - level) < .12:
                return
            if self.t > end:
                raise ValueError(self.phase + ": timed out")
            prior = y
            yield ()

    def lower_cavern(self):
        # The native route's timed walks and jumps, each started at the skull
        # phase the native run started it at, from where the native run stood.
        # A miss drops Max back to the cavern floor, so try again from the start.
        self.checkpoint("reached lower cavern")
        for attempt in range(6):
            if (yield from self.cavern_attempt()):
                break
            self.checkpoint(f"missed the FALL skull (attempt {attempt + 1}), back to the start")
        else:
            raise ValueError("could not ride FALL's skull up")
        self.checkpoint("far end of the cavern ramp")
        yield from self.aim(-1.36)
        yield from self.seq((.12, "up"), (.67, "ctrl", "up"), (.55, "up"), (.25,))
        yield from self.aim(0.03)
        yield from self.go(-55.4, -32.7, 5.2, .35)
        self.checkpoint("entered Waterway", ("WATERWAY",))

    def cavern_attempt(self):
        on_floor = lambda: self.f("player_y") < -51.0
        yield from self.aim(self.heading_to(-58.35, -6.75))
        yield from self.go(-58.35, -6.75, 6, .28)
        yield from self.nudge(-58.48, -6.64)
        yield from self.aim(1.57)
        yield from self.wait_skull(SKULL_NEAR, -49.04, True)
        yield from self.seq((.51, "up"), (.98, "ctrl", "up"), (.20,))
        self.checkpoint("FALL first gap")
        if on_floor():
            return False
        yield from self.nudge(-52.51, -6.69)
        yield from self.aim(1.04)
        yield from self.wait_skull(SKULL_NEAR, -49.97, False)
        yield from self.seq((.20, "up"), (.72, "ctrl", "up"), (.18,))
        self.checkpoint("FALL second jump")
        if on_floor():
            return False
        yield from self.nudge(-48.87, -10.31)
        yield from self.aim(.53)
        yield from self.wait_skull(SKULL_MIDDLE, -47.2, False)
        yield from CatCavesTurtle.air_point(self, *SKULL_MIDDLE, duration=1.11, jump_hold=0)
        self.checkpoint("second gap in lower cavern")
        if not (yield from self.ride_middle_skull()):
            return False
        yield from self.seq((.12, "up"), (.58, "ctrl", "up"), (.18,))
        yield from self.aim(-.42)
        yield from self.go(-50.92, -19.67, 2.4, .35)
        return self.f("player_y") > -47.0

    def ride_middle_skull(self):
        # Track the skull's centre while it rises, then leave near the peak.
        end = self.t + 3
        while self.f("player_y") <= -46.75:
            if self.t > end or self.f("player_y") < -51.0:
                return False
            yield from CatCavesTurtle.air_point(self, *SKULL_MIDDLE, duration=.025, jump_hold=0)
        # Native jumps for the ramp as Max lands back on the skull's top.
        yield from self.aim(-.08)
        end = self.t + 2
        while not (abs(self.vy()) < .3 and self.f("player_y") > -47.1):
            if self.t > end or self.f("player_y") < -51.0:
                return False
            yield ()
        return True

    def vy(self):
        return float(self.frame.entities["PLAYER"][0]["vy"])

    def heading_to(self, tx, tz):
        x, _, z, _ = self.xyzh()
        return math.atan2(tx - x, z - tz)

    def float_z(self, low, high):
        """z of the Waterway float whose origin moves between low and high."""
        for row in self.frame.entities.get("", ()):
            if row.get("home_room") == "WATERWAY" and abs(float(row["x"]) + 55.573) < .1 \
                    and low - .05 <= float(row["z"]) <= high + .05:
                return float(row["z"])
        raise ValueError("expected a Waterway float")

    def wait_float(self, low, high, level, rising, seconds=8):
        self.phase = f"waiting for the Waterway float to pass z {level}"
        end, prior = self.t + seconds, self.float_z(low, high)
        while True:
            z = self.float_z(low, high)
            if (z > prior if rising else z < prior) and abs(z - level) < .06:
                return
            if self.t > end:
                raise ValueError(self.phase + ": timed out")
            prior = z
            yield ()

    def ride_floats(self):
        # Native boards the first float as it moves south past z -50.08 and
        # leaves it as the second turns at its north end (z -56.35).
        # Centre Max on the narrow plank before boarding the first float.
        yield from CatCavesTurtle.air_point(self, -55.62, -42.5, duration=1.35, jump_hold=.65)
        self.phase = "Waterway plank"
        yield from CatCavesTurtle.air_point(self, -55.60, -47.16, duration=1.45, jump_hold=0)
        self.checkpoint("reached Waterway plank")
        yield from self.wait_float(-50.3, -48.8, -50.08, True)
        self.phase = "first moving float"
        yield from self.steer_water(-55.54, -49.46, .96, True)
        yield from self.steer_water(-55.54, -49.46, .25)
        self.checkpoint("first moving float")
        yield from self.wait_float(-56.4, -52.8, -56.32, True)
        yield from self.hold(.21, "up")
        self.checkpoint("second float takeoff")
        yield from self.steer_water(-55.55, -54.08, 1.03, True)
        yield from self.steer_water(-55.55, -54.08, .25)
        self.checkpoint("second float landing")

    def hammer_x(self):
        for row in self.frame.entities.get("", ()):
            if row.get("home_room") == "BRIDGE" and abs(float(row["z"]) + 108.659) < .05:
                return float(row["x"])
        raise ValueError("expected BRIDGE's swinging hammer")

    def cross_high_bridge(self):
        # Native jumps from z -105.4 as the hammer swings past x -55.71 going -x.
        self.checkpoint("reached central bridge", ("BRIDGE",))
        yield from self.steer_water(-55.79, -83.6, .95)
        yield from self.climb_high_bridge()
        self.phase = "waiting for the hammer"
        end, prior = self.t + 5, self.hammer_x()
        while True:
            x = self.hammer_x()
            if x < prior and abs(x + 55.71) < .03:
                break
            if self.t > end:
                raise ValueError("hammer did not swing")
            prior = x
            yield ()
        yield from self.steer_water(-55.77, -112.15, 2.2, True)
        self.checkpoint("entered Exit rope room", ("EXIT",))

    def climb_high_bridge(self):
        yield from self.go(-55.78, -104.6, 8, .3)
        yield from self.nudge(-55.75, -105.0)
        self.checkpoint("on the high bridge")

    def finish_temple(self):
        # As the native fixture, but leave Gog's arena from where the native
        # run stood after the fight (z -160.9): straight west from the
        # button's z the wall button blocks the way.
        # Reproduce the reference's boss-fight hat loss, preserving Gog's
        # damage through the data-driven regeneration point.
        lives = int(self.row["lives"])
        if lives == 3:
            hp = float(self.frame.entities["GOG"][0]["health"])
            for keys in TempleBoss.fight(self, "GOG", 126):
                # A natural death can precede the planned damage threshold.
                # Keep the last pre-death sample and inspect the first respawn
                # row before the fight generator resumes attacking.
                if int(self.row["lives"]) < lives:
                    break
                hp = float(self.frame.entities["GOG"][0]["health"])
                if hp <= 5:
                    break
                yield keys
            self.phase = "waiting for Gog to take the reference hat"
            yield from self.wait_for(lambda: int(self.row["lives"]) == lives - 1, 24)
            after = float(self.frame.entities["GOG"][0]["health"])
            if abs(hp - after) > .01 or self.f("health") != 1:
                raise ValueError("boss regeneration did not preserve Gog's health and refill Max")
            self.checkpoint("lost one hat and regenerated with Gog's damage preserved", ("PLACE",))
        score = self.f("score")
        yield from TempleBoss.fight(self, "GOG", 126)
        self.phase = "waiting for Gog's original death action"
        yield from self.wait_for(lambda: self.f("score") >= score + 5000, 8)
        self.checkpoint("Gog defeat awarded 5,000 points")
        yield from self.aim(self.heading_to(-79.85, -160.9))
        yield from self.go(-79.85, -160.9, 4, .4)
        yield from self.aim(-1.57)
        yield from self.go(-92.6, -165.35, 4, .31)
        yield from self.go(-105, -165.25, 4.5, .32)
        yield from self.go(-121.60, -165.25, 6, .25)
        self.phase = "dropping into the Temple finish zone"
        yield from self.wait_for(lambda: self.room == "SEEYA" and self.f("player_y") < -54, 9)
        self.checkpoint("falling toward original normal Temple finish trigger")
        yield from self.wait_for(lambda: self.row["state"] == "4", 3)
        if self.f("score") != 12700:
            raise ValueError(f"Temple finish score {self.f('score')} differs from native 12700")
        self.checkpoint("Temple level-complete event with native score")


control = N64Temple().control
