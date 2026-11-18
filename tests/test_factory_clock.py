"""Native scheduling semantics on synthetic periods and probabilities."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class FactoryClockTests(unittest.TestCase):
    def test_period_chance_and_restart_contract(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/"clock"
            subprocess.run(["clang","-std=c11","-O2","-Wall","-Wextra","-Werror","-ffp-contract=off",
                            "-I"+str(ROOT/"n64/engine"),str(ROOT/"n64/host/factory_clock_probe.c"),
                            str(ROOT/"n64/engine/factory_clock.c"),"-o",str(binary)],check=True)
            result=subprocess.run([str(binary)],capture_output=True,text=True,check=True)
            self.assertTrue(json.loads(result.stdout)["passed"])
