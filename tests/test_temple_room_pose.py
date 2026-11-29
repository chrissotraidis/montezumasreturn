import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from temple_ac_pacing import check


class TempleRoomPoseTests(unittest.TestCase):
    def test_matching_position_does_not_hide_lost_walk_pose(self):
        with TemporaryDirectory() as directory:
            out = Path(directory)
            coords = ["1", "2", "3", "4", "5"]
            (out / "expected.json").write_text(json.dumps(dict.fromkeys(("128", "1152"), coords)))
            idle = "jump=0.000000000 walking=0 gait=0 frame=0.000000000 strike=0"
            saved = "jump=0.000000000 walking=1 gait=0 frame=28.997625351 strike=0"
            (out / "player-pose.json").write_text(json.dumps({"1": saved, "128": idle, "1152": idle}))
            log = out / "log.txt"
            lines = [f"MR64 AC input={i} pos=1,2,3 yaw=4 stage=5" for i in (128, 1152)]
            lines.extend(f"MR64 pacing pose input={i} {idle}" for i in (1, 128, 1152))
            log.write_text("\n".join(lines) + "\n")
            with self.assertRaisesRegex(ValueError, "player pose differs"):
                check(out, log)
