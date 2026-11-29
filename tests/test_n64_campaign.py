import os
from pathlib import Path
import platform
import struct
import subprocess
import tempfile
import unittest
from types import SimpleNamespace

from n64.tools.mr64gameplay import frictionless_surfaces


class N64CampaignTests(unittest.TestCase):
    def test_level_kinetic_friction_and_independent_fallbacks(self):
        class Archive(dict):
            def read(self, name):
                return self[name]

        archive = Archive({
            "MONTE.TSM": b"FLOOR STICKY",
            "MONTE.SAT": b"DEFAULT .7 .5 true 0\nSTICKY .9 .7 true 0\nICE 0 0 true 0",
            "STAGEX.TSM": b"floor ice # alternate ramp",
        })
        conv = SimpleNamespace(library=SimpleNamespace(archives=[archive]), images=[("FLOOR", None)])
        self.assertEqual(frictionless_surfaces(conv, "stage.lev"), b"")
        self.assertEqual(frictionless_surfaces(conv, "stagex.lev"), b"ICE1\x01")
        self.assertEqual(frictionless_surfaces(conv, "stage.lev", player_coefficients=True),
                         b"FRI1" + struct.pack(">2f", .9, .7))
        self.assertEqual(frictionless_surfaces(conv, "stagex.lev", player_coefficients=True),
                         b"ICE1\x01FRI1" + struct.pack(">2f", 0, 0))
        self.assertEqual(frictionless_surfaces(conv, "stage.lev", player_ice=True),
                         b"FRI1" + struct.pack(">2f", .7, .5))
        self.assertEqual(frictionless_surfaces(conv, "stagex.lev", player_ice=True),
                         b"ICE1\x01FRI1" + struct.pack(">2f", 0, 0))
        conv.images = [("OTHER", None)] * 8 + [("FLOOR", None)]
        self.assertEqual(frictionless_surfaces(conv, "stagex.lev"), b"ICE1\x00\x01")
        archive["STAGE.TSM"] = b"FLOOR DEFAULT"
        self.assertEqual(frictionless_surfaces(conv, "stage.lev"), b"")

    def test_contact_damage_and_hat_lifecycle(self):
        root = Path(__file__).resolve().parents[1]
        env = dict(os.environ)
        if platform.system() == "Darwin":
            env["SDKROOT"] = subprocess.check_output(
                ["xcrun", "--sdk", "macosx", "--show-sdk-path"], text=True).strip()
        with tempfile.TemporaryDirectory() as temporary:
            binary = Path(temporary) / "campaign-probe"
            sources = [root / "n64/host/campaign_probe.c"]
            sources += [root / "n64/engine" / name for name in
                        ("campaign.c", "player.c", "world.c", "bodies.c")]
            subprocess.run(["clang", "-std=c2x", "-O2", "-ffp-contract=off", "-Wall", "-Werror",
                            "-I" + str(root / "n64/engine"), *map(str, sources), "-o", str(binary), "-lm"],
                           env=env, check=True, capture_output=True)
            result = subprocess.run([str(binary)], check=True, text=True, capture_output=True)
            self.assertIn("ok synthetic", result.stdout)


if __name__ == "__main__":
    unittest.main()
