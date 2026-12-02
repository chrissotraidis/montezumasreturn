"""Named Controller Pak directories, full media and interrupted updates."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PlayerDirectoryTests(unittest.TestCase):
    def test_capacity_recovery_and_save_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            (work / "cpak1:").mkdir()
            probe = work / "player-directory"
            engine = ROOT / "n64/engine"
            stubs = ROOT / "tests/pak"
            strip = "-Wl,-dead_strip" if sys.platform == "darwin" else "-Wl,--gc-sections"
            subprocess.run(["clang", "-std=gnu2x", "-O2", "-Wall", "-Werror", "-DMR64_ASSEMBLED",
                            "-ffunction-sections", "-fdata-sections", strip, "-I", stubs, "-I", engine,
                            stubs / "player_directory.c", engine / "snapshot.c", engine / "lights.c", "-o", probe], check=True)
            subprocess.run([probe], cwd=work, capture_output=True, check=True)
