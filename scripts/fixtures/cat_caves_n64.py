"""Ordinary portable Cat Caves first-key route, without state injection."""
import math
from fixtures.cat_caves import CatCaves


class CatCavesN64(CatCaves):
    def point(self,x,z,*args,**kwargs):
        if (x,z)==(90.98,248.11):
            # Turn while still supported, then approach the third step. Turning
            # after moving to the lip lets momentum carry Max off the second.
            px,_,pz,_=self.xyzh()
            yield from self.aim(math.atan2(87.82-px,pz-249.68))
            yield from self.hold(.3,'up')
        else:
            yield from super().point(x,z,*args,**kwargs)

    def fight_limits(self,name):
        return (1.8,1.5,2.1) if name=='RPKING' else super().fight_limits(name)


control=CatCavesN64().control
