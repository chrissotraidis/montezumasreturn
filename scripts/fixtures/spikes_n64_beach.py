"""Portable controller route through WORKS and the submerged BENDER passage."""
import math
from fixtures.spikes_beach import SpikesBeach, verify

class SpikesN64Beach(SpikesBeach):
    def swim_to(self,tx,ty,tz,duration):
        end=self.t+duration
        while self.t<end:
            x,y,z,yaw=self.xyzh()
            dx,dy,dz=tx-x,ty-y,tz-z
            distance=math.hypot(dx,dz)
            angle=math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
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
