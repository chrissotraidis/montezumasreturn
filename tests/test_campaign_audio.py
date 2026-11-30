"""Regression checks for complete and ordered campaign mixer evidence."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from check_chain_audio import STAGES, check, ending_drain


class CampaignAudioTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.log = Path(self.temp.name) / "run.log"
        self.chain = {name: {"inputs": 80} for name in STAGES}
        self.lines = [
            f"MR64 chain audio stage={i} input={tick} frames={512 * (2*i + offset)}"
            for i in range(9) for tick, offset in ((1, 1), (80, 2))
        ] + ["MR64 audio cached_buffers=20 audited_samples=2048 mismatches=0",
             "MR64 audio frames=10240 peak=100 clipped=0 rms=15.0 pump_worst_us=900 underruns=0"]

    def run_check(self):
        self.log.write_text("\n".join(self.lines) + "\n")
        return check(self.log, self.chain)

    def test_complete(self):
        self.assertEqual(self.run_check()["stages"], dict.fromkeys(STAGES, 512))

    def test_missing_boundary(self):
        del self.lines[3]
        with self.assertRaises(ValueError):
            self.run_check()

    def test_mixer_reset(self):
        self.lines[4] = self.lines[4].replace("frames=2560", "frames=0")
        with self.assertRaises(ValueError):
            self.run_check()

    def test_missing_cache_audit(self):
        del self.lines[-2]
        with self.assertRaises(ValueError):
            self.run_check()

    def test_movie_queue_must_drain_after_last_picture(self):
        last = "MR64 campaign ending frame=1529 seconds=101.933 audio=102.002"
        queue = "MR64 campaign ending audio queue=8 remaining=0 drained=1"
        done = "MR64 campaign ending presented=1530"
        self.assertEqual(ending_drain("\n".join([last, queue, done]))["queued_before_wait"], 8)
        for lines in ([last, done], [queue, last, done], [last, queue, queue, done],
                      [last, queue.replace("remaining=0", "remaining=2"), done],
                      [last, queue.replace("drained=1", "drained=0"), done]):
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                ending_drain("\n".join(lines))
