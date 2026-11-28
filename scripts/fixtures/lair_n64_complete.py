"""Run the native Lair route with the portable horizontal-rope telemetry."""
from dataclasses import replace

from fixtures.lair_complete import LairComplete

class LairPortable(LairComplete):
    def fight_guard(self, enemy, xmin, xmax, zmin, zmax):
        if enemy != "TIC1":
            yield from super().fight_guard(enemy, xmin, xmax, zmin, zmax)
            return
        # The exit is open from the last tile. Keep the player's footing
        # while striking the guard on the way to the north door.
        yield from self.hold(.12, "shift")

    def go(self, tx, tz, seconds, tol=.26, jump=False, settle=.29):
        if self.room == "ROPPILT" and self.row["locomotion"] == "5" and jump:
            # Stop sliding north, then pump east before jumping onto the ledge.
            yield from self.hold(.25)
            yield from self.wait_for(lambda: self.f("vx") > 1.4 and self.f("vy") > .4, 5, "up")
        yield from super().go(tx, tz, seconds, tol, jump, settle)


route = LairPortable()


def control(frame):
    # The legacy portable telemetry uses mode 4 for both rope types. The
    # native fixture distinguishes vertical (4) and horizontal (5) attachment.
    if frame.campaign and frame.campaign["rope_horizontal"] == "1":
        frame = replace(frame, campaign={**frame.campaign, "locomotion": "5"})
    return route.control(frame)
