"""Synthetic archives verify coverage without requiring the retail disc."""
from pathlib import Path
import tempfile
import unittest

from n64.tools.inventory_levels import inventory
from test_wpr import fixture


class LevelInventoryTests(unittest.TestCase):
    def test_alternates_bonus_and_archive_without_levels(self):
        room = b"ROOM TEST 0 0 0 NULL NULL NULL NULL NULL NULL\n"
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "t2.wpr").write_bytes(fixture([(b"T2.LEV", room), (b"T2X.LEV", room)]))
            (root / "Bonus5.WPR").write_bytes(fixture([(b"BONUS5.LEV", room)]))
            (root / "main.wpr").write_bytes(fixture([(b"TEST.TXT", b"not a level")]))
            report = inventory(root)
        self.assertEqual(report["counts"], dict(archives=2, records=3, campaign_archives=1, bonus_archives=1))
        bonus, campaign = report["archives"]
        self.assertEqual(bonus["default_record"], "BONUS5.LEV")
        self.assertEqual(campaign["default_record"], "T2.LEV")
        self.assertEqual([r["default"] for r in campaign["levels"]], [True, False])
        self.assertEqual(campaign["resources"], {".LEV": 2})
        self.assertEqual(campaign["levels"][1]["rooms"], ["TEST"])

    def test_missing_default_stays_explicit(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "renamed.wpr").write_bytes(fixture([(b"ALT.LEV", b"ROOM X 0 0 0 NULL NULL NULL NULL NULL NULL\n")]))
            self.assertIsNone(inventory(root)["archives"][0]["default_record"])

    def test_empty_input_fails(self):
        with tempfile.TemporaryDirectory() as scratch:
            with self.assertRaisesRegex(ValueError, "no level-bearing"):
                inventory(Path(scratch))

    def test_unsupported_record_is_retained_as_unparsed(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            (root / "bonus1.wpr").write_bytes(fixture([(b"BONUS1.LEV", b"UNKNOWN_DIRECTIVE 30\n")]))
            record = inventory(root)["archives"][0]["levels"][0]
        self.assertEqual(record["record"], "BONUS1.LEV")
        self.assertIsNone(record["rooms"])
        self.assertIn("UNKNOWN_DIRECTIVE", record["parse_error"])
