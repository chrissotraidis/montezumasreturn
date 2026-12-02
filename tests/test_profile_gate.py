"""Synthetic evidence-gate checks; these do not establish gameplay timing."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SPEC=importlib.util.spec_from_file_location("profile_gate",ROOT/"n64/tools/check_profile.py")
GATE=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


class ProfileGateTests(unittest.TestCase):
    def report(self,footprint=6000000,elapsed=420000000,presentation=None,observer=None,schema=2,missing=(),
               replacements=(),options=None):
        names=("player","events","actors","campaign","animation","effects","music","draw",
               "display","scene","hud","draw_audio","completion_fence","idle_audio")
        if schema is not None:
            names+=("particles","factories")
        log="\n".join(f"MR64 profile section={name} count=1 total_us=100 worst_us=100 worst_tick=1" for name in names if name not in missing)
        if schema is not None:
            log+=f"\nMR64 profile schema={schema} sections=16"
        log+=f"\nMR64 profile elapsed_us={elapsed} frames=12901 samples=420000 rsp_active=100000 rdp_active=110000 max_gap_us=1500 dp_clock=26250000000 dp_busy=10000 dp_pipe=10000"
        log+="\nMR64 profile dp_busy_counter_valid=0 raw_max=1 nonwrap_drops=10000"
        log+=f"\nMR64 memory static_end=500000 arena_peak=5000000 used_observed_peak=4800000 footprint_peak={footprint} stack_reserved=65536 ram=8388608 allocation_calls=100"
        if observer is not None:
            log+=f"\nMR64 heap_observer footprint={observer[0]} used={observer[1]}"
        if presentation is not None:
            log=log.replace('section=completion_fence count=1 ', 'section=completion_fence count=12901 ')
            log+=f"\nMR64 profile pipeline=1 presented={presentation} submitted=12901 capture_waits=4"
        log+="\nMR64 DONE ok Temple complete frames=12901\n"
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"synthetic.log"
            for old,new in replacements:
                log=log.replace(old,new)
            path.write_text(log)
            return GATE.check(path,**(options or {}))

    def test_alternate_circus_requires_full_route_and_sampling_density(self):
        substitutions = [
            ("12901", "2006"), ("samples=420000", "samples=64153"),
            ("rsp_active=100000", "rsp_active=24115"), ("rdp_active=110000", "rdp_active=24139"),
            ("section=player count=1 ", "section=player count=3456 "),
            ("MR64 DONE ok Temple complete", "MR64 campaign ticks=3456 score=5000 complete=1 actors=4\nMR64 DONE ok alternate Circus exit"),
        ]
        def check(*changes, short=True, presentation=12901):
            return self.report(elapsed=64153380, presentation=presentation,
                               replacements=[*substitutions, *changes],
                               options=dict(completion="ok alternate Circus exit", circus_alternate=short))
        self.assertTrue(check()["passed"])
        self.assertFalse(check(short=False)["passed"])
        self.assertFalse(check(("samples=64153", "samples=60400"))["checks"]["sampling"])
        self.assertFalse(check(("presented=2006", "presented=1800"))["checks"]["frames"])
        self.assertFalse(check(("player count=3456", "player count=3455"))["checks"]["alternate_route"])
        self.assertFalse(check(presentation=None)["passed"])

    def test_temple_pacing_requires_all_windows_including_the_tail(self):
        records = [f"MR64 profile progress={n} stage=0 elapsed_us={n * 16000} frames={n // 2}"
                   for n in range(1000, 26525, 1000)]
        total = dict(frames=13263, elapsed_us=424400000)
        def inspect(lines, totals=total):
            return GATE.temple_intervals("\n".join(lines), totals, 26525)
        self.assertEqual(inspect(records)["below_30"], 0)
        self.assertEqual(inspect(records)["frame_counter"], "frames")
        presented = [f"{line} presented={int(line.split('frames=')[1]) - 1}" for line in records]
        current = inspect(presented)
        self.assertEqual(current["frame_counter"], "presented")
        self.assertEqual(current["windows"][0]["frames"], 499)
        self.assertEqual(current["windows"][-1]["frames"], 264)
        self.assertFalse(inspect([records[0], *presented[1:]])["valid"])
        self.assertFalse(inspect([records[0] + " presented=501", *presented[1:]])["valid"])
        slow = inspect(records, dict(total, elapsed_us=426000000))
        self.assertEqual(slow["below_30"], 1)
        self.assertEqual(slow["slowest"]["start_tick"], 26000)
        self.assertFalse(inspect(records[1:])["valid"])
        self.assertFalse(inspect([records[0], *records])["valid"])
        self.assertFalse(inspect(records, dict(total, frames=12999))["valid"])

    def test_final_progress_at_exact_multiple_includes_the_completion_fence(self):
        lines = ("MR64 profile progress=1000 elapsed_us=16000000 frames=501 presented=500\n"
                 "MR64 profile progress=2000 elapsed_us=32000000 frames=1001 presented=1000")
        timing = dict(frames=1001, elapsed_us=33000000)
        result = GATE.profile_intervals(lines, timing, 2000)
        self.assertTrue(result["valid"])
        self.assertEqual(result["windows"][-1]["frames"], 501)
        self.assertEqual(result["windows"][-1]["elapsed_us"], 17000000)
        self.assertEqual(result["below_30"], 1)
        self.assertFalse(GATE.profile_intervals(lines, dict(timing, frames=1000), 2000)["valid"])

    def test_legacy_profile_is_identified_separately(self):
        report=self.report(schema=None)
        self.assertTrue(report['passed'])
        self.assertEqual(report['schema'],1)

    def test_current_profile_requires_particle_and_factory_costs(self):
        for name in ('particles','factories'):
            report=self.report(missing=(name,))
            self.assertFalse(report['passed'])
            self.assertFalse(report['checks']['cpu_sections'])

    def test_unknown_profile_schema_is_rejected(self):
        self.assertFalse(self.report(schema=3)['checks']['profile_schema'])

    def test_boolean_busy_register_is_not_a_timing(self):
        report=self.report()
        self.assertTrue(report["passed"])
        self.assertIsNone(report["timing"]["rdp_busy_time_us"])
        self.assertTrue(report["rdp_fence_is_pipeline_upper_bound"])
        self.assertTrue(report['memory_observer']['legacy_inferred'])

    def test_frame_sampled_used_bytes_preserve_allocation_footprint_gate(self):
        report=self.report(observer=('allocation','frame'))
        self.assertTrue(report['passed'])
        self.assertFalse(report['memory_observer']['legacy_inferred'])
        self.assertEqual(report['memory_observer']['used'],'frame')

    def test_frame_only_footprint_cannot_prove_transient_peak(self):
        report=self.report(observer=('frame','frame'))
        self.assertFalse(report['passed'])
        self.assertFalse(report['checks']['memory_observer_scope'])

    def test_reserved_memory_over_budget_fails(self):
        report=self.report(footprint=8388609)
        self.assertFalse(report["passed"])
        self.assertFalse(report["checks"]["memory"])

    def test_slow_completed_game_is_not_a_performance_pass(self):
        report=self.report(elapsed=450000000)
        self.assertFalse(report["passed"])
        self.assertFalse(report["checks"]["frame_rate"])

    def test_pipelined_timing_requires_every_completed_frame(self):
        report=self.report(presentation=12901)
        self.assertTrue(report['passed'])
        self.assertTrue(report['checks']['completed_frames'])

    def test_submitted_frames_cannot_replace_gpu_completion(self):
        report=self.report(presentation=12899)
        self.assertFalse(report['passed'])
        self.assertFalse(report['checks']['completed_frames'])


if __name__=="__main__":
    unittest.main()
