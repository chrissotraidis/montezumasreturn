"""Synthetic bounded-cache protocol; actual DMA/gameplay are separate proofs."""
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]


class ResidencyTests(unittest.TestCase):
    def test_tick_room_contacts_preserve_order_flags_radius_and_overflow(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'tick-query'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/tick_query_probe.c'),
                            str(ROOT/'n64/engine/bodies.c'),str(ROOT/'n64/engine/world.c'),
                            '-lm','-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('cases=2064 overflow=65 capacity=64',result.stdout)

    def test_limits_persistence_gpu_drain_and_eviction(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'probe'
            subprocess.run(['clang','-std=c11','-O2','-Wall','-Wextra','-Werror',
                            '-fsanitize=address,undefined',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/residency_probe.c'),
                            str(ROOT/'n64/engine/residency.c'),'-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('ok synthetic residency',result.stdout)

    def test_file_backed_animation_eviction_and_empty_clip(self):
        with tempfile.TemporaryDirectory() as temp:
            work=Path(temp);probe=work/'animation-cache'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/animation_cache_probe.c'),
                            str(ROOT/'n64/engine/animation.c'),str(ROOT/'n64/engine/residency.c'),
                            '-o',str(probe)],check=True)
            raw=bytearray(b'MR64AN01'+struct.pack('>HHI',5,0,0)+bytes(100))
            for clip in range(5):
                offset=len(raw);tracks=0 if clip==2 else 1
                struct.pack_into('>8sHHfI',raw,16+20*clip,b'SYNTH',3,tracks,30.,offset)
                if tracks:
                    raw+=struct.pack('>4H2I',0,2,2,0,offset+16,offset+120)
                    raw+=struct.pack('>13f',0.,float(clip),1.,0.,0.,*([0.]*8))
                    raw+=struct.pack('>13f',2.,float(clip)+2.,*([0.]*11))
                    raw+=struct.pack('>13f',0.,*([0.,0.,0.,1.]*3))
                    raw+=struct.pack('>13f',2.,*([0.,0.,.6,.8]*3))
            path=work/'synthetic.bin';path.write_bytes(raw)
            result=subprocess.run([str(probe),str(path)],text=True,capture_output=True,check=True)
            self.assertIn('clips=5 samples=12 blends=12',result.stdout)
            self.assertIn('exact pose cache samples=1440 repeated_hits=720',result.stdout)
            # The same curves with consecutive node IDs use direct lookup in the streamed sampler.
            dense=bytearray(raw)
            for clip in (0,1,3,4):
                offset=struct.unpack_from('>I',dense,16+20*clip+16)[0]
                struct.pack_into('>H',dense,offset,1)
            path.write_bytes(dense)
            result=subprocess.run([str(probe),str(path)],text=True,capture_output=True,check=True)
            self.assertIn('clips=5 samples=12 blends=12',result.stdout)
            # A key may not reach into the following clip's payload.
            struct.pack_into('>I',raw,116+8,struct.unpack_from('>I',raw,16+20+16)[0])
            path.write_bytes(raw)
            self.assertEqual(subprocess.run([str(probe),str(path)],capture_output=True).returncode,2)

    def test_grid_bounds_reuse_preserves_bytes_and_candidate_order(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'grid-bounds'
            subprocess.run(['clang','-std=c11','-O2','-fno-fast-math','-ffp-contract=off',
                            '-Wall','-Wextra','-Werror',str(ROOT/'n64/host/grid_bounds_probe.c'),
                            '-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('cases=512 queries=16384 nonempty=13274 failures=0',result.stdout)

    def test_closest_point_initializers_preserve_loop_results(self):
        import json
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'closest'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/closest_probe.c'),
                            *[str(ROOT/'n64/engine'/name) for name in ('bodies.c','world.c','player.c')],
                            '-o',str(probe)],check=True)
            report=json.loads(subprocess.run([str(probe)],text=True,capture_output=True,check=True).stdout)
            self.assertEqual(report,{'cases':524288,'mismatches':0})

    def test_tick_body_cache_preserves_callbacks_and_bounded_lifecycle(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'body-tick-cache'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/body_tick_cache_probe.c'),
                            *[str(ROOT/'n64/engine'/name) for name in ('bodies.c','world.c')],
                            '-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('ok ordered body-query cache lifecycle',result.stdout)

    def test_squared_rejection_preserves_triangle_contacts_at_float_boundaries(self):
        import json
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'tri-query'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/tri_query_probe.c'),
                            *[str(ROOT/'n64/engine'/name) for name in ('bodies.c','world.c','player.c')],
                            '-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            report=json.loads(result.stdout)
            self.assertTrue(report['passed'])
            self.assertEqual(report['cases'],262144)
            self.assertGreater(report['contacts'],10000)

    def test_collision_frames_preserve_normals_velocity_and_refresh(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'body-query'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/body_query_probe.c'),
                            *[str(ROOT/'n64/engine'/name) for name in ('bodies.c','world.c','player.c')],
                            '-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('ok collision model frames',result.stdout)

    def test_model_bounds_preserve_contact_order_and_rebuild_after_eviction(self):
        with tempfile.TemporaryDirectory() as temp:
            probe=Path(temp)/'body-bounds'
            subprocess.run(['clang','-std=c11','-O2','-ffp-contract=off','-Wall','-Wextra','-Werror',
                            '-I'+str(ROOT/'n64/engine'),str(ROOT/'n64/host/body_bounds_probe.c'),
                            *[str(ROOT/'n64/engine'/name) for name in ('bodies.c','world.c','player.c')],
                            '-o',str(probe)],check=True)
            result=subprocess.run([str(probe)],text=True,capture_output=True,check=True)
            self.assertIn('ok ordered conservative model bounds',result.stdout)


if __name__=='__main__':unittest.main()
