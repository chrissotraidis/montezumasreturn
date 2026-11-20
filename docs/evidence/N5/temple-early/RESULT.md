# Temple early animated-scene performance

20 November 2026. **CANDIDATE 6 READY; OWNER ACCEPTANCE OPEN.**
Temple is the immediate polish/playtest milestone. Full-game N5 remains open.
All runs in this report are terminal. No emulator remains active.

## Reproduced failure and change

Ordinary live normal start runs at **27.819358 completed fps** in NGCAVE,
logic ticks 626–938. The old idle gate begins at tick 1,000 and misses this
animated interval. Real neutral controller polling is retained; no scripted
player placement, allocation hooks or RCP sampler is used. All 156 submitted
frames complete before the end timestamp; framebuffer transmission follows it.
The existing 30 fps target is unchanged.

The [earlier diagnostics](../temple-hitch/RESULT.md#early-ordinary-live-ngcave-window)
and private `diagnostics/temple-live-early-*-20261120-1` sources record the
rejected controls. Draw-stage timing measures roughly 6.96 ms/frame in objects,
2.58 ms in HUD and 4.74 ms in the two in-draw music pumps. Separate audio timing
attributes 1,035,432 us to 350 synchronous mixer calls and 105,914 us to their
PCM statistics. Short animation-key searches do not justify another index.
These are call-path timings, including waits.

The implemented change:

- Retains 128 exact local-pose entries in 32 four-way LRU sets. Full raw-bit
  keys still determine hits; replacement changes work only.
- Caches immutable rotation-segment endpoint angular parameters by logical
  file offset, copying scalars and retaining no evictable payload pointers.
  Dynamic interpolation, normalization and blending retain their math.
  Optional-cache allocation failure retains direct sampling.
- Keeps eight bounded HUD text layouts/command blocks. Changed text rebuilds
  a label; font atlases remain alive for the session. Health bars and menu
  overlays draw normally, and overlong text uses the direct formatter.
- Adds `n4_early` beside warmed `n4_idle`; `idle.sh` requires both windows.
  Adds `n5_hud` to `render.sh`, comparing 36 changing-value/menu scenes with
  the frozen uncached HUD, including caller-mode restoration.

No animation rate, resolution, physics, input or audio work is reduced. Save
schema and asset IDs do not change. New caches are derived runtime state.

## Regression found by integrated testing

The first combined prototype reaches 30.521871 fps with unchanged frame-469
pixels. HUD layouts alone reach 29.792302; simpler FIFO plus HUD blocks reaches
29.817437. Both simpler versions still fail 30 fps.

Initial full session **98073** passes all baseline/control checks and 26,529
exact AV states, but reveals a **69.615-ms worst draw** at input tick 13,887,
including 20.425 ms in HUD. The HUD's global `rspq_wait()` drains the current
scene before freeing commands last used by the previous HUD. A passing average
is therefore insufficient to accept that implementation. It was not packaged.

The correction records one syncpoint after each HUD and waits only for its
previous-use point before freeing an old text block. This protects RSP command
lifetime without draining the new scene. Global font-atlas lifetime is unchanged.
Only `hud.c` changes after the initial 280-file frozen-source validation.

## Corrected integrated evidence

Session **95931**, terminal exit 0, serially runs `render.sh`, `idle.sh`,
`controls.sh`, then full `temple.sh ... n4_av_pipeline` under labels
`temple-early-fence-{render,idle,controls,av}-20261120-1`.
Log: `build/n64/diagnostics/temple-early-fence-validation-20261120-1.log`.
All 280 source hashes in `diagnostics/temple-early-fence-source-20261120-1.json`
remain unchanged throughout. Paths below are under private `build/n64/`.

| Check | Result |
| --- | --- |
| Ordinary early animated window | **30.510595 completed fps**, 156 frames / 5,112,978 us. |
| Warmed idle | **31.258661 completed fps**, 500 frames / 15,995,567 us. |
| Full Temple | 26,529 exact host/ROM states, zero position error; native event order/recovery, residency and music/effects order pass. |
| Completed-frame profile | All 13,483 submitted frames complete; **31.258231 fps**, four retained capture waits. |
| Local draw/HUD | Worst draw **44.130 ms** at input tick 13,887; draw average 4.749 ms. HUD average 0.302 ms, worst 1.511 ms. Cold transition hitch remains. |
| Memory | **5,789,696 / 8,388,608 bytes**, allocation-level conservative footprint including 65,536 reserved stack. Static end 601,704; arena peak 4,968,856; frame-sampled used peak 5,067,768. |
| Audio buffers | 13,876,736 AI frames, peak 18,932, RMS 1,710.2135, no clips/underruns, zero mismatches in 30,720 audited samples. |
| Rendering | Clipping 8/8, six shared-model poses, all 36 cached/uncached HUD cases pass. Three current HUD captures and 19 control captures preserve initial-version pixels. |
| Negative control | Omitting text invalidation fails 30/36 HUD cases, worst 1,045 different pixels. Expected failure, private `temple-hud-block-negative-20261120-1`. |
| Arithmetic/host | 88 host tests pass. Old/new sampler oracle: 257,040 raw/blended samples bit-identical across all 68 Temple clips, both objects/driver built with the same selected SDK. |
| Wider baseline | Earlier completed session 98073: seven ROMs, N3 accepted routes 5/5, N2 worst 31.614 / 30.199 / 28.136 ms under 33.430 ms. N4 walk remains diagnostic 27.803 / 55.996 ms; whole-recording N3 remains 63/125. |
| Controls/media | Current four fixtures pass pause/resume/restart, save/load, missing/full media, corrupt-generation fallback, incompatible assets and unrelated-note preservation. |

All 28 walking and 19 initial control PNGs equal the previous build's pixels;
all four corrected full AV opening/enemy/boss/exit PNGs equal the previous full
AV images. Actual early/control/HUD views and all four corrected AV images were
inspected. Inventories are `inventory/temple-early-{walk,control}-images-20261120-1.json`
and `inventory/temple-early-fence-{controls,hud,av}-images-20261120-1.json`.
The actual downward control pose still has zero missing pixels / 59,200 scene
pixels. These are representative views, not continuous-video proof.

The sampler oracle compares locally authored old/new implementations; native
retail behavior remains a separate reference. Profile timing includes sampling
and recording, while early/idle timing does not use those hooks.

## Ready owner package and remaining work

Package `playtests/temple-polish-20261120-6/`, build session **50883** exit 0.
ROM 4,898,816 bytes, SHA-256
`659cbe8a1128ff6fde2cf317385edf7ee116ac0e30113becb49cecb567ad7372`.
All **572 build-time source hashes** and ROM hash were verified at packaging
and after native launch. Main dirty branch/T2 work is preserved; this manifest
records the working-tree build, not a claim that all source changes are merged.

Actual launcher session **6366** exits 0. CUA verifies the candidate-6 URL,
filled FUNNEL at HUD 0:07 and NGCAVE at 0:12, normal menu quit and stopped
process. `launch-smoke.json` and `session.log` record this scope. Actual live
five-second windows are **31.35 / 31.12 / 29.92 / 31.15 fps**. The guide records
that remaining dip alongside the 44.130-ms transition hitch. A passing bounded
early gate does not prove sustained 30 fps everywhere.

Candidate 5 and its saves remain intact. Owner physical controls, listening,
unscripted routes and ordinary completion remain pending. The older earned
Pak/reboot proof retains component status; current menu/media checks pass.
Secondary emulators and hardware remain separate. Use first-level playtest
findings to refine later loops; do not resume the terminated broad T2 queues
or mark full-game N5 complete from this package.
