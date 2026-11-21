"""The ordinary glance actions must reach the shared player view controller."""
from pathlib import Path
import subprocess
import tempfile
import unittest


class GlanceTests(unittest.TestCase):
    def test_player_glance_and_release(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "glance-probe"
            sources = [root / "n64/host/glance_probe.c"]
            sources += [root / "n64/engine" / name for name in
                        ("player.c", "world.c", "bodies.c")]
            subprocess.run(["clang", "-std=c2x", "-O2", "-Wall", "-Werror",
                            "-ffp-contract=off", "-I" + str(root / "n64/engine"),
                            *map(str, sources), "-o", str(binary), "-lm"],
                           check=True, capture_output=True)
            result = subprocess.run([str(binary)], text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("ok synthetic glance", result.stdout)


if __name__ == "__main__":
    unittest.main()
