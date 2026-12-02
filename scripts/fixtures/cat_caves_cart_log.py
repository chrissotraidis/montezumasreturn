"""Probe: log the CHURLZ flingy cart against Max during one southbound ride."""

from fixtures.cat_caves_bunch_coins import CatCavesBunchCoins, ENTITY_NAMES as BASE

ENTITY_NAMES = BASE + ("CHURLERS", "CHURLER2", "CHROCK1", "CHROCK2")


class CatCavesCartLog(CatCavesBunchCoins):
    logging = False

    def cross_cart(self):
        self.logging = True
        yield from super().cross_cart()
        self.logging = False

    def control(self, frame):
        keys = super().control(frame)
        if self.logging and self.room == "CHURLZ" and frame.tick % 4 == 0:
            parts = []
            for name in ("CHURLERS", "CHURLER2"):
                for e in frame.entities.get(name, ()):
                    parts.append(f"{name}=({e['x']},{e['y']},{e['z']} a={e['active']})")
            if parts:
                p = frame.entities["PLAYER"][0]
                self.checkpoint(f"CARTLOG tick={frame.tick} max=({p['x']},{p['y']},{p['z']}) vz={p['vz']} " + " ".join(parts))
        return keys


control = CatCavesCartLog().control

