"""Continue the native route using observed portable moving-platform phases."""
import math
from fixtures.cat_caves_n64 import CatCavesN64
from fixtures.cat_caves_complete import CatCavesComplete


class CatCavesN64Complete(CatCavesN64, CatCavesComplete):
    def wait_for(self, predicate, seconds, *keys):
        phase = self.phase
        phases = {
            'wait for the first turtle near the shelf', 'ride the first turtle',
            'second turtle approaching the third', 'third turtle approaching the fourth',
            'fourth turtle approaching the final turtle',
        }
        if phase not in phases:
            yield from super().wait_for(predicate, seconds, *keys)
            return

        # Active-room clocks differ after the portable approach. These are the
        # authored platforms' observed poses at ordinary boarding opportunities.
        def arriving():
            x, _, z, _ = self.xyzh()
            for rows in self.frame.entities.values():
                for e in rows:
                    if e.get('home_room') != 'TURTLE':
                        continue
                    bx, by, bz = (float(e[k]) for k in ('x', 'y', 'z'))
                    distance = math.hypot(bx-x, bz-z)
                    if phase == 'wait for the first turtle near the shelf':
                        if 26 < by < 27 and 282 < bz < 284 and 44.3 < bx < 44.8:
                            return True
                    elif phase == 'ride the first turtle':
                        if 26.7 < by < 26.8 and 289 < bz < 304 and x > 44.5 and distance < 4.9:
                            return True
                    elif phase == 'second turtle approaching the third':
                        if 26.7 < by < 26.8 and 306 < bz < 319 and x > 42 and distance < 5.3:
                            return True
                    elif phase == 'third turtle approaching the fourth':
                        if z > 312.8 and 26.7 < by < 26.8 and 308 < bz < 321 and bx < 46 and bx > x+1.5 and distance < 4.6:
                            return True
                    elif z > 320.25 and 26.3 < by < 26.4 and 325 < bz < 326 and 39.7 < bx < 40.1:
                        return True
            return False

        yield from super().wait_for(arriving, 20 if phase == 'wait for the first turtle near the shelf' else 30, *keys)


control = CatCavesN64Complete().control
