"""Sparse ROM health receipts must cover the complete host transition history."""
import csv
import json
from pathlib import Path
import tempfile
import unittest
from n64.tools.check_health_replay import compare


class HealthReplayTests(unittest.TestCase):
    def fixture(self, reference, actual):
        directory=tempfile.TemporaryDirectory();self.addCleanup(directory.cleanup)
        paths=[Path(directory.name)/name for name in ['host.csv','rom.csv']]
        for path,rows in zip(paths,[reference,actual]):
            with path.open('w',newline='') as stream:
                writer=csv.writer(stream);writer.writerow(['tick','id','health']);writer.writerows(rows)
        return paths

    def test_sparse_receipts_require_every_change_and_finite_values(self):
        host=[(1,'A',5),(1,'B',2),(2,'A',5),(2,'B',2),(3,'A',4),(3,'B',2),(4,'A',0)]
        rom=[(1,'A',5),(1,'B',2),(3,'A',4.00004),(4,'A',0)]
        paths=self.fixture(host,rom);result=compare(*paths,['A','B'])
        self.assertTrue(result['passed']);self.assertEqual(result['observations'],4)
        self.assertEqual(result['required_changes'],2)
        self.assertEqual(result['required_observations'],4)
        self.assertEqual(result['required_initial'],2)
        paths=self.fixture(host,rom[:-1]);self.assertFalse(compare(*paths,['A','B'])['passed'])
        paths=self.fixture(host,rom[:-1]+[(4,'A','nan')]);invalid=compare(*paths,['A','B'])
        self.assertFalse(invalid['passed']);json.dumps(invalid,allow_nan=False)
        paths=self.fixture(host,rom+[(5,'A',0)]);self.assertFalse(compare(*paths,['A','B'])['passed'])
        self.assertFalse(compare(*self.fixture(host,rom),['A','B','C'])['passed'])

    def test_ambiguous_actor_names_fail_instead_of_overwriting(self):
        paths=self.fixture([(1,'A',1),(1,'A',2)],[(1,'A',1)])
        with self.assertRaisesRegex(ValueError,'ambiguous reference'):compare(*paths,['A'])
        paths=self.fixture([(1,'A',1)],[(1,'A',1),(1,'A',1)])
        with self.assertRaisesRegex(ValueError,'ambiguous actual'):compare(*paths,['A'])


if __name__=='__main__':unittest.main()
