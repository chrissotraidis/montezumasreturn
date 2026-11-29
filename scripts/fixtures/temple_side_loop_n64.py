"""Portable Temple side-loop controller using only ordinary input keys.

Continue the canonical recorded opening through tick 10,000 with sim_feedback;
then traverse SECROT/SECTOUP/UPWEGO/AC/TOJAMES/JAMES and return to SECROT.
Requires the player's converted Temple and reference dt trace; no state injection.
"""
from fixtures.temple_secret_gem_n64 import N64SecretGem


class TempleSideLoop(N64SecretGem):
    def play(self):
        yield from super().play()
        yield from self.traverse_side_loop()

    def traverse_side_loop(self):
        if self.room == "JEFFER":
            # The guard can follow Max through the doorway and drop its gem there.
            yield from self.steer((-20.0, -126.6), 6)
        self.checkpoint('secret reward before east passage',('SECROT',))
        yield from self.steer((-16.8,-126.4),5)
        self.checkpoint('east passage approach',('SECROT',))
        yield from self.steer((-16.8,-122.9),3)
        self.checkpoint('east connecting passage',('SECTOUP',))
        yield from self.cross_baffle()
        yield from self.steer((-12.2,-121.8),4)
        self.checkpoint('side lift room entry',('UPWEGO',))
        yield from self.aim(0)
        yield from self.hold(1)
        self.phase='approaching the lower moving bar'
        end=self.t+8
        while self.row['locomotion']!='4':
            if self.t>end:raise ValueError('moving bar did not catch')
            yield from self.steer((-10.4,-121.8),.12)
        self.checkpoint('attached to the rising bar',('UPWEGO',))
        self.phase='riding the moving bar to the upper passage'
        yield from self.ride_lift()
        self.checkpoint('upper moving bar dismount',('UPWEGO',))
        yield from self.steer((-14.0,-122.0),1.4,jump=True)
        self.checkpoint('upper side ledge outcome')
        yield from self.steer((-12.2,-122.0),1.6)
        self.checkpoint("aligned to the upper wall opening")
        yield from self.steer((-12.2,-127.0),4)
        self.checkpoint('upper rope corridor outcome',('AC',))
        yield from self.aim(0)
        yield from self.hold(1)
        yield from self.steer((-12.15,-139.4),5)
        self.checkpoint('AC raised ramp takeoff',('AC',))
        yield from self.cross_ac_rail()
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
        yield from self.descend_james()
        yield from self.steer((-22.5,-136.3),6)
        self.checkpoint('JAMES exit lip')
        yield from self.steer((-22.5,-131.0),3,jump=True)
        self.checkpoint('side loop return outcome',('SECROT',))

    def cross_baffle(self):
        yield from self.steer((-17.0,-121.8),2)
        self.checkpoint("around the wooden passage baffle",("SECTOUP",))

    def cross_ac_rail(self):
        self.phase='jumping from the raised ramp to the rail'
        end=self.t+3
        while self.row['locomotion']!='4':
            if self.t>end:raise ValueError('raised ramp rail was not grabbed')
            yield from self.steer((-12.15,-145.0),.08,jump=True)
        self.checkpoint('attached to AC rail',('AC',))
        yield from self.hold(.12)
        yield from self.steer((-12.15,-165.0),7)
        self.checkpoint('AC rail mid-corridor outcome',('AC',))
        release_z = getattr(self, 'ac_release_z', -199.0)
        yield from self.wait_for(lambda:self.f('player_z') < release_z,5)
        self.checkpoint('far end platform approach',('AC',))

    def ride_lift(self):
        yield from self.wait_for(lambda: self.f("player_y") > 1.0, 20)

    def descend_james(self):
        yield from self.steer((-22.5,-196.3),2.3,jump=True)
        self.checkpoint('TOJAMES raised passage')
        yield from self.hold(.2)
        yield from self.steer((-22.5,-190.0),2.8)
        self.checkpoint('JAMES entry')
        yield from self.steer((-22.5,-175.0),4.5)
        self.checkpoint('JAMES upper descent')
        yield from self.steer((-22.5,-150.0),7)
        self.checkpoint('JAMES lower descent')

control = TempleSideLoop().control
