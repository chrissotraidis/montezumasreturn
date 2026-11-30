"""Clear normal Lair with first-person strikes and landing damage enabled."""
from fixtures.lair_n64_landings import ENTITY_FRAMES, ENTITY_NAMES, LairLandings


class LairOpeningLandings(LairLandings):
    glance_until = 0

    def face_fuse_guard(self):
        # Face the approaching guard from the shaft entrance. Backing away
        # from him beside the west ledge drops Max below striking height.
        yield from self.go(-43.44, 35.8, 2, .22)
        yield from self.aim(3.14)

    def north_transfer(self):
        # Release on the rising part of the swing while close to the next rope.
        return (151.73 < self.f("player_z") < 151.78 and 39.12 < self.f("player_y") < 39.20
                and self.player_velocity("y") > .8)

    def control(self, frame):
        keys = super().control(frame)
        if keys is None:
            return None
        if self.room == "STBHAL2T" and "shift" in keys:
            self.glance_until = self.t + .8
        if self.t < self.glance_until:
            # The first-person player checks the glance angle before striking.
            pitch = self.f("pitch")
            keys = [key for key in keys if key not in ("pagedown", "pageup")
                    and (key != "shift" or pitch >= 0)]
            if pitch < .08:
                keys.append("pageup")
        return keys


control = LairOpeningLandings().control
