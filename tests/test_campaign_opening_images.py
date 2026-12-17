import tempfile
import unittest
from pathlib import Path

from PIL import Image

from n64.tools.check_campaign_opening_images import compare


class OpeningImagesTest(unittest.TestCase):
    def test_corrupt_scenery_with_intact_hud(self):
        with tempfile.TemporaryDirectory() as folder:
            good = Path(folder) / "good.png"
            broken = Path(folder) / "broken.png"
            frame = Image.new("RGB", (320, 240), (110, 91, 70))
            frame.save(good)
            frame.paste((0, 0, 0), (20, 60, 210, 190))
            frame.save(broken)
            reference = [good, good, good]
            candidate = [good, broken, good]
            self.assertIn("cave_scene", compare(reference, reference))
            with self.assertRaisesRegex(ValueError, "cave_scene"):
                compare(reference, candidate)
            self.assertNotIn("cave_scene", compare(reference, candidate, hud_only=True))
