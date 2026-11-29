"""An authored direct-level exit is distinct from a controller STOP packet."""
import csv
import importlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]


class NativeExitTests(unittest.TestCase):
    def module(self):
        with patch.object(sys,'path',[str(ROOT/'scripts'),*sys.path]):
            return importlib.import_module('verify_native_feedback')

    def write(self, directory, changes=None):
        row=dict(tick='42',level='t2',state='4',exit_flag='1',campaign_enabled='0',replay='0',lives='1',health='.9')
        row.update(changes or {})
        with (Path(directory)/'campaign.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=row.keys());writer.writeheader();writer.writerow(row)

    def test_reports_terminal_observation_without_a_feedback_sequence(self):
        with tempfile.TemporaryDirectory() as directory:
            self.write(directory)
            frame=self.module().authored_exit_frame(Path(directory),'T2')
            self.assertEqual(frame.tick,42)
            self.assertEqual(frame.sequence,0)
            self.assertEqual(frame.entities,{})
            self.assertEqual(frame.campaign['exit_flag'],'1')

    def test_incomplete_wrong_level_replay_campaign_and_nonlive_exits_rejected(self):
        cases=[{'state':'3'},{'exit_flag':'0'},{'level':'t1'},{'replay':'1'},
               {'campaign_enabled':'1'},{'health':'0'},{'health':'nan'},{'health':'inf'},
               {'lives':'0'},{'tick':'0'},{'tick':'bad'},{'health':''}]
        for changes in cases:
            with self.subTest(changes=changes),tempfile.TemporaryDirectory() as directory:
                self.write(directory,changes)
                self.assertIsNone(self.module().authored_exit_frame(Path(directory),'t2'))
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNone(self.module().authored_exit_frame(Path(directory),'t2'))

    def test_perfect_bonus_requires_full_collection_and_remaining_time(self):
        result = dict(level='bonus2', state='6', exit_flag='0', treasure='82',
                      treasure_total='82', timer='12.52')
        cases = ({}, {'treasure':'81'}, {'treasure':'0','treasure_total':'0'},
                 {'timer':'0'}, {'timer':'nan'}, {'lives':'0'}, {'state':'4'},
                 {'level':'bonus3'}, {'exit_flag':'1'}, {'replay':'1'})
        for changes in cases:
            with self.subTest(changes=changes), tempfile.TemporaryDirectory() as directory:
                self.write(directory, {**result, **changes})
                frame = self.module().authored_exit_frame(Path(directory), 'bonus2', perfect_bonus=True)
                self.assertEqual(frame is not None, not changes)

    def test_campaign_bonus_checks_mode_and_stage(self):
        result = dict(level='bonus3', state='6', exit_flag='0', treasure='58',
                      treasure_total='58', timer='1.03', campaign_enabled='1',
                      campaign_index='2', level_mode='2')
        for changes in ({}, {'campaign_index':'3'}, {'level_mode':'0'}, {'campaign_enabled':'0'}):
            with self.subTest(changes=changes), tempfile.TemporaryDirectory() as directory:
                self.write(directory, {**result, **changes})
                frame = self.module().authored_exit_frame(Path(directory), 'bonus3',
                                                          perfect_bonus=True, campaign_index=2)
                self.assertEqual(frame is not None, not changes)

    def test_timeout_requires_uncollected_treasure_and_zero_time(self):
        row = dict(level='bonus3', state='6', exit_flag='0', treasure='11',
                   treasure_total='58', timer='0', campaign_enabled='1', campaign_index='2', level_mode='2')
        for changes in ({}, {'timer':'1'}, {'timer':'nan'}, {'treasure':'58'}, {'treasure':'-1'}):
            with self.subTest(changes=changes), tempfile.TemporaryDirectory() as directory:
                self.write(directory, {**row, **changes})
                frame = self.module().authored_exit_frame(Path(directory), 'bonus3', bonus_timeout=True, campaign_index=2)
                self.assertEqual(frame is not None, not changes)
