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
