"""Synthetic validation of the actual PCM cache-coherence evidence gate."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location('audio_gate',ROOT/'n64/tools/check_audio_counters.py')
GATE=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(GATE)


class AudioGateTests(unittest.TestCase):
    def report(self,mismatches):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'synthetic.log'
            path.write_text(f'MR64 audio cached_buffers=28 audited_samples=28672 mismatches={mismatches}\n'
                            'MR64 audio frames=14336 peak=42 clipped=0 rms=10.5 pump_worst_us=1000 underruns=0\n')
            return GATE.check(path)

    def test_compared_ai_ring_samples_pass(self):
        self.assertTrue(self.report(0)['passed'])

    def test_stale_cached_pcm_cannot_pass_audio_gate(self):
        self.assertFalse(self.report(1)['passed'])


if __name__=='__main__':unittest.main()
