"""Synthetic factory protocol; real Temple cases are separate evidence."""
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
class FactoryTests(unittest.TestCase):
    def test_removal_precedes_birth_and_preserves_lineage(self):
        with tempfile.TemporaryDirectory() as directory:
            binary=Path(directory)/"factory_probe"
            sources=["host/factory_probe.c"]+["engine/"+name+".c" for name in
                ("factories","combat","actors","events","bodies","world","player","animation")]
            subprocess.run(["clang","-std=c2x","-O2","-Wall","-Werror","-ffp-contract=off",
                            "-I"+str(ROOT/"n64/engine"),*[str(ROOT/"n64"/s) for s in sources],
                            "-o",str(binary)],check=True)
            result=subprocess.run([str(binary)],check=True,text=True,capture_output=True)
            self.assertIn("ok synthetic factories",result.stdout)
