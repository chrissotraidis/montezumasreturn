"""Check capture integrity across the Android core's short logging boundary."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


class CoreFrameTests(unittest.TestCase):
    def test_split_pixel_row_and_lost_fragment(self):
        decoder = Path(__file__).resolve().parents[1] / "scripts/n64/decode_core_frames.py"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            log = root / "core.log"
            messages = ["BEGIN 7 50 1 2", "PART 0 0 " + "f801" * 48,
                        "PART 0 96 07c107c1", "END 7"]
            for name in ("complete", "missing"):
                output = root / name
                log.write_text("".join(f"mupen64plus: IS64: MR64FB {line}\n" for line in messages))
                result = subprocess.run([sys.executable, decoder, log, output], capture_output=True)
                if name == "complete":
                    self.assertEqual(result.returncode, 0, result.stderr)
                    with Image.open(output / "frame-7.png") as image:
                        self.assertEqual(image.getpixel((47, 0)), (255, 0, 0))
                        self.assertEqual(image.getpixel((48, 0)), (0, 255, 0))
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse((output / "frame-7.png").exists())
                messages.pop(1)
