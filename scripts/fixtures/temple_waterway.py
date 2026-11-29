"""Original Temple inputs through the first Waterway treasure pickup.

Run with verify_native_feedback.py and --clock-step 8 for the captured
frame cadence. This route starts from the normal campaign menus and
uses only keys; it does not complete Temple.
"""
import math
from verify_native_feedback import OpeningLedge


class Temple:
    def __init__(self):
        self.frame = None
        self.opening = OpeningLedge()
        self.plan = self.play()
        self.phase = ""

    @property
    def row(self):
        return self.frame.campaign

    def f(self, key):
        return float(self.row[key])

    @property
    def t(self):
        return self.f("stage_seconds")

    @property
    def room(self):
        return self.row["room"]

    def xyzh(self):
        return tuple(self.f(k) for k in ("player_x", "player_y", "player_z", "yaw"))

    def checkpoint(self, phase, expected=None):
        self.phase = phase
        print(f"{self.t:6.2f}s {self.room:8} {tuple(round(v, 3) for v in self.xyzh())} "
              f"health={self.f('health'):.2f} score={self.row['score']} {phase}", flush=True)
        if expected and self.room not in expected:
            raise ValueError(f"{phase}: expected {expected}, got {self.room}")

    def hold(self, secs, *keys):
        end = self.t + secs
        while self.t < end:
            yield keys

    def seq(self, *steps):
        for secs, *keys in steps:
            yield from self.hold(secs, *keys)

    def wait_for(self, predicate, seconds, *keys):
        end = self.t + seconds
        while not predicate():
            if self.t >= end:
                self.checkpoint("timed out: " + self.phase)
                raise ValueError("route timeout")
            yield keys

    def aim(self, target):
        for _ in range(15):
            error = math.remainder(target - self.f("yaw"), math.tau)
            if abs(error) < 0.035:
                break
            yield from self.seq(
                (min(0.32, max(0.036, (abs(error) - 0.07) / 2.9)),
                 "right" if error > 0 else "left"),
                (0.17,),
            )
        yield from self.hold(0.11)

    def go(self, tx, tz, seconds, tol=.26, jump=False, settle=.29):
        end = self.t + seconds
        while self.t < end:
            x, _, z, h = self.xyzh()
            dx, dz = tx-x, tz-z
            if math.hypot(dx, dz) < tol:
                break
            f = dx * math.sin(h) - dz * math.cos(h)
            r = dx * math.cos(h) + dz * math.sin(h)
            keys = []
            if abs(f) > tol * .65:
                keys.append("up" if f > 0 else "down")
            if abs(r) > tol * .65:
                keys.append("x" if r > 0 else "z")
            if jump:
                keys.append("ctrl")
            yield keys
        yield from self.hold(settle)

    def press_entrance_buttons(self):
        yield from self.go(-19.78,102.82,2.1,.28)
        yield from self.go(-15.75,102.82,2.2,.28)

    def flex_cross(self):
        yield from self.aim(-1.57)
        end = self.t + 11
        while self.t < end:
            x, y, z, _ = self.xyzh()
            if x < -46.3 or (x < -21 and y < -3.8):
                break
            target_z = 65.3 if x > -35 else max(64.65, 65.3+(x+35)*.085)
            keys = ["up"]
            if -21.6 < x < -19.85 or -37 < x < -35.25 or -45 < x < -43.65:
                keys.append("ctrl")
            if z-target_z > .24:
                keys.append("x")
            if z-target_z < -.24:
                keys.append("z")
            yield keys
        yield from self.hold(.3)
        self.checkpoint("Flex bridge attempt")
        return self.room == "CURVE"

    def lower_cavern(self):
        """FALL: the two gaps, the bouncing skull and the ramp to Waterway."""
        self.checkpoint("reached lower cavern")
        yield from self.go(-58.35,-6.75,2.7,.28)
        yield from self.aim(1.57)
        yield from self.seq((.51,"up"),(.98,"ctrl","up"),(.20,))
        yield from self.aim(1.04)
        yield from self.seq((.20,"up"),(.72,"ctrl","up"),(.18,))
        yield from self.aim(.53)
        yield from self.seq((.89,"up"),(.22,))
        self.checkpoint("second gap in lower cavern")
        yield from self.aim(-.08)
        yield from self.seq((.12,"up"),(.58,"ctrl","up"),(.18,))
        yield from self.aim(-.42)
        yield from self.go(-50.92,-19.67,2.4,.35)
        self.checkpoint("far end of the cavern ramp")
        yield from self.aim(-1.36)
        yield from self.seq((.12,"up"),(.67,"ctrl","up"),(.55,"up"),(.25,))
        yield from self.aim(0.03)
        yield from self.go(-55.4,-32.7,5.2,.35)
        self.checkpoint("entered Waterway",("WATERWAY",))

    def play(self):
        self.checkpoint("first ledge")
        x, _, z, _ = self.xyzh()
        yield from self.aim(math.atan2(-12.98-x, z-171.05))
        yield from self.hold(.15,"up")
        yield from self.wait_for(lambda: self.f("player_z") <= 171.75, 2, "ctrl","up")
        yield from self.hold(.27)
        self.checkpoint("rocking slab")
        x, _, z, _ = self.xyzh()
        yield from self.aim(math.atan2(-12.0-x, z-167.5))
        yield from self.hold(.105,"up")
        yield from self.wait_for(lambda: self.f("player_z") <= 168.02, 2, "ctrl","up")
        yield from self.hold(.25)
        self.checkpoint("second ledge")
        yield from self.aim(.04)
        yield from self.go(-11.86, 165.8, 1.5, .25)
        self.checkpoint("last lip before two rising gaps")
        x, _, z, _ = self.xyzh()
        yield from self.aim(math.atan2(-13.15-x, z-162.7))
        yield from self.seq((.095,"up"), (.62,"ctrl","up"), (.24,))
        self.checkpoint("third ledge")
        yield from self.aim(-.42)
        yield from self.go(-13.85,161.52,1.3,.29)
        x, _, z, _ = self.xyzh()
        yield from self.aim(math.atan2(-15.85-x, z-158.9))
        yield from self.seq((.09,"up"), (.62,"ctrl","up"), (.28,))
        self.checkpoint("exit ledge")
        x, _, z, _ = self.xyzh()
        yield from self.aim(math.atan2(-16.0-x, z-155.56))
        self.phase = "NGCAVE portal"
        yield from self.wait_for(lambda: self.room == "NSHOOT", 3, "up")
        yield from self.aim(-.035)
        self.phase = "NSHOOT portal"
        yield from self.wait_for(lambda: self.room == "ENTER", 7, "up")
        self.checkpoint("entered pressure-button hall")
        yield from self.hold(1.9,"up")
        yield from self.go(-17.64,106.7,9,.28)
        self.checkpoint("entrance ramp")
        yield from self.aim(0.025)
        yield from self.go(-17.62,103.17,2.0,.25)
        yield from self.press_entrance_buttons()
        self.checkpoint("both entrance buttons")
        if self.f("score") < 200:
            raise ValueError("did not press both original entrance buttons")
        yield from self.go(-17.65,103.06,1.5,.27)
        yield from self.aim(.03)
        yield from self.seq((.97,"up"),(.18,"ctrl","up"),(.27,"up"),(.18,"ctrl","up"),
                            (.74,"up"),(.2,"ctrl","up"),(3.9,"up"),(.3,))
        self.checkpoint("passed the eye gate",("DROP","FLEX"))
        if self.room != "FLEX" or self.f("player_z") > 69:
            yield from self.go(-17.5,69,4,.32)
        yield from self.go(-17.84,65.92,2.0,.40)
        yield from self.aim(-1.57)
        self.flex_entry_score = self.f("score")
        for i in range(75):
            if self.f("score") >= self.flex_entry_score + 1000:
                break
            yield from self.seq((.10,"shift","ctrl"),(.33,)) if i % 4 == 0 else self.seq((.09,"shift"),(.24,))
        self.checkpoint("both birds defeated")
        if self.f("score") < self.flex_entry_score + 1000:
            raise ValueError("did not defeat both original birds")
        # Original delay 2.5 s plus 1.57 rad at .2 rad/s.
        yield from self.hold(12.3)
        for attempt in range(4):
            yield from self.go(-17.9,65.33,1.5,.28)
            if (yield from self.flex_cross()):
                break
            yield from self.aim(3.14)
            yield from self.go(-21.0,78.4,6.5,.4)
            yield from self.go(-20.7,80.00,2.1,.29)
            yield from self.seq((.61,"ctrl","z"),(.37,))
            yield from self.aim(0)
            yield from self.go(-18.14,65.61,4.7,.32)
            yield from self.hold(.23*attempt)
        self.checkpoint("crossed Flex bridge",("CURVE",))
        yield from self.go(-55.35,64.15,3,.30)
        yield from self.aim(0)
        yield from self.approach_entrance_stairs()
        yield from self.aim(.13)
        yield from self.seq((1.03,"up"),(.87,"ctrl","up"),(.28,))
        self.checkpoint("ENTERT upper bank")
        yield from self.aim(0)
        yield from self.cross_central_passage()
        yield from self.go(-55.42,4.0,8.1,.31)
        self.checkpoint("HOLLY portal approach")
        yield from self.go(-55.44,-13.0,5.4,.22)
        yield from self.wait_for(lambda: self.room == "FALL" and self.f("player_y") < -51, 9)
        yield from self.lower_cavern()
        yield from self.aim(0)
        yield from self.go(-55.55,-39.3,3,.29)
        yield from self.collect_waterway_pearls()

    def approach_entrance_stairs(self):
        yield from self.go(-55.85,35.95,10,.28)
        self.checkpoint("ENTERT stairs")

    def cross_central_passage(self):
        yield from self.go(-54.9,29.5,2.4,.35)
        self.checkpoint("ENTERT central passage")

    def collect_waterway_pearls(self):
        yield from self.go(-58.49,-40.78,1.9,.25)
        self.checkpoint("collected Waterway pearl", ("WATERWAY",))
        if self.f("treasure") < 1 or self.f("score") < 1700:
            raise ValueError("did not collect the original Waterway pearl")

    def control(self, frame):
        if frame.campaign is None:
            return ()
        self.frame = frame
        if self.row["campaign_enabled"] != "1" or self.row["replay"] != "0":
            raise ValueError("expected original live campaign mode")
        if int(self.row["lives"]) < 3:
            self.checkpoint("death in " + self.phase)
            raise ValueError("live rehearsal lost a life")
        if self.opening is not None:
            keys = self.opening(frame)
            if keys is not None:
                return keys
            self.opening = None
        return next(self.plan, None)


control = Temple().control
