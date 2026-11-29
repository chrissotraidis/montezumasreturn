import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from check_music_order import check


class CampaignMusicTests(unittest.TestCase):
    def test_new_game_checks_the_requested_track_and_gain(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text(json.dumps({"rooms": [{"room": "CAVE"}]}))
            (root / "music.bin").write_bytes(b"MR64MU01" + struct.pack(">HHIhHf16sfI", 1, 1, 0, 0, 0, .5, b"CAVE.XMI", 1., 128))
            route = root / "route.csv"
            route.write_text("level,room\nt1,CAVE\nt1,CAVE\n")
            cue = "MR64 music room=0 track=0 name=CAVE.XMI volume=0.5000"
            log = root / "cart.log"
            for play, passed in [(cue, True), (cue.replace("CAVE.XMI", "MENU.XMI"), False),
                                 (cue.replace("0.5000", "0.2500"), False)]:
                log.write_text("\n".join(["MR64 campaign entered rom:/t1/ room=CAVE", cue, "MR64 effects reset",
                                          play, "MR64 menu new_game stage=0.000000 score=0",
                                          "MR64 chain audio stage=0 input=1 frames=999"]))
                self.assertEqual(check(root, route, log, "t1")["passed"], passed)
