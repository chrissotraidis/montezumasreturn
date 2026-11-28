"""Check both retail cap regions and the five-cell mask with synthetic art."""
import unittest
from PIL import Image
from n64.tools.menu_assets import health_atlas


class HealthAtlasTests(unittest.TestCase):
    def test_caps_and_fill_mask(self):
        left, right, gradient = (68, 85, 17), (102, 34, 51), (255, 204, 0)
        frame = Image.new("RGB", (128, 8))
        frame.paste(left, (0, 0, 8, 8))
        frame.paste(right, (120, 0, 128, 8))
        meter = health_atlas(frame, Image.new("RGB", (112, 3), gradient))
        self.assertEqual(meter.size, (72, 28))
        for cell in range(5):
            x = 9 + 11 * cell
            self.assertNotEqual(meter.getpixel((x, 7)), meter.getpixel((x - 1, 7)))
        changed = set()
        for y in range(14):
            self.assertEqual(meter.getpixel((0, y)), left)
            self.assertEqual(meter.getpixel((71, y)), right)
            for x in range(72):
                value = meter.getpixel((x, y + 14))
                if value != meter.getpixel((x, y)):
                    self.assertEqual(value, gradient)
                    changed.add((x, y))
        self.assertEqual(changed, {(9 + cell * 11 + i, y) for cell in range(5)
                                  for i in range(10) for y in range(5, 10)})
