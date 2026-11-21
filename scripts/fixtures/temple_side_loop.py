"""Original-game Temple side loop through ordinary keys, not injected state.

Use verify_native_feedback with clock-step 8, the named secret-guard/gem entities,
and anonymous UPWEGO/AC/TOJAMES/JAMES observations. The feedback heading offset
normalizes telemetry after horizontal-rope release; raw reference rows stay intact.
"""
import math
from fixtures.temple_secret_gem import SecretGem
class NativeTempleSideLoop(SecretGem):
    heading_offset=0.0
    def xyzh(self):
        x,y,z,yaw=super().xyzh()
        return x,y,z,math.remainder(yaw+self.heading_offset,math.tau)

    def play(self):
        yield from super().play()
        yield from self.steer((-16.8,-126.4),5)
        yield from self.steer((-16.8,-122.9),3)
        yield from self.steer((-17.0,-121.8),2)
        yield from self.steer((-12.2,-121.8),4)
        self.checkpoint('native moving-bar room entry',('UPWEGO',))
        yield from self.aim(0)
        yield from self.hold(1)
        self.phase='native lower moving-bar approach'
        end=self.t+8
        while self.row['locomotion'] not in ('4','5'):
            if self.t>end:raise ValueError('native moving bar did not catch')
            yield from self.steer((-10.4,-121.8),.12)
        self.checkpoint('native attached to rising bar',('UPWEGO',))
        yield from self.wait_for(lambda:self.f('player_y')>-8.0,20)
        yield from self.hold(.12,'right')
        yield from self.aim(0)
        self.checkpoint('native oriented before upper release')
        yield from self.wait_for(lambda:self.f('player_y')>1.0,8)
        self.checkpoint('native upper dismount',('UPWEGO',))
        self.heading_offset=math.pi
        yield from self.steer((-14.0,-122.0),1.4,jump=True)
        yield from self.steer((-12.2,-122.0),1.6)
        yield from self.steer((-12.2,-127.0),4)
        self.checkpoint('native AC rail approach',('AC',))
        yield from self.aim(0)
        yield from self.hold(1)
        yield from self.steer((-12.15,-139.4),5)
        self.checkpoint('native AC raised ramp takeoff',('AC',))
        end=self.t+3
        while self.row['locomotion'] not in ('4','5'):
            if self.t>end:raise ValueError('native raised ramp rail was not grabbed')
            yield from self.steer((-12.15,-145.0),.08,jump=True)
        self.checkpoint('native attached to AC rail',('AC',))
        yield from self.hold(.12)
        yield from self.steer((-12.15,-165.0),7)
        self.checkpoint('native AC rail outcome',('AC',))
        yield from self.wait_for(lambda:self.f('player_z') < -199.0,5)
        self.checkpoint('far end platform approach',('AC',))
        yield from self.hold(.08,'ctrl')
        yield from self.steer((-12.3,-199.6),1.2)
        self.checkpoint('end platform landing')
        yield from self.steer((-15.0,-199.6),2.5)
        self.checkpoint('first far end step')
        yield from self.steer((-16.0,-199.6),1.4,jump=True)
        self.checkpoint('upper far end step')
        yield from self.hold(.2)
        yield from self.steer((-19.0,-199.6),2.2,jump=True)
        self.checkpoint('TOJAMES doorway outcome')
        yield from self.steer((-22.0,-199.6),2.0)
        self.checkpoint('TOJAMES end platform route',('TOJAMES',))
        yield from self.steer((-22.1,-200.1),1.3,jump=True)
        yield from self.hold(.25)
        self.checkpoint('TOJAMES entrance step')
        yield from self.steer((-22.5,-196.3),2.3,jump=True)
        self.checkpoint('TOJAMES raised passage')
        yield from self.hold(.2)
        yield from self.steer((-22.5,-190.0),2.8)
        self.checkpoint('JAMES entry')
        yield from self.steer((-22.5,-175.0),4.5)
        self.checkpoint('JAMES upper descent')
        yield from self.steer((-22.5,-150.0),7)
        self.checkpoint('JAMES lower descent')
        yield from self.steer((-22.5,-136.3),6)
        self.checkpoint('JAMES exit lip')
        yield from self.steer((-22.5,-131.0),3,jump=True)
        self.checkpoint('side loop return outcome',('SECROT',))
control=NativeTempleSideLoop().control
