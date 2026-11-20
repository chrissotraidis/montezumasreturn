"""Capture integrity at the emulator's stdout/stderr boundary."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("capture_runner", ROOT / "scripts/n64/run_ares.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class AresCaptureTests(unittest.TestCase):
    def test_incomplete_or_malformed_rows_cannot_become_black_pixels(self):
        cases = [(["0", "2", "2", "2"], {0: "f801f801"}),
                 (["0", "2", "1", "2"], {0: "f801"}),
                 (["0", "2", "1", "2"], {0: "f801WARN"}),
                 (["0", "2", "1", "3"], {0: "000000000000"})]
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "invalid.png"
            for header, rows in cases:
                with self.subTest(header=header, rows=rows):
                    with self.assertRaises(ValueError):
                        runner.decode(header, rows, target)
                    self.assertFalse(target.exists())

    def fake_run(self, directory, program, name):
        fake = directory / (name + "-ares")
        fake.write_text("#!" + sys.executable + "\nimport os\n" + program)
        fake.chmod(0o755)
        out = directory / name
        with patch.object(runner, "ARES", str(fake)):
            result = runner.run(directory / "synthetic.z64", out, 5, "None", [])
        return out, result

    def test_host_diagnostic_between_frame_chunks_does_not_corrupt_pixels(self):
        program = '''os.write(1,b'MR64 BEGIN synthetic\\nMR64FB BEGIN 0 2 2 2\\nMR64FB 0 f801')
os.write(2,b'[WARN] synthetic host diagnostic\\n')
os.write(1,b'f801\\nMR64FB 1 f801f801\\nMR64FB END\\nMR64 DONE ok frames=1\\n')
'''
        with tempfile.TemporaryDirectory() as directory:
            out, result = self.fake_run(Path(directory), program, "separated")
            self.assertEqual(result["done"], "MR64 DONE ok frames=1")
            self.assertFalse(result.get("fatal"))
            with Image.open(out / "frame-0.png") as image:
                self.assertEqual(image.tobytes(), bytes((255, 0, 0)) * 4)
            self.assertIn("synthetic host diagnostic", (out / "stderr.log").read_text())

    def test_invalid_frame_leaves_a_failure_artifact(self):
        programs = [
            "os.write(1,b'MR64 BEGIN synthetic\\nMR64FB BEGIN 0 2 2 2\\nMR64FB 0 f801f801\\nMR64FB END\\nMR64 DONE ok frames=1\\n')\n",
            "os.write(1,b'MR64 BEGIN synthetic\\nMR64FB BEGIN 0 2 2 2\\nMR64FB 0 f801f801\\nMR64FB 0 f801f801\\nMR64FB 1 f801f801\\nMR64FB END\\nMR64 DONE ok frames=1\\n')\n",
            "os.write(1,b'MR64 BEGIN synthetic\\nMR64FB 0 f801f801\\nMR64 DONE ok frames=1\\n')\n",
            "os.write(1,b'MR64 BEGIN synthetic\\nMR64FB BEGIN 0 2 2 2\\nMR64FB 0 f801f801\\nMR64FB 1 f801f801\\nMR64 DONE ok frames=1\\n')\n",
        ]
        with tempfile.TemporaryDirectory() as directory:
            for i, program in enumerate(programs):
                with self.subTest(case=i):
                    out, result = self.fake_run(Path(directory), program, "invalid-" + str(i))
                    self.assertIsNone(result["done"])
                    self.assertIn("capture", result["fatal"])
                    self.assertFalse((out / "frame-0.png").exists())
                    self.assertTrue(json.loads((out / "capture-error.json").read_text())["message"])
                    self.assertTrue((out / "result.json").is_file())
