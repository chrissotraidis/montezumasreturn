"""An opening-only silence exception requires two real-format retail audio receipts."""
import csv
from pathlib import Path
import tempfile
import unittest
import wave

from n64.tools.cat_opening_reference import cat_opening_reference, halls_opening_reference


class CatOpeningAudioTest(unittest.TestCase):
    def record(self, path, room, seconds, audible, *, level="rec", entrance="SEEYA"):
        path.mkdir()
        with (path / "campaign.csv").open("w", newline="") as stream:
            rows = csv.writer(stream)
            rows.writerow(("level", "room", "stage_seconds", "state", "replay"))
            rows.writerows(((level, entrance, ".04", 3, 0), (level, room, seconds, 3, 0)))
        (path / "keys.csv").write_text("held_for_next_tick,prior_tick\n,0\nstop,100\n")
        frames = int(48000 * (seconds + .1))
        with wave.open(str(path / "audio.wav"), "wb") as audio:
            audio.setparams((2, 2, 48000, frames, "NONE", "not compressed"))
            audio.writeframes(bytes(frames * 4 - 4) + bytes((int(audible), 0, 0, 0)))

    def test_reference_pair(self):
        with tempfile.TemporaryDirectory() as root:
            quiet, landed = Path(root) / "quiet", Path(root) / "landed"
            self.record(quiet, "SEEYA", 2.1, False)
            self.record(landed, "DWAYZ", 3.5, True)
            self.assertEqual([r["peak"] for r in cat_opening_reference(quiet, landed)], [0, 1])
            (landed / "audio.wav").write_bytes((quiet / "audio.wav").read_bytes())
            with self.assertRaises(ValueError):
                cat_opening_reference(quiet, landed)

    def test_unexpected_opening_sound(self):
        with tempfile.TemporaryDirectory() as root:
            quiet = Path(root) / "quiet"
            self.record(quiet, "SEEYA", 2.1, True)
            with self.assertRaisesRegex(ValueError, "unexpected native audio"):
                cat_opening_reference(quiet, quiet)

    def test_silent_landing(self):
        with tempfile.TemporaryDirectory() as root:
            quiet, landed = Path(root) / "quiet", Path(root) / "landed"
            self.record(quiet, "SEEYA", 2.1, False)
            self.record(landed, "DWAYZ", 3.5, False)
            with self.assertRaisesRegex(ValueError, "unexpected native audio"):
                cat_opening_reference(quiet, landed)

    def test_halls_requires_the_wood_entrance(self):
        with tempfile.TemporaryDirectory() as root:
            quiet, landed = Path(root) / "quiet", Path(root) / "landed"
            self.record(quiet, "WSTART", 2.1, False, level="wood", entrance="DROPIN")
            self.record(landed, "WSTART", 3.5, True, level="wood", entrance="DROPIN")
            self.assertEqual([r["peak"] for r in halls_opening_reference(quiet, landed)], [0, 1])
            with self.assertRaisesRegex(ValueError, "SEEYA"):
                cat_opening_reference(quiet, landed)
