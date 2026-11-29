"""Continue the native route using observed portable moving-platform phases."""
import math
from fixtures.cat_caves_n64 import CatCavesN64
from fixtures.cat_caves_complete import CatCavesComplete
from fixtures.dragonfly_drain import DragonflyDrain
from fixtures.cat_caves import CatCaves
from verify_native_feedback import Frame


class CatCavesN64Complete(CatCavesN64, CatCavesComplete):
    def __init__(self):
        self.recovered_checkpoint = False
        self.wind_key_earned = False
        self.recovered_stal = False
        super().__init__()

    def control(self, frame):
        row = frame.campaign
        if row and row['room'] == 'BALLY' and row['locomotion'] == '4':
            # The portable observer uses 4 for both rope orientations; the
            # native route expects horizontal rope mode 5. Copy telemetry only.
            row = dict(row)
            row['locomotion'] = '5'
            frame = Frame(frame.sequence, frame.tick, row, frame.entities)
        if (row and self.start_lives is not None and
                0 < int(row['lives']) < self.start_lives and row['room'] == 'STALFALZ' and
                self.wind_key_earned and not self.recovered_stal and
                any(e.get('enabled', e['active']) == '0'
                    for e in frame.entities.get('PREVENT', ()))):
            self.frame = frame
            self.start_lives = int(row['lives'])
            self.may_respawn = False
            self.heading_offset = 0
            self.recovered_stal = True
            self.plan = self.resume_stal_checkpoint()
            self.checkpoint('ordinary earned STALFALZ recovery with wind key retained')
        if (row and self.start_lives is not None and
                int(row['lives']) < self.start_lives and row['room'] == 'CPPUSHZ' and
                not self.may_respawn and not self.recovered_checkpoint):
            opened = any(e.get('enabled', e['active']) == '0'
                         for e in frame.entities.get('PREVENT', ()))
            if opened:
                self.frame = frame
                self.start_lives = int(row['lives'])
                self.recovered_checkpoint = True
                self.plan = self.resume_second_checkpoint()
                self.checkpoint('ordinary earned CPPUSHZ respawn with hatch retained')
        return super().control(frame)

    def wind_key(self):
        yield from super().wind_key()
        self.wind_key_earned = True

    def resume_stal_checkpoint(self):
        yield from self.hold(.8)
        # Finish the pursuing Tony before returning over his landing later.
        yield from CatCaves.fight(self, 'STTONY', self.f('score') + 1, 64)
        yield from self.point(72.0, 245.35)
        yield from self.point(68.4, 245.33)
        for step in (self.enter_pushz, self.third_key, self.leave_pushz,
                     self.return_wind_channel, self.return_to_main_door,
                     self.install_keys, self.cross_main_door,
                     self.drop_balloon_room, self.launch_balloon):
            yield from step()
        yield from self.hold(3)
        yield from self.high_balloon()
        yield from self.far_balloon()
        yield from self.fight_boss()

    def resume_second_checkpoint(self):
        # Resume ordinary controls after the game itself restores this checkpoint.
        for step in (self.swim_pipe, self.wind_key, self.leave_key_shelf, self.cross_cart,
                     self.board_south_wind, self.climb_wind_platforms,
                     self.revisit_stalactites, self.enter_pushz, self.third_key,
                     self.leave_pushz, self.return_wind_channel, self.return_to_main_door,
                     self.install_keys, self.cross_main_door, self.drop_balloon_room,
                     self.launch_balloon):
            yield from step()
        yield from self.hold(3)
        yield from self.high_balloon()
        yield from self.far_balloon()
        yield from self.fight_boss()

    def point(self, x, z, *args, **kwargs):
        if (x, z) == (86.78, 347.72):
            # Stop west of the lower rope's capture cylinder before jumping.
            yield from self.air_point(87.10, 347.69, duration=.9, jump_hold=0)
            yield from self.hold(.1)
            self.checkpoint('aligned with lower rope capture cylinder')
        else:
            yield from super().point(x, z, *args, **kwargs)

    def fight_limits(self, name):
        if name == 'STTONY':
            return 1.35, 1.05, 1.65
        return (1.8, 1.5, 2.1) if name in ('CPKING', 'PZKING') else super().fight_limits(name)

    def fight_second_keyholder(self):
        for keys in CatCaves.fight(self, 'CPKING', self.f('score') + 2500, 64):
            if self.f('player_z') < 346.3:
                keys = next(self.air_point(55.4, 348.0, duration=.01,
                            jump_hold=.02 if self.t % .8 < .3 else 0))
            yield keys

    def fight_third_keyholder(self):
        yield from CatCaves.fight(self, 'PZKING', self.f('score') + 2500, 64)

    def leave_pushz(self):
        yield from self.air_point(-12, 235.75, duration=1.3, jump_hold=.45)
        yield from super().leave_pushz()

    def bally_jump_riser(self, x, nominal_y):
        self.phase = f'wait for riser at x={x}, nominal y={nominal_y}'
        prior = self.bally_riser(x, nominal_y)
        deadline = self.t + 7
        while self.t < deadline:
            height = self.bally_riser(x, nominal_y)
            if height < nominal_y - 1.85 and height < prior:
                break
            prior = height
            yield ()
        else:
            raise ValueError('missed riser phase')
        yield from self.air_point(x, 326.84, duration=1.08, jump_hold=.74, heading=math.pi/2)
        # A fixed native delay can observe the portable jump while still
        # airborne. Retain the geometric gate and observe an actual landing.
        deadline = self.t + 1.5
        settled = 0
        while self.t < deadline:
            landed = (abs(self.f('player_y') - self.bally_riser(x, nominal_y) - .646) < .35
                      and abs(self.f('player_x') - x) < 1.1)
            settled = settled + 1 if landed else 0
            if settled >= 3:
                self.checkpoint(f'observed landing on BALLY riser nominal y={nominal_y}')
                return
            yield from self.air_point(x, 326.84, duration=.01, jump_hold=0, heading=math.pi/2)
        raise ValueError('missed BALLY riser after observed landing window')

    def bally_jump_slider(self, x, nominal_y):
        self.phase = f'wait for returning slider x={x}'
        prior = self.bally_slider(x, nominal_y)
        deadline = self.t + 7
        while self.t < deadline:
            z = self.bally_slider(x, nominal_y)
            if z < 315.1 and z < prior:
                break
            prior = z
            yield ()
        else:
            raise ValueError('missed returning slider phase')
        # The north wall prevents chasing this slider through its cycle.
        # Time the observed return and retain the landing point south of it.
        yield from self.air_point(x, 316.44, duration=1.15, jump_hold=.83, heading=math.pi/2)
        deadline = self.t + 1.5
        settled = 0
        while self.t < deadline:
            landed = (abs(self.f('player_y') - nominal_y - .646) < .36
                      and abs(self.f('player_x') - x) < 1.1)
            settled = settled + 1 if landed else 0
            if settled >= 3:
                self.checkpoint(f'observed returning slider landing x={x}')
                return
            yield from self.air_point(x, 316.44, duration=.01, jump_hold=0, heading=math.pi/2)
        raise ValueError('missed returning slider landing')

    def take_exit(self):
        yield from super().take_exit()
        # ENDIT's authored completion box starts below the native fixture's
        # room-entry observation. Let the ordinary fall trigger it explicitly.
        self.phase = 'wait for authored Cat Caves completion'
        yield from self.wait_for(lambda: self.row['state'] == '4', 6)
        self.checkpoint('authored Cat Caves completion', ('ENDIT',))

    def wind_alignment_step(self):
        # Retain the observed deck offset while the moving platforms align.
        yield from self.air_point(128.12, self.wind_platform(39.239)[1] + 1.30,
                                  duration=.025, jump_hold=0)

    def leave_west_wind_platform(self):
        yield from self.air_point(108.1, 288.7, duration=1.85, jump_hold=.8)
        yield from self.hold(.2)
        self.checkpoint('controlled west wind exit jump')

    def wait_for(self, predicate, seconds, *keys):
        phase = self.phase
        if self.recovered_checkpoint and phase == 'swim through CPPIPEZ':
            # This respawn enters the pool south of the first approach. Align
            # with the pipe, then keep enough upward pitch to clear its lip.
            if self.f('player_z') > 346:
                yield from self.aim(0)
                self.phase = 'align recovered pipe entrance with east corridor'
                yield from super().wait_for(lambda: self.f('player_z') < 345.5, 8, 'ctrl')
                yield from self.aim(math.pi / 2)
                self.phase = phase
            yield from DragonflyDrain.pitch_to(self, .16, 1.0)
        phases = {
            'wait for the first turtle near the shelf', 'ride the first turtle',
            'second turtle approaching the third', 'third turtle approaching the fourth',
            'fourth turtle approaching the final turtle',
        }
        if phase not in phases:
            yield from super().wait_for(predicate, seconds, *keys)
            return

        yield from self.wait_for_turtle(phase, *keys)

    def wait_for_turtle(self, phase, *keys):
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
