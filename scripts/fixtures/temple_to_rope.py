"""Play the normal retail Temple from its opening through the high bridge.

This key-only route uses a pinned test clock at eight ms per present.
It verifies the moving floats, George, the timed gates and the approach to
the rope chamber. It stops before completing Temple.
"""
import math

from fixtures.temple_waterway import Temple


class TempleToRope(Temple):
    def play(self):
        yield from super().play()
        yield from self.waters_to_exit()
        if self.f("score") < 3200 or self.f("lives") != 3:
            raise ValueError("expected George defeated and all three lives retained")

    def fight(self, enemy, seconds=38):
        end = self.t + seconds
        next_attack = self.t
        release = 0
        attacks = 0
        saw_enemy = False
        while self.t < end:
            rows = self.frame.entities.get(enemy, [])
            if not rows:
                if saw_enemy:
                    return
                yield ()
                continue
            target = rows[0]
            hp = float(target.get("health") or 0)
            if target["active"] == "1":
                saw_enemy = True
            if hp <= 0:
                yield from self.hold(1)
                return
            ex, ez = float(target["x"]), float(target["z"])
            x, _, z, h = self.xyzh()
            dist = math.hypot(ex-x, ez-z)
            angle = math.remainder(math.atan2(ex-x,z-ez)-h, math.tau)
            keys = []
            if abs(angle) > .17:
                keys.append("right" if angle > 0 else "left")
            if dist > .86 and abs(angle) < .65:
                keys.append("up")
            if dist < .47 and abs(angle) < .4:
                keys.append("down")
            if abs(angle) < .5 and dist < 1.40 and self.t >= next_attack:
                release = self.t+.105
                next_attack = self.t+.28
                attacks += 1
                if getattr(self, "straight_strikes", False):
                    keys = [k for k in keys if k not in ("left", "right")]
            if self.t < release:
                keys.append("space" if attacks % 4 == 1 else "shift")
            yield keys
        self.checkpoint("failed to defeat "+enemy)
        raise ValueError("fight timeout: "+enemy)

    def steer_water(self, target_x, target_z, dt, jumping=False):
        end = self.t+dt
        while self.t<end:
            x,y,z,h=self.xyzh()
            p=self.frame.entities["PLAYER"][0]
            vx,vy,vz=(float(p[k]) for k in ("vx","vy","vz"))
            ax,az=target_x-x,target_z-z
            ux=max(-3.8,min(3.8,ax*6))
            uz=max(-3.8,min(3.8,az*6))
            keys=[]
            if vx<ux-.22:keys.append("x")
            if vx>ux+.22:keys.append("z")
            if vz<uz-.22:keys.append("down")
            if vz>uz+.22:keys.append("up")
            if jumping:keys.append("ctrl")
            yield keys

    def ride_floats(self):
        """Waterway: the plank and the two moving floats."""
        yield from self.go(-55.62,-42.5,2.5,.22)
        self.phase="Waterway plank"
        yield from self.wait_for(lambda: self.f("player_z") <= -47.16, 4,"up")
        self.checkpoint("reached Waterway plank")
        self.phase="first moving float"
        yield from self.steer_water(-55.54,-49.46,.96,True)
        yield from self.steer_water(-55.54,-49.46,.25)
        self.checkpoint("first moving float")
        yield from self.hold(2.60)
        yield from self.hold(.21,"up")
        self.checkpoint("second float takeoff")
        yield from self.steer_water(-55.55,-54.08,1.03,True)
        yield from self.steer_water(-55.55,-54.08,.25)
        self.checkpoint("second float landing")

    def cross_high_bridge(self):
        """BRIDGE: under the swinging hammer to the Exit rope room."""
        self.checkpoint("reached central bridge",("BRIDGE",))
        yield from self.steer_water(-55.79,-83.6,.95)
        yield from self.steer_water(-55.78,-105.8,6.18)
        self.checkpoint("on the high bridge")
        yield from self.steer_water(-55.77,-112.15,2.2,True)
        self.checkpoint("entered Exit rope room",("EXIT",))

    def waters_to_exit(self):
        yield from self.ride_floats()
        self.phase="ride moving float north"
        yield from self.wait_for(lambda: self.f("player_z") < -55.18, 7)
        yield from self.hold(.24,"up")
        self.checkpoint("far Waterway takeoff")
        yield from self.steer_water(-55.57,-59.47,1.15,True)
        yield from self.steer_water(-55.57,-59.47,.25)
        self.checkpoint("far Waterway ledge")
        yield from self.hold(.12,"up")
        yield from self.steer_water(-55.4,-62.55,1.00,True)
        yield from self.hold(.35)
        self.checkpoint("crossed Waterway pool")
        yield from self.fight("WATGEO")
        self.checkpoint("defeated Waterway George")
        yield from self.go(-57.75,-63.35,2.3,.22)
        yield from self.go(-60.1,-63.35,2.3,.22,jump=True)
        self.checkpoint("west Waterway side gate",("DLEFT",))
        yield from self.aim(0)
        yield from self.go(-62.5,-65.35,2.8,.32)
        yield from self.go(-66.50,-70.10,2.8,.32)
        yield from self.go(-66.53,-74.25,2.8,.32)
        self.checkpoint("west Waterway upper ramp",("UPLEFT",))
        yield from self.go(-65.5,-77.35,2.4,.30)
        yield from self.go(-62.45,-81.88,2.6,.30)
        yield from self.go(-59.50,-82.29,2,.28,settle=0)
        self.checkpoint("left bridge plate")
        for tx,tz in ((-64.25,-80.2),(-65.5,-78.1),(-66.55,-74.16)):
            yield from self.go(tx,tz,2.3,.46,settle=0)
        self.checkpoint("south portal obstacle")
        yield from self.steer_water(-66.66,-71.32,1.13,True)
        self.checkpoint("jumped south portal obstacle")
        yield from self.hold(.07,"down")
        yield from self.steer_water(-66.15,-68.55,1.0,True)
        self.checkpoint("jumped the lower side ramp")
        for tx,tz,tol in ((-64.90,-67.18,.55),(-61.62,-64.45,.55),
                           (-57.5,-63.48,.53),(-53.83,-63.28,.48)):
            yield from self.go(tx,tz,2.5,tol,settle=0)
        self.checkpoint("right Waterway side gate approach")
        yield from self.steer_water(-50.69,-63.31,1.04,True)
        self.checkpoint("jumped right Waterway side gate",("DRIGHT",))
        for tx,tz,tol in ((-48.65,-65.5,.54),(-45.51,-68.94,.50),
                           (-44.72,-71.00,.43)):
            yield from self.go(tx,tz,2.1,tol,settle=0)
        yield from self.steer_water(-44.74,-74.15,1.01,True)
        self.checkpoint("right Waterway upper ramp",("UPRIGHT",))
        for tx,tz,tol in ((-45.73,-77.73,.50),(-48.52,-81.91,.56),
                           (-51.76,-82.29,.34),(-53.89,-82.29,.31)):
            yield from self.go(tx,tz,2.2,tol,settle=0)
        yield from self.cross_high_bridge()


control = TempleToRope().control
