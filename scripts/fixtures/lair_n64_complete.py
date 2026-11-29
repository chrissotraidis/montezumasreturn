"""Run the native Lair route with the portable horizontal-rope telemetry."""
from dataclasses import replace

from fixtures.lair_complete import LairComplete

# sim_feedback requests these named scene objects in addition to all actors.
ENTITY_FRAMES = True
ENTITY_NAMES = ("BASKBEAM", "BASKDOOR", "BASKPUSH", "BASKUPDO", "BASKZONE",
                "BEGIN2", "BOUNCEA", "BOUNCEB", "FRANCIS", "FUSEHOLD", "FUSEKILL",
                "FUSEY", "FUSEZ", "HOT", "HBOSSPARENT", "LAVABALLPARENT", "MINEFACT",
                "PENROPE", "REPE", "SCARROT", "SL1", "SL2", "SL3", "SL4", "SL5",
                "SL6", "SLBUTT", "SLID", "SURFDOOR", "TIC1", "TIC2", "UPPL1",
                "UPPL2", "UPPL3", "UPPL4", "UPPLATS")


class LairPortable(LairComplete):
    def control(self, frame):
        # The legacy portable telemetry uses mode 4 for both rope types. The
        # native fixture distinguishes vertical (4) and horizontal (5) attachment.
        if frame.campaign and frame.campaign["rope_horizontal"] == "1":
            frame = replace(frame, campaign={**frame.campaign, "locomotion": "5"})
        return super().control(frame)

    def fight_hot(self):
        start_score = self.f("score")
        returned = set()
        end = self.t + 160
        while self.t < end and self.f("score") < start_score + 5000:
            live = [r for r in self.frame.entities.get("LAVABALLPARENT", ())
                    if r["kind"] == "3" and r["enabled"] == "1"]
            mine = next((r for r in live if r["object"] not in returned), None)
            if mine:
                x, z = float(mine["x"]), float(mine["z"])
                if z > 128 and float(mine["vz"]) > 0:
                    returned.add(mine["object"])
                else:
                    # Meet the ball on the bridge, then keep driving it back
                    # toward the boss until it enters the explosion range.
                    target_x = max(-69.2, min(-67.3, x))
                    player_z = self.f("player_z")
                    line_up = abs(self.f("player_x") - target_x) > .17 and z > player_z + 1.6
                    target_z = player_z if line_up else min(128.4, z + 1.1)
                    yield self.steer(target_x, target_z)
                    continue
            yield self.steer(-68.42, 120.2)
        if self.f("score") != start_score + 5000:
            raise ValueError("returned mines did not earn the boss defeat award")
        room = "HBOSSX" if self.row["level"] == "unx" else "HBOSS"
        self.checkpoint("defeated the Lavalord with his own mines", (room,))

    def play(self):
        yield from super().play()
        yield from self.wait_for(lambda: self.row["state"] == "4", 2)
        self.checkpoint("completed normal Lair", ("UNDONE",))

    def spinning_bouncer_ready(self):
        # Both faces bounce. Jump while the pad tilts north so the upward
        # normal points south by the time the player lands on it.
        for row in self.frame.entities.get("", ()):
            if row["home_room"] == "ROBOINGT" and "m11" in row and abs(float(row["y"]) - 27.745) < .02:
                up, south = float(row["m11"]), float(row["m21"])
                return up * south < 0 and .60 < abs(south) < .66
        return False

    def exit_rope_release(self):
        return self.f("player_x") < -61.3 and self.f("player_y") > 45 and self.player_velocity("y") > .7

    def north_transfer(self):
        return (self.f("player_z") < 152.85 and self.player_velocity("z") < -2.8 and
                self.player_velocity("y") > 1)

    def south_release(self):
        return (self.f("player_z") > 138.15 and self.player_velocity("z") > 1.5 and
                self.player_velocity("y") > 1.5)

    def west_release(self):
        return (self.f("player_y") > 27.8 and self.player_velocity("x") < -3 and
                self.player_velocity("y") > .6)

    def return_to_powered_plate(self):
        yield from self.fight_guard("GBASK", -47, -38, 8, 14)
        yield from self.aim(1.57)
        yield from super().return_to_powered_plate()

    def weight_on_lowered_beam(self):
        # The ball can rest farther west on the tilted beam. Check the
        # surface under that particular landing, then cross the opened gate.
        x, y, z = self.weight()
        return -50.6 <= x <= -45.8 and 3 < z < 5.2 and abs(y - (12.99 + .20 * (x + 49.51))) < .25

    def settle_fallen_weight(self):
        yield from super().settle_fallen_weight()
        # Take the approach around the resting ball after it coasts downhill.
        yield from self.wait_for(lambda: all(abs(float(self.room_entity(
            "BASKPUSH", "BASKTETT")["v" + axis])) < .1 for axis in "xyz"), 4)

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
    return route.control(frame)
