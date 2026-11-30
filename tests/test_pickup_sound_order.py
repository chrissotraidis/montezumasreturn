import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "n64/tools"))
from check_effect_order import check


class PickupSoundOrderTests(unittest.TestCase):
    def test_campaign_checks_the_sample_and_pitch_at_the_collection_tick(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            data = (b"MR64FX02" + struct.pack(">6HI", 1, 1, 0, 1, 0, 0, 0)
                    + struct.pack(">16s", b"TEST.WAV") + struct.pack(">2H6f", 0, 1, 1, 0.75, 0, 1, 0, 0)
                    + struct.pack(">4H", 4, 0, 1, 0))
            (out / "effects.bin").write_bytes(data)
            (out / "effects.json").write_text(json.dumps(dict(samples=[dict(name="TEST.WAV")],
                                                               descriptors=1, object_bindings=[[4, 0, 1, 0]])))
            host = out / "host.log"
            host.write_text("MR64 pickup tick=20 event=4\n")
            log = out / "rom.log"
            record = "MR64 sfx tick=19 reason=pickup owner=4 cue=0 sample=TEST.WAV gain=0.12500,0.12500 pitch=0.7500\n"
            for old, new in (("TEST", "TEST"), ("TEST", "OTHER"), ("0.7500", "1.0000"), ("tick=19", "tick=20"),
                             ("0.12500,0.12500", "0.12500,0.10000")):
                with self.subTest(change=new):
                    log.write_text(record + "MR64 campaign entered rom:/t2/ fixture\n" + record.replace(old, new)
                                   + "MR64 chain audio stage=6 input=25 frames=512\n" + record)
                    self.assertEqual(check(out, host, log, "t2", 25)["passed"], old == new)

            reference = out / "reference.log"
            step = record.replace("reason=pickup", "reason=step")
            start = "MR64 campaign entered rom:/t2/ fixture\n"
            end = "MR64 chain audio stage=6 input=25 frames=512\n"
            reference.write_text(start + step + record + end)
            for requests, differing_request in ((step + record, None), (record + step, 1),
                                                 (step + record + step, 3), (record, 1)):
                log.write_text(start + requests + end)
                result = check(out, host, log, "t2", 25, reference)
                self.assertTrue(result["pickup_bindings_passed"])
                self.assertEqual(result["passed"], differing_request is None)
                difference = result["cartridge_requests"]["first_difference"]
                self.assertEqual(difference and difference["request"], differing_request)
