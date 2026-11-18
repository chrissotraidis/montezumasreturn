"""Synthetic protocol fixtures, never gameplay evidence."""
import importlib.util
from pathlib import Path
import struct
import sys
import unittest

spec = importlib.util.spec_from_file_location("mr64_xmidi", Path(__file__).resolve().parents[1] / "n64/tools/xmidi.py")
xmi = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = xmi
spec.loader.exec_module(xmi)


def chunk(tag, body):
    return tag + struct.pack(">I", len(body)) + body + bytes(len(body) & 1)


def image(events):
    return chunk(b"FORM", b"XMID" + chunk(b"EVNT", events))


class XMidiTests(unittest.TestCase):
    def test_additive_delay_duration_and_stable_note_order(self):
        seq = xmi.parse(image(bytes.fromhex("c0 01 90 3c 64 81 00 40 40 90 3c 50 01 ff 2f 00")))
        self.assertEqual(seq.ticks, 129)
        # The first note ends at tick 128 before the repeated note starts.
        self.assertEqual(seq.events, ((0, 0x1c0), (0, 0x643c90), (128, 0x3c80),
                                     (128, 0x503c90), (129, 0x3c80)))
        self.assertEqual(seq.binary()[:16], b"MR64MI01" + struct.pack(">II", 5, 129))

    def test_iff_track_selection_and_tempo_metadata(self):
        first = image(bytes.fromhex("ff 51 03 07 a1 20 01 ff 2f 00"))
        second = image(bytes.fromhex("02 ff 2f 00"))
        data = chunk(b"FORM", b"XDIR" + chunk(b"INFO", b"\x02\x00"))
        data += chunk(b"CAT ", b"XMID" + first + second)
        self.assertEqual(xmi.parse(data).ticks, 1)
        self.assertEqual(xmi.parse(data, 1).ticks, 2)
        with self.assertRaises(ValueError):
            xmi.parse(data, 2)

    def test_rejects_truncation_and_unsupported_branch_control(self):
        for data in (image(b"\x90"), image(bytes.fromhex("90 3c 40 80 80 80 80")),
                     image(bytes.fromhex("b0 74 01 ff 2f 00")), image(b"\xff\x2f\x00")[:-3]):
            with self.subTest(data=data), self.assertRaises(ValueError):
                xmi.parse(data)

    def test_general_midi_reset_and_bounded_nesting(self):
        seq = xmi.parse(image(bytes.fromhex("f0 05 7e 7f 09 01 f7 01 ff 2f 00")))
        self.assertEqual(seq.events, ((0, xmi.GM_RESET),))
        data = image(bytes.fromhex("01 ff 2f 00"))
        for _ in range(34):
            data = chunk(b"FORM", b"XMID" + data)
        with self.assertRaises(ValueError):
            xmi.parse(data)


if __name__ == "__main__":
    unittest.main()
