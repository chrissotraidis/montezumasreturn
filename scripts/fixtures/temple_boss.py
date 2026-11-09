"""Fight Gog and take the authentic exit in the retail T1X boss layout.

Run with the private feedback driver and --guest-args="-wt1.wpr t1x".
This is a direct level start, so it does not earn a campaign unlock.
"""
import csv
import math

from fixtures.temple_waterway import Temple


class TempleBoss(Temple):
    def __init__(self):
        super().__init__()
        self.opening = None

    def fight(self, enemy, seconds=60, *, reentry=None):
        begin = self.t
        jump_until = kick_at = hit_until = recover_until = 0
        saw = False
        lives = int(self.row["lives"])
        while self.t < begin+seconds:
            if int(self.row["lives"]) < lives:
                self.checkpoint("original respawn after losing a life")
                lives = int(self.row["lives"])
                jump_until = kick_at = hit_until = recover_until = 0
                yield from self.hold(.38)
                if reentry is not None:
                    yield from reentry(enemy)
            target = self.frame.entities.get(enemy, [])
            if not target:
                if saw:
                    return
                yield ()
                continue
            target = target[0]
            hp=float(target["health"])
            if hp<=0:
                yield from self.hold(1.1)
                return
            saw |= target["active"]=="1"
            x,y,z,h=self.xyzh()
            dx,dz=float(target["x"])-x,float(target["z"])-z
            d=math.hypot(dx,dz)
            a=math.remainder(math.atan2(dx,-dz)-h,math.tau)
            keys=[]
            if abs(a)>.13:keys.append("right" if a>0 else "left")
            if abs(a)<.55:
                if d>2.05 and self.t>recover_until: keys.append("up")
                if d<.96 or self.t<recover_until: keys.append("down")
            if d<1.85 and abs(a)<.40 and self.t>recover_until and self.t>jump_until+.16:
                jump_until=self.t+.27
                kick_at=self.t+.115
                hit_until=kick_at+.092
                recover_until=self.t+.54
            if self.t<jump_until:keys.append("ctrl")
            if kick_at<=self.t<hit_until:keys.append("space")
            if d>1.45 and self.t<recover_until and "down" in keys:
                keys.remove("down")
            yield keys
        raise ValueError("boss not defeated in time")

    def play(self):
        yield from self.hold(.9)
        self.checkpoint("started alternate Temple boss layout",("PLACEX",))
        yield from self.go(-83.05,-165.43,3.3,.27)
        self.checkpoint("touched Gog button")
        yield from self.hold(3.20)
        yield from self.fight("GOG", 126)
        self.phase="waiting for Gog's original death action"
        yield from self.wait_for(lambda: self.f("score") >= 5000, 8)
        self.checkpoint("Gog defeat awarded 5,000 points")
        yield from self.aim(-1.57)
        yield from self.go(-92.6,-165.35,4,.31)
        yield from self.go(-105,-165.80,4.5,.32)
        yield from self.go(-121.60,-165.94,6.0,.25)
        yield from self.wait_for(lambda: self.room == "SEEYAX" and self.f("player_y") < -54, 9)
        self.checkpoint("falling toward original alternate Temple finish trigger")

    def control(self, frame):
        if not frame.campaign:
            return ()
        self.frame = frame
        if int(self.row["lives"]) == 0:
            raise ValueError("no lives left in the original boss layout")
        return next(self.plan, None)
control = TempleBoss().control


def verify(output):
    # The original results dispatch happens after the last gameplay
    # update. Check its actual finish flag after the driver releases keys.
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["level"] == "t1x" and row["room"] == "SEEYAX"
                   and row["campaign_enabled"] == "0" and row["replay"] == "0"
                   and row["exit_flag"] == "1" and row["state"] == "4"
                   and int(row["score"]) >= 5000 for row in csv.DictReader(file)):
            raise ValueError("the original alternate Temple exit did not fire")
