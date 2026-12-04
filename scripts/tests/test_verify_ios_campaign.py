"""Check the macOS comparison without the original disc or gameplay files."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_profile import PROFILE_SIZE  # noqa: E402
from verify_ios_campaign import PLAYER, compare_mac_stage  # noqa: E402


class CampaignComparisonTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.mac, self.mobile = root / "mac", root / "mobile"
        for path in (self.mac, self.mobile):
            (path / "profile").mkdir(parents=True)
            (path / "profile" / PLAYER).write_bytes(bytes(PROFILE_SIZE))
        self.write_trace(self.mac, 1, 100)
        self.write_trace(self.mobile, 1, 50)
        self.record = {"run": self.mobile, "finish_tick": 2}
        self.stage = {"source": self.mac, "level": "fixture", "mac_finish_tick": 2}

    @staticmethod
    def write_trace(path, score, wall_ms):
        (path / "campaign.csv").write_text(
            f"state,exit_flag,score,elapsed_ms\n3,0,0,0\n4,1,{score},{wall_ms}\n")

    def test_accepts_different_wall_time(self):
        result = compare_mac_stage(self.record, self.stage)
        self.assertEqual(result["matched_ticks"], 2)
        self.assertTrue(result["matched_save"])

    def test_legacy_reference_predates_enemy_counters(self):
        trace = self.mobile / "campaign.csv"
        trace.write_text("state,exit_flag,score,elapsed_ms,enemies_killed,enemy_total\n"
                         "3,0,0,0,0,7\n4,1,1,50,3,7\n")
        self.assertTrue(compare_mac_stage(self.record, self.stage)["matched_finish"])
        (self.mac / "campaign.csv").write_text(trace.read_text().replace(",3,7", ",4,7"))
        with self.assertRaisesRegex(ValueError, "enemies_killed"):
            compare_mac_stage(self.record, self.stage)

    def test_rejects_divergent_gameplay(self):
        self.write_trace(self.mobile, 2, 50)
        with self.assertRaisesRegex(ValueError, "diverged after 1 matching ticks.*score"):
            compare_mac_stage(self.record, self.stage)

    def test_rejects_same_size_different_save(self):
        (self.mobile / "profile" / PLAYER).write_bytes(b"\1" + bytes(PROFILE_SIZE - 1))
        with self.assertRaisesRegex(ValueError, "original save differs"):
            compare_mac_stage(self.record, self.stage)


if __name__ == "__main__":
    unittest.main()
