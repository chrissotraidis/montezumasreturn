"""Play the normal retail Aztec Circus from FIVEJUMP to BFLY.

Use verify_native_feedback.py with --guest-args='-wflingy.wpr flingy',
--clock-step 8, --entity-ids='PLAYER,FBZONE*,DOWNBUTT,FJDOOR', and
MONTE_ENTITY_ANONYMOUS_ROOM=BOINGRM,HEADER,FLING,BIGSWING.
The original recording supplies key timings at selected obstacles. The
controller corrects these using live feedback and sends ordinary host keys.
"""

import bisect
import math
import struct

from audit_replay import FIXED, inspect
from fixtures.temple_waterway import Temple
from inventory_inputs import EXTRACTION


SCANS = {0xc8: "up", 0xd0: "down", 0xcb: "left", 0xcd: "right", 0x1d: "ctrl",
         0x2a: "shift", 0x39: "space", 0x2c: "z", 0x2d: "x",
         0xc9: "pageup", 0xd1: "pagedown"}


def recorded_keys(path):
    """Read original WM13 key transitions, indexed by recorded stage time."""
    inspect(path)
    data = path.read_bytes()
    offset, clock = 4, 0.0
    held, times, states = set(), [0.0], [()]
    while offset < len(data):
        tag = data[offset:offset + 2]
        if tag == b"UK":
            count, = struct.unpack_from("<I", data, offset + 2)
            offset += 6
            for _ in range(count):
                down, scan, _ = struct.unpack_from("<BBI", data, offset)
                offset += 6
                if scan in SCANS:
                    (held.add if down else held.discard)(SCANS[scan])
            continue
        if tag == b"EF":
            dt, = struct.unpack_from("<f", data, offset + 6)
            clock += dt
            keys = tuple(sorted(held))
            if keys != states[-1]:
                times.append(clock)
                states.append(keys)
        offset += FIXED[tag]
    return times, states


class AztecCircus(Temple):
    def __init__(self):
        super().__init__()
        self.start_lives = None
        self.times = self.states = None

    def control(self, frame):
        if not frame.campaign or frame.campaign["level"] != "flingy" or "PLAYER" not in frame.entities:
            return ()
        self.frame = frame
        if self.row["replay"] != "0" or self.row["level_mode"] != "0":
            raise ValueError("expected the original normal map with live input")
        lives = int(self.row["lives"])
        if self.start_lives is None:
            self.start_lives = lives
        elif lives < self.start_lives:
            self.checkpoint("lost a life during " + self.phase)
            raise ValueError("Aztec Circus route lost a life")
        return next(self.plan, None)

    def active(self, name):
        rows = self.frame.entities.get(name, ())
        if not rows:
            raise ValueError(f"include {name} in --entity-ids")
        return any(row["active"] == "1" for row in rows)

    def hint(self, offset=0):
        return self.states[bisect.bisect_right(self.times, self.t - offset) - 1]

    def steering(self, tx, tz, *, jump=False, maximum=3.85, feed=(0, 0)):
        x, _, z, yaw = self.xyzh()
        player = self.frame.entities["PLAYER"][0]
        vx, vz = float(player["vx"]), float(player["vz"])
        dx, dz = (tx - x) * 5.5 + feed[0], (tz - z) * 5.5 + feed[1]
        speed = math.hypot(dx, dz)
        if speed > maximum:
            dx, dz = dx * maximum / speed, dz * maximum / speed
        dx, dz = dx - vx, dz - vz
        forward = dx * math.sin(yaw) - dz * math.cos(yaw)
        right = dx * math.cos(yaw) + dz * math.sin(yaw)
        keys = []
        if abs(forward) > .23:
            keys.append("up" if forward > 0 else "down")
        if abs(right) > .23:
            keys.append("x" if right > 0 else "z")
        if jump:
            keys.append("ctrl")
        return keys

    def drive(self, tx, tz, seconds, *, jump=False, maximum=3.85):
        end = self.t + seconds
        while self.t < end:
            yield self.steering(tx, tz, jump=jump, maximum=maximum)

    def ledge(self, tx, tz, *, jump=False, seconds=1.35):
        prior_y = self.f("player_y")
        if jump:
            yield from self.drive(tx, tz, .16, jump=True)
            seconds -= .16
        yield from self.drive(tx, tz, seconds)
        x, y, z, _ = self.xyzh()
        self.checkpoint("stone platform landing")
        if y < prior_y - .4 or math.hypot(tx - x, tz - z) > .68:
            raise ValueError(f"missed stone platform at {(tx, tz)}")

    def open_four_pads(self):
        self.times, self.states = recorded_keys(EXTRACTION / "DATA" / "flingy.rec")
        self.phase = "first two timed pads"
        while self.t < 13.40:
            yield self.hint()
        if self.active("FBZONE1") or self.active("FBZONE2"):
            raise ValueError("north timed pads did not activate")

        # At the native cadence the original jump comes up short of the
        # southeast pad's raised rim. Jump from the corner floor again.
        yield from self.wait_for(lambda: self.t >= 13.55, .3, "up")
        yield from self.wait_for(lambda: self.f("player_x") >= 7.85, 2, "up", "ctrl")
        yield from self.wait_for(lambda: self.f("yaw") <= 1.20, 1, "left")
        offset = self.t - 13.6
        self.phase = "last two timed pads"
        deadline = self.t + 22
        all_pressed = False
        while self.room != "CIRFLIN2" and self.t < deadline:
            if self.room == "FIVEJUMP" and not all_pressed:
                all_pressed = all(not self.active(f"FBZONE{i}") for i in range(1, 5))
                if all_pressed:
                    self.checkpoint("all four original timed pads active")
            yield self.hint(offset)
        if not all_pressed or self.room != "CIRFLIN2":
            raise ValueError("timed opening did not reach the circular flinger room")
        self.checkpoint("opened the four-pad gate and crossed the rotating can")

    def circular_steps(self):
        self.phase = "circular flinger stepping stones"
        yield from self.drive(8.75, -42.05, 1.45)
        yield from self.ledge(11.17, -40.47, jump=True)
        yield from self.drive(11.74, -40.68, .55)
        yield from self.ledge(15.23, -41.02, jump=True, seconds=1.80)
        yield from self.drive(15.85, -40.88, .55)
        yield from self.ledge(18.78, -38.37, jump=True)
        # The original flipper sweeps the fourth stone. Let its arm pass
        # before leaving the third, then stay near the fourth's inner edge.
        yield from self.hold(.61)
        yield from self.drive(18.62, -37.55, .68)
        yield from self.ledge(17.09, -34.62, jump=True, seconds=1.1)
        yield from self.drive(16.89, -33.98, .68)
        yield from self.hold(.55)
        yield from self.ledge(13.55, -32.35, jump=True)
        self.checkpoint("reached the flinger chute approach", ("CIRFLIN2",))

        # The chute's angled bumper throws Max east onto the slope.
        self.phase = "angled circular flinger bumper"
        yield from self.drive(13.15, -27.72, 1.44)
        yield from self.aim(math.pi / 2)
        yield from self.wait_for(lambda: self.f("player_x") > 29.5, 4)
        self.checkpoint("original circular flinger launched Max")
        yield from self.wait_for(lambda: self.room == "CFHOOK", 3, "up")
        self.checkpoint("left the circular flinger room", ("CFHOOK",))

    def basket(self):
        for row in self.frame.entities.get("", ()):
            if row["home_room"] == "BOINGRM" and row["x"]:
                x, y, z = (float(row[k]) for k in ("x", "y", "z"))
                if abs(z + 10.2634) < .01 and x < 23:
                    return x, y, z
        raise ValueError("include BOINGRM in MONTE_ENTITY_ANONYMOUS_ROOM")

    def wait_for_basket(self):
        yield from self.wait_for(lambda: self.t >= 106.88, 43)

    def bounce_room(self):
        self.phase = "north approach to the bounce room"
        yield from self.drive(40.9, -27.7, 1.65)
        yield from self.drive(41.92, -25.75, 1.0)
        yield from self.drive(41.92, -20.5, 1.85)
        self.checkpoint("entered the bounce room", ("BOINGRM",))
        yield from self.drive(42.68, -6.67, 4.3)
        self.checkpoint("bounce room south rim")
        yield from self.drive(32.2, -6.63, 3.4)
        self.checkpoint("bounce room first gap")
        yield from self.ledge(28.6, -6.63, jump=True, seconds=1.3)
        yield from self.drive(21.72, -6.63, 2.25)
        self.checkpoint("bounce room central rim")

        self.phase = "westbound bouncing basket"
        # The basket swings across the room at a quarter of its vertical
        # cadence. Its next low point while moving west is near 110 s;
        # drop from the center rim about 2.7 s before it turns upward.
        yield from self.wait_for_basket()
        yield from self.drive(16.85, -9.78, 2.24)
        self.checkpoint("approached the basket's open side")
        deadline = self.t + 12
        while self.f("player_y") < -5.15 and self.t < deadline:
            bx, by, bz = self.basket()
            yield self.steering(bx + (.55 if by < -8 else .13), bz + .87, maximum=2.45)
        if self.f("player_y") < -5.6:
            raise ValueError("basket did not carry Max to the west ledge")
        self.checkpoint("original basket carried Max to the west side")
        yield from self.drive(8.2, -10.40, 1.25, jump=True)
        yield from self.drive(8.2, -7.17, 1.3)
        self.checkpoint("bounce room west ledge", ("BOINGRM",))
        if self.f("player_y") < -4.5:
            raise ValueError("missed bounce room west ledge")
        yield from self.drive(-.2, -7.18, 2.7)
        yield from self.drive(-.18, -3.65, 1.35)
        self.checkpoint("entered the horizontal rope room", ("HEADER",))

    def header_board(self, kind):
        boards = {"low": -3.9235, "middle": -2.8234, "high": -1.7234}
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "HEADER" or not row["x"]:
                continue
            x, y, z = (float(row[k]) for k in ("x", "y", "z"))
            if kind == "lift" and abs(z + 2.0641) < .1:
                return x, y, z
            if kind != "lift" and abs(z) < .02 and abs(y - boards[kind]) < .02:
                return x, y, z
        raise ValueError(f"missing the original HEADER {kind}; include HEADER in MONTE_ENTITY_ANONYMOUS_ROOM")

    def board_crosses(self, kind, threshold, *, rising=False):
        previous = self.header_board(kind)[0]
        deadline = self.t + 8
        direction = 1 if rising else -1
        while self.t < deadline:
            x = self.header_board(kind)[0]
            if (x - threshold) * direction >= 0 > (previous - threshold) * direction:
                return
            previous = x
            yield ()
        raise ValueError(f"HEADER {kind} did not cross its expected X")

    def climb_header(self):
        yield from self.drive(-.15, -2.02, .78)
        yield from self.drive(-3.37, .30, 1.6)
        yield from self.aim(math.pi / 2)
        self.phase = "Header lower sliding board"
        yield from self.board_crosses("low", 4.6)
        yield from self.drive(-2.05, .065, .42, jump=True)
        yield from self.drive(-2.12, .065, .55)
        self.checkpoint("first sliding board")
        if self.f("player_y") < -3.05:
            raise ValueError("did not board the lowest Header slider")

        self.phase = "Header middle sliding board"
        yield from self.board_crosses("low", 2.8, rising=True)
        yield from self.drive(.75, .065, .50, jump=True)
        yield from self.drive(.12, .065, .78)
        self.checkpoint("second sliding board")
        if self.f("player_y") < -1.97:
            raise ValueError("did not board the middle Header slider")

        self.phase = "Header upper sliding board"
        yield from self.board_crosses("middle", 1.62)
        yield from self.drive(-.23, .065, .43, jump=True)
        yield from self.drive(-1.36, .065, .68)
        self.checkpoint("third sliding board")
        if self.f("player_y") < -.92:
            raise ValueError("did not board the upper Header slider")

        self.phase = "Header diagonal lift"
        yield from self.wait_for(lambda: self.header_board("high")[0] < 2.4 and
                                self.header_board("lift")[0] < -2.75, 8)
        yield from self.drive(-2.56, -.59, .60)
        yield from self.drive(-2.50, -2.57, .24, jump=True)
        yield from self.drive(-2.48, -2.55, .58)
        self.checkpoint("diagonal lift boarding")
        deadline = self.t + 9
        prior_x, prior_t = self.header_board("lift")[0], self.t
        while self.f("player_y") < 6.0 and self.t < deadline:
            x, _, z = self.header_board("lift")
            speed = (x - prior_x) / max(.016, self.t - prior_t)
            prior_x, prior_t = x, self.t
            yield self.steering(x + .12, z - .24, maximum=4.4, feed=(speed, 0))
        if self.f("player_y") < 6:
            raise ValueError("diagonal lift did not reach the high shelf")
        yield from self.drive(4.74, -.36, .28, jump=True)
        yield from self.drive(4.74, -.36, .98)
        self.checkpoint("Header high shelf")
        if self.f("player_y") < 6.1:
            raise ValueError("missed the Header high shelf")

        self.phase = "Header horizontal rope"
        yield from self.aim(math.pi)
        yield from self.hold(.15, "up")
        yield from self.wait_for(lambda: self.row["locomotion"] == "5", 1.1, "up", "ctrl")
        self.checkpoint("grabbed the original horizontal rope")
        yield from self.aim(math.pi)
        yield from self.wait_for(lambda: self.f("player_x") < -.01, 3, "x")
        yield from self.hold(.30)
        yield from self.wait_for(lambda: self.f("player_z") > 2.23 and
                                self.f("player_y") > 6.55, 1.6, "up")
        yield from self.wait_for(lambda: self.row["locomotion"] != "5", .35, "up", "ctrl")
        yield from self.drive(-.16, 6.6, 1.5)
        self.checkpoint("left the horizontal rope room through the high portal", ("HALLA",))

    def fling_arm(self):
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "FLING" or not row["x"]:
                continue
            x, y, z = (float(row[k]) for k in ("x", "y", "z"))
            if abs(z - 13.8447) < .02 and 1.7 < y < 9.0:
                return x, y
        raise ValueError("include FLING in MONTE_ENTITY_ANONYMOUS_ROOM")

    def ride_long_rope(self):
        yield from self.wait_for(lambda: self.f("player_x") > 21, 7.5, "up")

    def cross_fling(self):
        yield from self.drive(-.14, 7.02, .5)
        yield from self.drive(5.55, 7.05, 1.9)
        yield from self.drive(5.55, 10.62, 1.5)
        yield from self.drive(6.32, 11.235, .72)
        yield from self.aim(3.13)
        self.checkpoint("lower Fling arm approach", ("FLING",))
        self.phase = "timing the Fling arm"
        deadline = self.t + 6
        previous = self.fling_arm()[0]
        while self.t < deadline:
            x, y = self.fling_arm()
            if x >= 4.91 > previous and y < 2.08:
                break
            previous = x
            yield ()
        else:
            raise ValueError("Fling arm did not reach its low approach phase")
        offset = self.t - 203.53
        self.phase = "grabbing the high Fling rope"
        deadline = self.t + 3.2
        while self.row["locomotion"] != "5" and self.t < deadline:
            yield self.hint(offset)
        if self.row["locomotion"] != "5":
            raise ValueError("did not grab the high Fling rope")
        self.checkpoint("original Fling arm launched Max to the long rope")
        yield from self.ride_long_rope()
        yield from self.wait_for(lambda: self.row["locomotion"] != "5", .45, "up", "ctrl")
        yield from self.hold(.25)
        yield from self.drive(21.76, 13.87, .93)
        yield from self.drive(24.3, 14.32, 2.2)
        yield from self.drive(27.37, 17.07, 1.8)
        yield from self.drive(31.25, 17.07, 1.35, jump=True)
        self.checkpoint("reached the route to the west key", ("DROPHALL",))

    def first_swing(self):
        for row in self.frame.entities.get("", ()):
            if row["home_room"] != "BIGSWING" or not row["x"]:
                continue
            x, y, z = (float(row[k]) for k in ("x", "y", "z"))
            if abs(x - 33.564) < .03 and 24.8 < z < 30.8:
                return y, z
        raise ValueError("include BIGSWING in MONTE_ENTITY_ANONYMOUS_ROOM")

    def cross_swings(self):
        yield from self.drive(33.64, 17.08, 1.0)
        yield from self.drive(33.65, 18.01, .60)
        yield from self.aim(3.132)
        self.checkpoint("first swing drop approach", ("DROPHALL",))
        previous, _ = self.first_swing()
        deadline = self.t + 14
        while self.t < deadline:
            y, z = self.first_swing()
            if y >= 1.49 > previous and z < 25.5:
                break
            previous = y
            yield ()
        else:
            raise ValueError("first swing did not reach the pickup phase")
        offset = self.t - 215.79
        self.phase = "crossing the original moving arm swings"
        deadline = self.t + 26
        rooms = {"BIGSWING", "SWHALLA", "BFLY"}
        braked = False
        while self.t < deadline:
            if self.room in rooms:
                self.checkpoint("original launcher route through " + self.room)
                rooms.remove(self.room)
                if not rooms:
                    return
            if not braked and self.t - offset >= 226.9:
                # At the fixed cadence an uncorrected held Up overshoots
                # the second swing. Land on its near side and ride it.
                yield from self.drive(33.70, 40.42, .16, jump=True)
                yield from self.drive(33.70, 40.42, 1.06)
                self.checkpoint("landed on the second arm swing")
                braked = True
            yield self.hint(offset)
        raise ValueError("did not cross the original arm swings")

    def play(self):
        yield from self.open_four_pads()
        yield from self.circular_steps()
        yield from self.bounce_room()
        yield from self.climb_header()
        yield from self.cross_fling()
        yield from self.cross_swings()


control = AztecCircus().control
