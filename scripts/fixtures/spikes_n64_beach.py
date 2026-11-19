"""Portable controller route through WORKS and the submerged BENDER passage."""
import math
from fixtures.spikes_beach import SpikesBeach, verify

class SpikesN64Beach(SpikesBeach):
    def press_top_button(self):
        if self.active("WORKSMASK"):
            yield from self.hold(.12)
            yield from self.wait_for(lambda: not self.active("WORKSMASK"),3,"ctrl")

    def water_button(self):
        self.phase = "step off the south side of the WORKS ledge"
        for keys in self.steer((27.8, 3.72), 1.9):
            if self.row["locomotion"] in ("2", "3"):
                break
            yield keys
        yield from self.wait_for(lambda: self.row["locomotion"] in ("2", "3"), 2.2)
        self.checkpoint("splashed into WORKS")
        # Dive near the middle before approaching the east button; entering
        # diagonally after a different fight can pin Max against the rim.
        self.phase = "dive below the WORKS rim"
        until = self.t + 6
        while self.t < until and self.f("player_y") > 2.8:
            yield from self.swim_to(27.0, 2.4, 3.6, .026)
        self.phase = "press the original underwater button"
        until = self.t + 14
        while self.t < until and self.height("WATWORKS") < 3.85:
            yield from self.swim_to(30.96, 1.88, 2.67, .026)
        self.checkpoint("underwater button and rising WORKS pool")
        if self.height("WATWORKS") < 3.85:
            raise ValueError("failed to press the original submerged button")

    def swim_to(self,tx,ty,tz,duration):
        end=self.t+duration
        while self.t<end:
            x,y,z,yaw=self.xyzh()
            dx,dy,dz=tx-x,ty-y,tz-z
            distance=math.hypot(dx,dz)
            angle=math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
            if self.row["locomotion"]=="3":
                keys=[]
                if abs(angle)>.08 and distance>.1:
                    keys.append("right" if angle>0 else "left")
                if abs(angle)<.4 and distance>.1:
                    keys.append("up")
                # Surface controls walk and jump; they cannot pitch the body
                # toward an underwater waypoint. Fresh presses clear the rim.
                if dy>=-.2 and self.t%.6<.12:
                    keys.append("ctrl")
                yield keys
                continue
            desired=max(-1.54,min(1.54,math.atan2(dy,distance)))
            pitch=desired-self.f("pitch")
            keys=[]
            if abs(angle)>.08 and distance>.1:
                keys.append("right" if angle>0 else "left")
            if abs(pitch)>.08:
                keys.append("down" if pitch>0 else "up")
            # Horizontal yaw is immaterial when swimming directly up/down.
            # The native fixture stops turning inside this same .1-unit band.
            if (distance<=.1 or abs(angle)<.4) and abs(pitch)<.45 and math.hypot(distance,dy)>.16:
                keys.append("ctrl")
            yield keys

control=SpikesN64Beach().control
