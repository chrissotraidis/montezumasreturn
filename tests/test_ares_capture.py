"""Capture integrity at the emulator's stdout/stderr boundary."""
import fcntl
import importlib.util
import json
import os
import subprocess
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
    def test_busy_slot_exits_before_creating_a_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock_path = root / f"montezuma-n64-{os.getuid()}.lock"
            with lock_path.open("w") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                result = subprocess.run(
                    [sys.executable, str(ROOT / "scripts/n64/run_ares.py"),
                     str(root / "test.z64"), str(root / "run")],
                    env=dict(os.environ, TMPDIR=directory, MR64_ARES=sys.executable),
                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 1)
            self.assertIn("already running", result.stderr)
            self.assertFalse((root / "run").exists())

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

    def fake_run(self, directory, program, name, save_memory=False, quit_on_done=False):
        fake = directory / (name + "-ares")
        fake.write_text("#!" + sys.executable + "\nimport os\n" + program)
        fake.chmod(0o755)
        out = directory / name
        with patch.object(runner, "ARES", str(fake)):
            result = runner.run(directory / "synthetic.z64", out, 5, "None", [], save_memory=save_memory, quit_on_done=quit_on_done)
        return out, result

    def test_cpu_exception_banner_and_detail_fail_without_waiting_for_done(self):
        program = "import time\nos.write(1,b'MR64 BEGIN synthetic\\n\\n******* CPU EXCEPTION *******\\nInvalid floating point value (denormal) exception at PC:80000AE4\\n')\ntime.sleep(8)\n"
        with tempfile.TemporaryDirectory() as directory:
            out,result=self.fake_run(Path(directory),program,'cpu-exception')
            self.assertIsNone(result['done'])
            self.assertIn('denormal',result['cpu_exception'])
            self.assertIn('80000AE4',result['fatal'])
            self.assertIn('CPU EXCEPTION',(out/'log.txt').read_text())
            self.assertFalse(result.get('capture_error'))
            self.assertEqual(result['frames'],[])

    def test_cpu_exception_without_detail_is_still_a_failure(self):
        program="os.write(1,b'MR64 BEGIN synthetic\\n******* CPU EXCEPTION *******\\n')\n"
        with tempfile.TemporaryDirectory() as directory:
            _,result=self.fake_run(Path(directory),program,'cpu-banner-only')
            self.assertIsNone(result['done'])
            self.assertEqual(result['fatal'],'******* CPU EXCEPTION *******')
            self.assertEqual(result['cpu_exception'],result['fatal'])

    def test_normal_quit_receipt_requires_clean_child_exit(self):
        done = "os.write(1,b'MR64 DONE ok synthetic\\n')\n"
        with tempfile.TemporaryDirectory() as directory, patch.object(runner.sys, "platform", "darwin"), \
                patch.object(runner, "request_macos_quit", return_value=True):
            _, ok = self.fake_run(Path(directory), done, "saved", save_memory=True, quit_on_done=True)
            self.assertTrue(ok["memory_flush_on_quit"])
            _, bad = self.fake_run(Path(directory), done + "os._exit(3)", "crashed",
                                   save_memory=True, quit_on_done=True)
            self.assertNotIn("memory_flush_on_quit", bad)
            self.assertNotIn("memory_flush_wait_seconds", bad)

    def test_cpu_exception_during_save_flush_revokes_an_earlier_done(self):
        program="os.write(1,b'MR64 BEGIN synthetic\\nMR64 DONE ok frames=1\\n******* CPU EXCEPTION *******\\nAddress error exception at PC:80001234\\n')\n"
        with tempfile.TemporaryDirectory() as directory:
            _,result=self.fake_run(Path(directory),program,'cpu-after-done',save_memory=True)
            self.assertIsNone(result['done'])
            self.assertIn('Address error',result['cpu_exception'])
            self.assertIn('80001234',result['fatal'])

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

    def test_short_android_rows_decode_in_the_ares_runner(self):
        messages = ["MR64 BEGIN synthetic", "MR64FB BEGIN 7 50 1 2",
                    "MR64FB PART 0 0 " + "f801" * 48, "MR64FB PART 0 96 07c107c1",
                    "MR64FB END 7", "MR64 DONE ok frames=1"]
        stream = ("\n".join(messages) + "\n").encode()
        program = f"os.write(1, {stream!r})"
        with tempfile.TemporaryDirectory() as directory:
            out, result = self.fake_run(Path(directory), program, "short-rows")
            self.assertEqual(result["done"], messages[-1])
            with Image.open(out / "frame-7.png") as image:
                self.assertEqual(image.tobytes(), bytes((255, 0, 0)) * 48 + bytes((0, 255, 0)) * 2)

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
