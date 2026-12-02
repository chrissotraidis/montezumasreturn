"""Match a new-length perfect Temple route to its own captured scorecard."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from check_temple_campaign_parity import compare


class TempleParityTest(unittest.TestCase):
    def test_route_length_frame_number_and_exit_clock(self):
        with tempfile.TemporaryDirectory() as folder:
            demo, campaign = (Path(folder) / name for name in ("demo", "campaign"))
            demo.mkdir()
            campaign.mkdir()
            common = ("MR64 menu new_game stage=0.000000 score=0\nMR64 live input=0001\n"
                      "MR64 residency set room=SEEYA\nMR64 sfx tick=10\nMR64 music room=0\n")
            (demo / "log.txt").write_text(common +
                "MR64 live-route samples=84012 room=SEEYA pos=1,2,3 score=61450 hats=1 treasure=84 stage=1343.639648\n"
                "MR64 results base=61450 health=0.699999928 health_points=4000 hats=1 hat_points=0 total=65450\n")
            full = (common + "MR64 chain t1 84012 SEEYA 1 2 3 -1.570076 1343.639648 0.7000 61450 1 84\n"
                    "MR64 earned Temple map score=61450 treasure=84/84 hats=1\n"
                    "MR64 chain image stage=0 input=84012 frame=42018\n")
            (campaign / "log.txt").write_text(full)
            (demo / "result.json").write_text(json.dumps({"frames": ["frame-42017.png"]}))
            picture = Image.new("RGB", (320, 240))
            picture.save(demo / "frame-42017.png")
            picture.putpixel((120, 170), (255, 255, 255))
            picture.save(campaign / "frame-42018.png")
            self.assertEqual(compare(demo, campaign)["inputs"], 84012)
            (campaign / "log.txt").write_text(full.replace("1343.639648", "1343.600000"))
            with self.assertRaisesRegex(ValueError, "exit states differ"):
                compare(demo, campaign)
