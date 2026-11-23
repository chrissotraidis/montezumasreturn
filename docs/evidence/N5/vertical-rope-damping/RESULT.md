# Vertical rope stopping dynamics

AC06 vertical ropes now integrate authored axial damping and gravity flags.
The previous fixed-speed controller stopped immediately when input was released,
removing native residual climb and leaving Max below Cat Caves' upper exit ledge.
The same ordinary input route now reaches that ledge in the host and on N64.

## Implementation

The existing movement-force and air-drag arithmetic runs over ten substeps,
using rope-relative vertical speed, authored along damping and parent velocity.
Endpoint limits retain the player's radius. Endpoint clamping clears
relative axial velocity. The final integrated vertical velocity remains in the
existing player field, including across saves. Orbit placement, turning and
jump-release semantics are retained. AC05's fixed controller remains compatible;
no new player or save fields, asset conversion or room-specific logic is added.

## Evidence so far

Private root: `build/n64/diagnostics/cat-lava-20261122-1`, isolated
`temple-seam-20261120-1` worktree.

- The old C probe stops at 39.2284584. The native trace reaches 39.6304779 after
  input release. The corrected C dynamics track 50 native samples with maximum
  position error **0.0003128 units** and end at 39.6307907. The trace is a local
  stopping-motion check, not full-game physics parity. Capture, end-cap and
  release fidelity outside the measured cases remain open.
- All **163 host tests pass** after the final fixture changes (29.692 seconds). The focused probe checks observed stopping shape,
  metadata-dependent damping, up/down steady speed, endpoint clamps, gravity
  flags, translating parents, unchanged release and legacy behavior. The same
  probe passes on actual N64 (`vertical-rope-probe-ares-1`, zero drawn frames).
- The ordinary Cat host route reaches the upper BUNCHALZ exit at **37.335** high
  with the previous 37.1 landing criterion and unchanged climb target. It then
  stops at CHURLZ, rather than completing the level.
- Host save/restores at ticks **15238 and 15781**, during attached stopping
  motion, retain all **16,976 states and input bytes** exactly. Both snapshots
  are **13,295 bytes**. These are host restores, not new actual Pak writes.
- Spikes' complete host route retains all **33,053 states and inputs** exactly.
  Current Temple uses AC06 too: its EXIT-rope positions change by up to
  **0.18214 units** from tick 21443. The same inputs still complete with 12,700
  points, eight treasures and two lives. AC05 compatibility alone does not prove
  this current Temple regression.

Actual Cat completed its longer input prefix with **16,976 exact host/ROM states /
11,621 completed frames / 31.253099 fps / 6,465,536 bytes**. Audio/residency pass.
All four raw PNGs were inspected. The prefix ends at CHURLZ with 15,300 points,
eleven treasures, two lives and 5% health. Full-level completion and the strict
silent-opening AV check remain unpassed; local hitches and sustained performance
remain open. This is not a complete Cat or campaign run.

The public complete-route fixture also reproduces all 16,976 states and input
bytes of the verified private recording. It now resumes ordinary controls
after the earned CPPUSHZ checkpoint, retains the hatch check, aligns its pipe
approach, and precisely approaches the lower rope. No game state is injected.
Its later cart crossing still fails.

Actual `vertical-rope-temple-ares-1` completes with **26,196 exact host/ROM states /
13,316 completed frames / 30.567809 fps / 7,239,680 bytes**. Profile, audio,
residency and all four AV windows pass; all four images were inspected. Native
room, score, kill and life-change order also passes against the completed native
reference.

Actual `vertical-rope-spikes-ares-1` completes with **33,053 exact states /
23,502 completed frames / 30.901846 fps / 6,326,272 bytes**. Profile, audio,
residency, all four AV windows and all 55 enemy-health observations pass,
including 50 required health changes. All four images were inspected.

## Next cart diagnostic

A read-only host observer preserves every Cat state and input while identifying
the cart failure. Its trigger enables the fling cart and disables the rocking
cart, but the fling path stays at its starting limit. The converter currently
maps `dir_reverse` to the same message as `dir_backward` and omits authored
initial path direction. Read-only native inspection distinguishes the two
messages and confirms reverse negates the current direction; it does not set
backward. That is a separate next correction. The documented bounce-path sine
approximation also remains open; no cart fix is bundled here.

Candidate 23 remains
unchanged; full N5 remains open with **2/9** completed defaults.

## Reproduce the normal host continuation

After the pinned Python/SDK setup, convert and stage REC with scene and flat
room lighting, rebuild the host simulator, and use the complete native timing
trace. The fixture requires the CRUNCH and PREVENT observations for hatch state:

```sh
MR64_SCENE_LIGHTING=1 MR64_ROOM_LIGHTING=flat bash scripts/n64/assets.sh rec REC.LEV
bash scripts/n64/sim.sh build/n64/vertical-rope-sim.log
MR64_START_FIRST=1 MR64_LEVEL_NAME=rec MR64_ENTITY_NAMES=CRUNCH,PREVENT \
  python n64/tools/sim_feedback.py fixtures.cat_caves_n64_complete \
  build/n64/vertical-rope-inputs.bin --assets build/n64/fs/rec \
  --recording build/n64/fs/rec/recrec.bin \
  --dt-from build/native/cat-earned-complete-02/campaign.csv \
  --trace build/n64/vertical-rope-host.csv
```

Read the final fixture reason. The current route stops at the cart; a controlled
fixture failure with process exit zero is not completion evidence. Use fresh
output labels and serialize staging with other level work.
