import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from campaign_room_pacing import measure, summarize


class CampaignRoomPacingTests(unittest.TestCase):
    def test_slow_streak_stops_at_a_gap_or_target_frame_rate(self):
        windows = [(28, 1, 2), (27, 5, 6), (29, 7, 9), (30, 10, 11), (22, 12, 15)]
        report = summarize(windows)
        self.assertEqual(report["longest_below_30_windows"], 2)
        self.assertEqual(report["longest_below_30_input_range"], [5, 9])
        self.assertIsNone(summarize([(30, 1, 3)])["longest_below_30_input_range"])

    def test_pause_room_change_and_incomplete_capture(self):
        with TemporaryDirectory() as directory:
            trace = Path(directory) / "host.csv"
            log = Path(directory) / "ares.log"
            with trace.open("w", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow("tick level room stage_seconds player_x player_y player_z lives".split())
                for tick, room in enumerate(("A", "A", "A", "B", "B", "B", "B"), 1):
                    writer.writerow([tick, "t1", room, tick - 1, tick, 0, 0, 3])
            lines = ["MR64 chain image stage=0 input=1 frame=1"]
            for tick in range(2, 8):
                if tick == 6:
                    lines.append("MR64 menu screen=3 selection=0 stage=4")
                lines.append(f"MR64 live fps={tick + 20} stage={tick-1} pos={tick},0,0 paused=0 hats=3")
            log.write_text("\n".join(lines) + "\n")
            with self.assertRaisesRegex(ValueError, "completion"):
                measure(log, trace)
            report = measure(log, trace, in_progress=True)
            self.assertFalse(report["complete"])
            self.assertEqual(report["windows"], 4)
            self.assertEqual(report["mixed_room_windows"], 1)
            self.assertEqual(report["rooms"]["B"]["windows"], 2)
            self.assertEqual(report["rooms"]["A"]["minimum_input_range"], [2, 2])
            lines.append("MR64 chain audio stage=0 input=6 frames=50")
            log.write_text("\n".join(lines) + "\n")
            completed = measure(log, trace)
            self.assertTrue(completed["complete"])
            image_exit = "MR64 chain image stage=0 input=6 frame=50"
            log.write_text("\n".join([*lines[:-1], image_exit]))
            self.assertEqual(measure(log, trace), completed)
            log.write_text("\n".join([*lines[:-1], image_exit.replace("input=6", "input=5")]))
            with self.assertRaisesRegex(ValueError, "boundary"):
                measure(log, trace)
            audio_start = "MR64 chain audio stage=0 input=1 frames=1"
            for starts in ([audio_start], [audio_start, lines[0]]):
                log.write_text("\n".join([*starts, *lines[1:]]))
                self.assertEqual(measure(log, trace), completed)
            log.write_text("\n".join([audio_start, audio_start, *lines[1:]]))
            with self.assertRaisesRegex(ValueError, "restarted"):
                measure(log, trace)
            standalone = [line.replace(lines[0], "MR64 menu new_game stage=0.000000 score=0")
                          .replace(lines[-1], "MR64 live-route samples=6 room=SEEYA pos=0,0,0")
                          for line in lines]
            log.write_text("".join("mupen64plus: IS64: " + line + "\n" for line in standalone))
            self.assertTrue(measure(log, trace, standalone=True)["complete"])
            log.write_text("\n".join(lines) + "\n")
            log.write_text(log.read_text().replace("pos=5,0,0", "pos=6,0,0"))
            with self.assertRaisesRegex(ValueError, "position"):
                measure(log, trace)
