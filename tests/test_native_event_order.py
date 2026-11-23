"""Native event-order proof must reject missing and ambiguous evidence."""
import csv
from pathlib import Path
import tempfile
import unittest
from n64.tools.check_native_event_order import check


class NativeEventOrderTests(unittest.TestCase):
    def fixture(self,root):
        def write(name,header,rows):
            path=root/name
            with path.open('w',newline='') as stream:
                writer=csv.writer(stream);writer.writerow(header);writer.writerows(rows)
            return path
        campaign_rows=[[1,'START',0,3,3],[2,'BOSS',100,3,3],[3,'EXIT',600,2,4]]
        entities=[[1,'BOSS',2],[2,'BOSS',1],[3,'BOSS',0]]
        paths=[write(name,['tick','room','score','lives','state'],campaign_rows) for name in ('native.csv','rom.csv')]
        paths.extend(write(name,['tick','id','health'],entities) for name in ('native-hp.csv','rom-hp.csv'))
        return paths,write

    def test_exact_order_allows_different_tick_spacing(self):
        with tempfile.TemporaryDirectory() as directory:
            paths,write=self.fixture(Path(directory))
            paths[1]=write('different-ticks.csv',['tick','room','score','lives','state'],
                           [[0,'START',0,3,3],[5,'BOSS',100,3,3],[20,'EXIT',600,2,4]])
            result=check(*paths,['BOSS'])
            self.assertTrue(result['passed'])
            self.assertEqual(result['actual']['kills'],['BOSS'])

    def test_missing_observations_and_incomplete_finish_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            paths,write=self.fixture(Path(directory))
            paths[3]=write('missing.csv',['tick','id','health'],[])
            self.assertFalse(check(*paths,['BOSS'])['passed'])
            paths,write=self.fixture(Path(directory))
            paths[1]=write('unfinished.csv',['tick','room','score','lives','state'],
                           [[1,'START',0,3,3],[2,'BOSS',100,3,3],[3,'EXIT',600,2,3]])
            self.assertFalse(check(*paths,['BOSS'])['checks']['complete'])

    def test_ambiguous_and_nonfinite_enemy_values_reject(self):
        with tempfile.TemporaryDirectory() as directory:
            paths,write=self.fixture(Path(directory))
            paths[3]=write('ambiguous.csv',['tick','id','health'],[[1,'BOSS',2],[1,'BOSS',1]])
            with self.assertRaisesRegex(ValueError,'ambiguous'):check(*paths,['BOSS'])
            paths[3]=write('nonfinite.csv',['tick','id','health'],[[1,'BOSS','nan']])
            with self.assertRaisesRegex(ValueError,'nonfinite'):check(*paths,['BOSS'])

    def test_changed_initial_lives_and_score_order_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            paths,write=self.fixture(Path(directory))
            paths[1]=write('changed.csv',['tick','room','score','lives','state'],
                           [[1,'START',0,4,3],[2,'BOSS',200,4,3],[3,'EXIT',600,2,4]])
            result=check(*paths,['BOSS'])
            self.assertFalse(result['checks']['initial'])
            self.assertFalse(result['checks']['scores'])
