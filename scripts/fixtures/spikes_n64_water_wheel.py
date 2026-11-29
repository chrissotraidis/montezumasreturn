"""Ordinary T2 route through both rotating pads and the earned water-wheel lock."""
import math
from fixtures.spikes_n64_route_base import SpikesN64RouteBase


class SpikesN64WaterRoute(SpikesN64RouteBase):
    def steer(self,target,seconds,**kwargs):
        yield from super().steer(target,seconds,**kwargs)
        if target==(99.44,49.63) and self.room=='DUH':
            yield from super().steer(target,.6,**kwargs)

    def cross_boojump(self):
        yield from self.steer((76.22, 52.79), .61)
        yield from self.steer((75.07, 51.34), .83)
        yield from self.steer((73.81, 49.08), 1.04)
        yield from self.steer((73.79, 47.44), .78)
        self.checkpoint("at the south BOOJUMP ledge")
        yield from self.aim(0)
        # Observe the moving support before leaving the static ledge. A later
        # arrival can put the second plate's outward face in the landing path.
        def support():
            return next(e for e in self.frame.entities.get("", ())
                        if e["home_room"]=="BOOJUMP" and e["x"] and e["y"] and e["z"]
                        and abs(float(e["x"])-73.7916)<.03 and float(e["y"])< -4.4
                        and 45.2<float(e["z"])<45.5)
        self.phase="wait on the ledge for the rotating-pad approach phase"
        prior=float(support()["z"])
        deadline=self.t+20
        while self.t<deadline:
            body=support();current=float(body["z"])
            if 45.3547<=current<=45.3552 and current<prior and float(body["y"])< -4.546:
                self.checkpoint(f"observed south pad approach phase y={body['y']} z={body['z']}")
                break
            prior=current
            yield ()
        else:
            raise ValueError("rotating pads did not reach the approach phase")
        yield from self.hold(.12, "up")
        self.phase = "jump onto the south rotating pad"
        start = self.t
        while self.t < start + 3:
            if self.f("player_y") < -7.15:
                raise ValueError("fell below the first rotating pad")
            yield from self.steer((73.79, 45.35), .026, jump=self.t < start + .72, maximum=4.25)
        # Keep centered until the rotating support lifts Max into reach.
        until=self.t+3
        while self.t<until and self.f("player_y")< -3.05:
            yield from self.steer((73.79,45.35),.026,maximum=2)
        self.checkpoint("landed on the south rotating pad")
        if self.f("player_y") < -3.2 or abs(self.f("player_z") - 45.35) > .4:
            raise ValueError("did not land on the original south rotating pad")

        # Leave while the first pad still supplies a launch contact. Use the
        # second pad for the remaining jump instead of relying on a long flight.
        self.phase = "move to the north lip of the first rotating pad"
        # Position alone can already be over the lip while the support is
        # carrying Max south. Build the same northward run-up before jumping.
        yield from self.wait_for(lambda: self.f("player_z") < 45.05 and self.f("vz") < -3, .85, "up")
        self.checkpoint("takeoff from the north side of the first rotating pad")
        self.phase = "land on the second rotating pad"
        start=self.t
        while self.t<start+1.4:
            yield from self.steer((73.79,42.32),.026,jump=self.t<start+.72,maximum=4.25)
        self.checkpoint("landed on the second rotating pad")
        if self.f("player_y")< -3.2 or abs(self.f("player_z")-42.32)>.3:
            raise ValueError("missed the second pad")
        yield from self.hold(.1)
        self.phase = "jump from the second pad to the north ledge"
        yield from self.wait_for(lambda: self.f("player_z") < 39.48, 2.4, "up", "ctrl")
        yield from self.steer((73.79, 39.27), .37)
        self.checkpoint("landed on the north BOOJUMP ledge")
        if self.f("player_y") < -4.7:
            raise ValueError("missed the north BOOJUMP ledge")
        yield from self.steer((73.81, 38.42), .83)
        self.checkpoint("entered HDKEE from the south", ("HDKEE",))

    def swim_to_endor(self):
        self.momentum_swim=True
        yield from super().swim_to_endor()

    def swim_to(self,tx,ty,tz,duration):
        if not getattr(self,'momentum_swim',False):
            yield from super().swim_to(tx,ty,tz,duration)
            return
        end=self.t+duration
        while self.t<end:
            if self.row['locomotion']!='2':
                self.previous_swim=None
                yield from super().swim_to(tx,ty,tz,min(.026,end-self.t))
                continue
            x,y,z,yaw=self.xyzh();pitch=self.f('pitch')
            dx,dy,dz=tx-x,ty-y,tz-z;distance=math.hypot(dx,dz)
            angle=math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
            desired=max(-1.54,min(1.54,math.atan2(dy,distance)))
            pitch_error=desired-pitch;yr=pr=0
            previous=getattr(self,'previous_swim',None)
            if previous and self.t>previous[0]:
                dt=self.t-previous[0]
                yr=max(-1.257,min(1.257,math.remainder(yaw-previous[1],math.tau)/dt))
                pr=max(-1.257,min(1.257,(pitch-previous[2])/dt))
            self.previous_swim=(self.t,yaw,pitch)
            # Estimate visible angular speed and release before overshooting.
            aim=angle-yr*abs(yr)/(2*math.pi)
            tilt=pitch_error-pr*abs(pr)/(2*math.pi)
            keys=[]
            if abs(aim)>.05 and distance>.1:keys.append('right' if aim>0 else 'left')
            if abs(tilt)>.05:keys.append('down' if tilt>0 else 'up')
            if (distance<=.1 or abs(angle)<.4) and abs(pitch_error)<.45 and math.hypot(distance,dy)>.16:keys.append('ctrl')
            yield keys


class SpikesN64WaterWheel(SpikesN64WaterRoute):
    def checkpoint(self,message,*args,**kwargs):
        super().checkpoint(message,*args,**kwargs)
        if message=="original water wheel cleared the passage":
            self.wheel_done=True

    def control(self,frame):
        keys=super().control(frame)
        return None if getattr(self,"wheel_done",False) else keys


control=SpikesN64WaterWheel().control
