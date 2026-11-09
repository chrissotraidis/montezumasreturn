"""Fight the original final boss using the keyboard and read-only actor state.

Use MONTE_ENTITY_AI_STATE=1 and include MBOSS and PLAYER in --entity-ids.
The alternate WOODX entry verifies combat separately from campaign progress.
"""

import csv
import math

from fixtures.steering import steer_world
from fixtures.temple_boss import TempleBoss


class HallsBossFight:
    def head_kicks(self, seconds):
        end=self.t+seconds
        mode=None
        state_at=self.t
        jump_at=kick_at=-99.
        cycle_action=set()
        yaw_prev=self.f("yaw")
        hp=10.
        retreat=False
        lives = int(self.row["lives"])
        while self.t<end:
            remaining = int(self.row["lives"])
            if remaining < lives:
                if not remaining:
                    raise ValueError("ran out of lives in the original Montezuma fight")
                lives = remaining
                # The original respawn clears its keyboard state. Release
                # every held key before applying fresh movement.
                yield from self.hold(.22)
                mode = None
                retreat = False
                jump_at = kick_at = -99.
                yaw_prev = self.f("yaw")
                self.checkpoint("resumed the original Montezuma fight after respawn")
            b=self.frame.entities["MBOSS"][0]
            cur=float(b["health"])
            if cur<hp:
                hp=cur
                self.checkpoint(f"landed original face kick, boss health {hp:.3f}")
            if cur<=0: return
            x,y,z,yaw=self.xyzh()
            tx,tz=float(b["x"]),float(b["z"])
            dx,dz=tx-x,tz-z
            d=math.hypot(dx,dz)
            state=int(b["ai_state"])
            if state!=mode:
                mode=state
                state_at=self.t
                cycle_action.clear()
            elapsed=self.t-state_at
            cycle=int(elapsed/1.568)
            phase=elapsed-cycle*1.568
            front=float(b["ai_yaw"])
            bearing=math.atan2(-dx,dz)
            front_error=math.remainder(front-bearing,math.tau)
            a=math.remainder(math.atan2(dx,-dz)-yaw,math.tau)
            turn=math.remainder(yaw-yaw_prev,math.tau)
            yaw_prev=yaw
            if state==49:
                offset=0.03
                reach=1.28 if phase<.72 else 1.44
            else:
                offset=0.05
                reach=1.37
            # Move around him to keep his face in front of the kick.
            tangent=max(-2.7,min(2.7,4.6*math.remainder(front_error+offset,math.tau)))
            radial=max(-2.7,min(3.5,6.2*(d-reach)))
            if d>2.45:
                tangent*=.44
            ux=dx*radial/max(.01,d)+math.cos(bearing)*tangent
            uz=dz*radial/max(.01,d)+math.sin(bearing)*tangent
            # If a face kick pushed him outside his authored range, clear the
            # path between him and his original standing point.
            ax,az=tx-24.12231,tz+175.45
            arena_d=math.hypot(ax,az)
            if state!=49 and arena_d>1.54: retreat=True
            if state==49 or arena_d<.99: retreat=False
            if retreat:
                target_x=tx+2.24*ax/max(.1,arena_d)
                target_z=tz+2.24*az/max(.1,arena_d)
                ux=max(-3.5,min(3.5,4.8*(target_x-x)))
                uz=max(-3.5,min(3.5,4.8*(target_z-z)))
            player=self.frame.entities["PLAYER"][0]
            ux-=float(player["vx"]); uz-=float(player["vz"])
            forward=ux*math.sin(yaw)-uz*math.cos(yaw)
            right=ux*math.cos(yaw)+uz*math.sin(yaw)
            keys=[]
            if abs(a-4*turn)>.095:keys.append("right" if a-4*turn>0 else "left")
            if abs(forward)>.20: keys.append("up" if forward>0 else "down")
            if abs(right)>.20: keys.append("x" if right>0 else "z")
            vy=float(player["vy"])
            ground=y<-.32 and abs(vy)<.16
            if state==49 and ground and self.t-jump_at>.46:
                if .10<phase<.25 and (cycle,"kick") not in cycle_action and d<1.65:
                    jump_at=self.t
                    cycle_action.add((cycle,"kick"))
                elif .87<phase<1.05 and (cycle,"dodge") not in cycle_action:
                    jump_at=self.t
                    cycle_action.add((cycle,"dodge"))
            if self.t-jump_at<.09:
                keys.append("ctrl")
            if (state==49 and .49<phase<.69 and .12<y<.31 and vy<-.18
                    and abs(a)<.22 and abs(front_error)<.43 and 1.1<d<1.51
                    and self.t-kick_at>.48):
                kick_at=self.t
            if self.t-kick_at<.08:
                keys.append("space")
            yield keys
        raise ValueError("timed original stomp openings did not defeat Montezuma")



class HallsAlternateFight(HallsBossFight, TempleBoss):
    steer = steer_world

    def approach(self):
        if self.room == "DROPINX":
            yield from self.wait_for(lambda: self.room == "WSTARTX",10)
            yield from self.hold(1.25)
        if self.room == "WSTARTX":
            yield from self.steer((2.7,-184.99),3.1)
            yield from self.steer((7.93,-184.99),1.94)
        if self.room == "TOBOSSX":
            yield from self.steer((10.55,-185.02),1.13)
            yield from self.steer((10.57,-175.48),3.40)
            yield from self.steer((15.39,-175.48),1.73)
        self.checkpoint("entered alternate Montezuma arena",("MROOMX",))

    def play(self):
        yield from self.hold(.85)
        self.checkpoint("WOODX start")
        yield from self.approach()
        yield from self.steer((19.8,-175.54),1.7)
        yield from self.aim(math.pi*.5)
        self.checkpoint("started Montezuma's original attacks")
        self.phase="jump kicks against Montezuma"
        yield from self.head_kicks(230)
        self.checkpoint("defeated Montezuma")
        yield from self.hold(5)


control = HallsAlternateFight().control


def verify(output):
    with (output / "entities.csv").open(newline="") as file:
        if not any(row["id"] == "MBOSS" and row["health"] and float(row["health"]) <= 0
                   for row in csv.DictReader(file)):
            raise ValueError("did not defeat the original final boss")
    with (output / "campaign.csv").open(newline="") as file:
        if not any(row["room"] == "MROOMX" and int(row["score"]) == 10000
                   and row["campaign_enabled"] == "0" and row["replay"] == "0"
                   for row in csv.DictReader(file)):
            raise ValueError("did not observe the original boss award")
