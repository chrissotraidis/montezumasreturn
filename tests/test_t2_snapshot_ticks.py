"""Synthetic semantic snapshot selection; fixed tick values are insufficient."""
import csv
from pathlib import Path
import tempfile
import unittest

from n64.tools.t2_host_restore import mixed_ticks, audit_result


class T2SnapshotTicksTests(unittest.TestCase):
    def fixture(self, root, health):
        campaign, entities = root / 'campaign.csv', root / 'entities.csv'
        with campaign.open('w') as stream:
            writer = csv.writer(stream); writer.writerow(['tick', 'room'])
            for tick in range(1, 6): writer.writerow([tick, 'OTHER' if tick == 1 else 'SKBROOM'])
        with entities.open('w') as stream:
            writer = csv.writer(stream); writer.writerow(['tick', 'id', 'health'])
            for tick, values in health.items():
                for index, value in enumerate(values): writer.writerow([tick, f'SKB{index}', value])
        return campaign, entities

    def test_requires_mixed_state_inside_boss_room(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.fixture(Path(directory), {1: [0, 1, 1], 2: [1, 1, 1],
                                  3: [0, 0, 0], 4: [0, 1, 1], 5: [0, 0, 1]})
            self.assertEqual(mixed_ticks(*paths), [4, 5])

    def test_incomplete_or_nonfinite_health_cannot_select_a_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            paths = self.fixture(Path(directory), {2: [0, 1]})
            self.assertEqual(mixed_ticks(*paths), [])
            paths = self.fixture(Path(directory), {2: [0, float('nan'), 1]})
            with self.assertRaisesRegex(ValueError, 'nonfinite'):
                mixed_ticks(*paths)

    def test_entity_changes_fail_even_when_player_rows_and_inputs_match(self):
        with tempfile.TemporaryDirectory() as directory:
            base=Path(directory); audit=base/'audit'; audit.mkdir()
            self.fixture(base, {4: [0, 1, 1]}); self.fixture(audit, {4: [0, .5, 1]})
            for folder in (base, audit):
                (folder/'host.csv').write_bytes((folder/'campaign.csv').read_bytes())
                (folder/'host-entities.csv').write_bytes((folder/'entities.csv').read_bytes())
                (folder/'temple.bin').write_bytes(b'synthetic identical inputs')
            (audit/'host.log').write_text('MR64 snapshot restored tick=4 bytes=32\n')
            with self.assertRaisesRegex(ValueError, 'changed the route'):
                audit_result(base, audit, 4, [4])
