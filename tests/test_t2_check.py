"""Synthetic full-level gates: mid-fight save, factory counts and authored exit."""
import csv
import importlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]


class T2CheckTests(unittest.TestCase):
    def fixture(self, directory):
        directory=Path(directory)
        host=directory/'host.log';rom=directory/'rom.log'
        host.write_text('MR64 snapshot restored tick=2 bytes=100\nMR64 factories produced=14 rejected=0\ncompleted the authored normal T2 exit\n')
        rom.write_text('MR64 skull snapshot tick=2 bytes=100 alive=2 dead=1\nMR64 factories produced=14 rejected=0\n')
        entities=directory/'host.csv';campaign=directory/'campaign.csv';actual=directory/'rom.csv'
        with entities.open('w',newline='') as f:
            writer=csv.writer(f);writer.writerow(('tick','id','health','y'))
            for tick in range(1,6):
                for index in range(3):
                    health=5 if tick<index+2 else -.3333 if index==0 else -1
                    writer.writerow((tick,f'SKB{index}',health,0))
                writer.writerow((tick,'SKDEND',0,2 if tick==5 else 0))
        with campaign.open('w',newline='') as f:
            writer=csv.writer(f);writer.writerow(('tick','room','state','player_y','lives','health'))
            for tick in range(1,6):
                writer.writerow((tick,'T2DOWN' if tick==5 else 'SKBROOM',4 if tick==5 else 3,-34.1 if tick==5 else 0,1,.1))
        with actual.open('w',newline='') as f:
            writer=csv.writer(f);writer.writerow(('tick','id','health'))
            writer.writerows([(1,'SKB0',5),(1,'SKB1',5),(1,'SKB2',5),
                              (2,'SKB0',-.333333),(2,'SKB1',5),(2,'SKB2',5),
                              (3,'SKB1',-1),(4,'SKB2',-1)])
        return host,rom,entities,campaign,actual

    def module(self):
        with patch.object(sys,'path',[str(ROOT/'n64/tools'),*sys.path]):
            return importlib.import_module('check_t2')

    def invoke(self, files):
        module=self.module()
        with patch.object(module,'conveyor',return_value={'passed':True}), \
             patch.object(module,'lifecycle',return_value={'passed':True}):
            return module.check(*files)

    def test_repeated_observations_and_printed_health_precision(self):
        with tempfile.TemporaryDirectory() as directory:
            report=self.invoke(self.fixture(directory))
            self.assertTrue(report['passed'])
            self.assertEqual(report['required_health_changes'],6)
            self.assertEqual(report['skull_health_observations'],8)
            self.assertTrue(report['actual_boss_restore'])
            self.assertTrue(report['host_boss_restore'])

    def test_missing_corrupt_and_misdated_evidence_rejected(self):
        cases=('no_snapshot','wrong_tick','empty_snapshot','no_host_restore','wrong_factory',
               'duplicate_factory','missing_health','wrong_repeated_health','duplicate_health','nonfinite_health','no_exit')
        for case in cases:
            with self.subTest(case=case),tempfile.TemporaryDirectory() as directory:
                files=self.fixture(directory);host,rom,entities,campaign,actual=files
                if case=='no_snapshot':rom.write_text(rom.read_text().split('\n',1)[1])
                elif case=='wrong_tick':rom.write_text(rom.read_text().replace('tick=2','tick=1'))
                elif case=='empty_snapshot':rom.write_text(rom.read_text().replace('bytes=100','bytes=0'))
                elif case=='no_host_restore':host.write_text(host.read_text().split('\n',1)[1])
                elif case=='wrong_factory':rom.write_text(rom.read_text().replace('produced=14','produced=13'))
                elif case=='duplicate_factory':rom.write_text(rom.read_text()+'MR64 factories produced=14 rejected=0\n')
                elif case=='missing_health':actual.write_text(actual.read_text().replace('3,SKB1,-1\n',''))
                elif case=='wrong_repeated_health':actual.write_text(actual.read_text().replace('2,SKB1,5\n','2,SKB1,4\n'))
                elif case=='duplicate_health':actual.write_text(actual.read_text()+'2,SKB1,5\n')
                elif case=='nonfinite_health':actual.write_text(actual.read_text().replace('2,SKB1,5\n','2,SKB1,nan\n'))
                elif case=='no_exit':campaign.write_text(campaign.read_text().replace('5,T2DOWN,4,','5,T2DOWN,3,'))
                if case in ('duplicate_health','nonfinite_health'):
                    with self.assertRaises(ValueError):self.invoke(files)
                else:self.assertFalse(self.invoke(files)['passed'])
