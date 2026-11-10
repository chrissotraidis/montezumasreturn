"""Check that device evidence ties window frames to live Temple gameplay."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_ios_device_probe import gameplay, presentation  # noqa: E402


class DeviceTimelineTest(unittest.TestCase):
    def setUp(self):
        self.start_ns = 100_000_000_000
        self.ticks = []
        for i in range(120):
            self.ticks.append({
                "level": "t1", "room": "NGCAVE", "state": "3", "replay": "0",
                "campaign_enabled": "1", "level_mode": "0", "tick": str(i + 1),
                "active_scans": "c8" if 30 <= i < 60 else "",
                "stage_seconds": str(i * .02), "elapsed_ms": str(i * 20),
                "host_uptime_ns": str(self.start_ns + i * 20_000_000),
                "player_x": str(min(30, max(0, i - 29)) / 10), "player_z": "0",
            })

    @staticmethod
    def frames(sealed, presented, first_id=0):
        return [{"repeat": "0", "frame_id": str(first_id + i), "drawable_w": "640", "drawable_h": "480",
                 "sealed_s": str(sealed + i * .02), "presented_s": str(presented + i * .02),
                 "display_ack": "0"} for i in range(24)]

    def test_counts_only_frames_sealed_and_completed_during_play(self):
        live = gameplay(self.ticks, require_clock=True)
        rows = self.frames(97, 97.01) + self.frames(101, 101.01, first_id=24)
        result = presentation(rows, live["host_uptime_interval_ns"], live["move_uptime_interval_ns"])
        self.assertEqual(result["distinct_window_frames"], 24)
        self.assertTrue(result["overlaps_live_temple"])
        self.assertGreater(result["move_window_frames"], 0)

    def test_rejects_old_frames_completed_during_play(self):
        live = gameplay(self.ticks, require_clock=True)
        with self.assertRaisesRegex(ValueError, "during live Temple"):
            presentation(self.frames(97, 101), live["host_uptime_interval_ns"])

    def test_rejects_inconsistent_guest_clock(self):
        self.ticks[0]["host_uptime_ns"] = str(self.start_ns - 200_000_000)
        with self.assertRaisesRegex(ValueError, "uptime clock"):
            gameplay(self.ticks, require_clock=True)

    def test_rejects_no_frames_during_movement(self):
        live = gameplay(self.ticks, require_clock=True)
        with self.assertRaisesRegex(ValueError, "during the Move"):
            presentation(self.frames(101.5, 101.51), live["host_uptime_interval_ns"],
                         live["move_uptime_interval_ns"])


if __name__ == "__main__":
    unittest.main()
