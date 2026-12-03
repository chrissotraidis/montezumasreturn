"""Roll the fallen head along the outside walkway onto John's statue."""
import math


class JohnWall:
    def guide_head(self, target_x, target_z, attempts):
        for _ in range(attempts):
            hx, _, hz = self.head()
            dx, dz = target_x - hx, target_z - hz
            distance = math.hypot(dx, dz)
            if distance < .28:
                return
            dx, dz = dx / distance, dz / distance
            x, _, z, _ = self.xyzh()
            ux, uz = x - hx, z - hz
            gap = max(.01, math.hypot(ux, uz))
            ux, uz = ux / gap, uz / gap
            if -ux * dx - uz * dz < .94:
                # Circle behind the head before walking into it.
                angle = math.atan2(uz, ux)
                turn = (math.atan2(-dz, -dx) - angle + math.pi) % math.tau - math.pi
                angle += max(-.55, min(.55, turn))
                x, z = hx + 1.12 * math.cos(angle), hz + 1.12 * math.sin(angle)
            else:
                x, z = hx + dx * .45, hz + dz * .45
            yield from self.air_point(x, z, .19, jump_hold=0)

    def open_john_wall(self):
        hx, _, _ = self.head()
        yield from self.air_point(hx + 1.40, 283.72, 1.6, jump_hold=0)
        yield from self.air_point(hx + 1.21, 285.42, 1.25, jump_hold=0)
        # Push west along the north wall. Use the weapon-hall doorway to
        # reach the outside of the head as it rolls around the northwest bevel.
        for x, z in ((116.30, 285.40), (115.98, 282.4), (115.98, 279.00),
                     (113.70, 278.25), (113.70, 281.70), (114.48, 281.10), (115.83, 279.98)):
            for _ in range(16):
                yield from self.air_point(x, z, .5, jump_hold=0)
        for x, z, attempts in ((116.45, 278.85, 80), (116.40, 274.80, 120), (117.70, 273.08, 90)):
            yield from self.guide_head(x, z, attempts)
        # The southwest bevel redirects the head east. The statue has a
        # west-facing slope that carries the head into its trigger.
        for x, z, steps in ((117.55, 273.03, 12), (126.97, 273.04, 34), (126.97, 272.96, 9)):
            for _ in range(steps):
                yield from self.air_point(x, z, .25, jump_hold=0)
        before = int(self.row["treasure"])
        for x, z in ((127.4, 274.7), (129.71, 274.73), (129.71, 272.73), (129.71, 270.73), (129.71, 268.73)):
            yield from self.air_point(x, z, 2, jump_hold=0)
        if int(self.row["treasure"]) != before + 4:
            raise ValueError("missed a gem behind John's Wall")
