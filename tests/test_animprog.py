"""Synthetic animation timelines, never original gameplay evidence."""
from pathlib import Path
import os
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class AnimationProgramTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.work = Path(cls.temp.name)
        cls.probe = cls.work / "probe"
        command = ["clang", "-std=c11", "-O2", "-ffp-contract=off", "-Wall", "-Werror",
                   "-I" + str(ROOT / "n64/engine"), str(ROOT / "n64/host/animprog_probe.c"),
                   str(ROOT / "n64/engine/animation.c"), "-o", str(cls.probe), "-lm"]
        subprocess.run(command, check=True, env=os.environ)
        # Two keyless, 61-frame synthetic clips; no original data involved.
        raw = b"MR64AN01" + struct.pack(">HHI", 2, 1, 0)
        raw += b"".join(struct.pack(">8sHHfI", n, 61, 0, 30, 72) for n in (b"A", b"B"))
        raw += struct.pack(">8H", 0, 0, 0, 0, 0, 0, 0, 0)
        (cls.work / "raw").write_bytes(raw)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def run_program(self, commands, cue=None, missing_death=False):
        # idle sequence A/B; movement responds to speed; hit FPS range;
        # finite death; sleeping remains exactly at frame zero.
        defs = [(0, 1, 10, 10, 0, 1, 0), (1, 1, 20, 20, 0, 1, 0),
                (0, 1, 0, 0, 10, 0, 0), (1, 1, 0, 0, 0, 0, 0),
                (1, 0, 25, 30, 0, 0, 1), (0, 0, 10, 10, 0, 0, 2),
                (1, 0, 0, 0, 0, 0, 0)]
        ap = b"MR64AP01" + struct.pack(">4H", 1, len(defs), 7, 0)
        ap += struct.pack(">2H", 0, 1)
        ap += b"".join(struct.pack(">2H", *v) for v in ((0, 2), (2, 1), (3, 1), (4, 1), (4, 1), (5, 0 if missing_death else 1), (6, 1)))
        ap += struct.pack(">6f", 2, 24, 9, 4, 30, 12)
        ap += b"".join(struct.pack(">2H5f", *d) for d in defs)
        (self.work / "program").write_bytes(ap)
        command = [str(self.probe), str(self.work / "raw"), str(self.work / "program")]
        if cue is not None:
            command.append(str(cue))
        result = subprocess.run(command,
                                input=commands, capture_output=True, text=True, check=True)
        return [list(map(float, line.split())) for line in result.stdout.splitlines()]

    def test_freeze_dynamic_speed_and_loop(self):
        rows = self.run_program("6 .016 0 0\n6 9 0 0\n1 .016 0 0\n1 1 0 0\n1 1 4 0\n1 1 4 0\n")
        self.assertEqual(rows[1][2:4], [0, 0])
        self.assertEqual(rows[3][2:4], [19, 9])
        self.assertEqual(rows[4][2:4], [7, 48])
        self.assertEqual(rows[4][5], 1)
        self.assertEqual(rows[5][2], 55)

    def test_sequence_hit_pulses_death_and_reset(self):
        rows = self.run_program("0 .016 0 0\n0 1 0 0\n4 .016 0 1\n4 .1 0 1\n4 .016 0 2\n5 .016 0 0\n5 6 0 0\n5 6 0 0\n-1 0 0 0\n4 .016 0 1\n")
        self.assertEqual(rows[1][:3], [1, 1, 0])
        self.assertTrue(25 <= rows[2][3] <= 30)
        self.assertGreater(rows[3][2], 0)
        self.assertEqual(rows[4][2], 0)
        self.assertGreater(rows[4][4], rows[3][4])
        self.assertEqual(rows[6][2], 0)
        self.assertEqual(rows[6][6:], [0, 1])
        self.assertEqual(rows[7][2], 60)
        self.assertEqual(rows[7][6:], [1, 0])
        fresh = self.run_program("4 .016 0 1\n")[0]
        self.assertEqual(fresh[3], rows[9][3])

    def test_missing_death_keeps_current_definition_without_reselection(self):
        rows = self.run_program("4 .016 0 7\n4 .4 0 7\n" + "5 .024 99 99\n" * 20,
                                missing_death=True)
        prior = rows[1]
        for index, row in enumerate(rows[2:], 1):
            self.assertEqual(row[:2], prior[:2])
            self.assertEqual(row[3:5], prior[3:5])
            self.assertAlmostEqual(row[2], prior[2] + index * .024 * prior[3], places=4)
        # No previous selection stays absent; an authored death still selects.
        self.assertEqual(self.run_program("5 .024 0 0\n", missing_death=True)[0][1], 65535)
        self.assertEqual(self.run_program("4 .016 0 7\n5 .024 0 7\n")[1][:3], [0, 5, 0])

    def test_sound_cues_at_selection_wrap_and_finite_end(self):
        commands = "1 .016 0 0\n1 1 0 0\n1 1 4 0\n1 1 4 0\n"
        self.assertEqual([r[-1] for r in self.run_program(commands, 10)], [1, 0, 0, 1])
        # Beginning at frame 10 must not retroactively play cues before it.
        self.assertEqual(self.run_program(commands, 5)[0][-1], 0)
        # A frozen frame never repeats its cue, and final clamping does not
        # masquerade as another wrap through every sound frame.
        rows = self.run_program("6 .016 0 0\n6 10 0 0\n5 .016 0 0\n5 5.9 0 0\n5 .2 0 0\n5 5.8 0 0\n5 .2 0 0\n", 1)
        self.assertEqual([r[-1] for r in rows], [0, 0, 0, 1, 1, 0, 0])


if __name__ == "__main__":
    unittest.main()
