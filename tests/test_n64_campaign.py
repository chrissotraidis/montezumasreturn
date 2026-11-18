import os
from pathlib import Path
import platform
import subprocess
import tempfile
import unittest


class N64CampaignTests(unittest.TestCase):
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
