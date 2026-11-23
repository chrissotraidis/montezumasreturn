# Movable force fields and collision ownership

Status: **Scoped movable-body implementation and normal Cat Caves exit verified
in ares.** Full N5 remains open. Normal-start exits are verified for 3/9 default
levels; that count does not establish full-game readiness. Candidate 23 is unchanged.

## Problem and implementation

The converter omitted ordinary `intelligent_actor` objects with a `null`
controller. Cat's balloon therefore stayed static. The first physical prototype
then collided with its own hidden BALLCOL and HANDCOL descendants; actual
contact diagnostics identify downward normals from those meshes, and the
unseeded normal route drove the balloon below the room.

Ordinary null controllers now use the existing movable integrator. Existing
pickup and timed factory dispatch takes priority; complete particle product
subtrees retain their separate particle backend. Movables receive enabled static
directional velocity/acceleration fields and event-bound dynamic acceleration.
Actors also honor their body's authored additional active rooms.

Owned collision queries exclude the physical owner's body and attached
descendants. Max and other objects retain those same solid colliders. Owner
identity is derived from event/body bindings on each integration call; no save
fields, collision radii or player position overrides are introduced. Existing
query callers retain their original behavior.

Force integration in this slice covers movable bodies. Native AI/corpse force
participation and the remaining force-field variants remain unresolved; this
is not an all-controller fidelity claim.

## Current evidence

Private artifacts live under `build/n64/diagnostics/cat-lava-20261122-1/`.

- All 172 host tests pass (`movable-all-tests-2.log`, 32.867 seconds). Final
  focused tests also cover pickup/timed dispatch precedence and nested particle
  ownership (`movable-focused-tests-3.log`).
- Actual MIPS `movable-probe-ares-1` passes force gates, velocity/dynamic fields,
  nested ownership, external collision and additional-room activity.
- Current C follows 40 seeded native balloon force responses: reported
  positions are exact and maximum velocity error is 0.00000549. This isolated
  response disables environment collision; it does not prove startup/contact
  fidelity. See `movable-native-response-fit-1.json`.
- Fresh Cat conversion matches all 101 binary/PNG files of the corrected
  prototype. Fresh Temple conversion retains all 20 accepted binary bundles.
  Fresh Spikes conversion retains all 19 accepted binary bundles. It uses
  scene lighting without experimental flat room lighting; its
  baseline does not support the latter's nonzero-normal requirement.
- Public ordinary Cat controls reproduce the tested prefix exactly. The
  controller fixes a measured Tony spacing dead zone, uses actual earned
  checkpoint recovery, and observes riser landings with the existing geometric
  tolerances. It changes only held inputs and copied observer telemetry.
- Actual `movable-cat-balloon-ares-1` retains **27,859 exact host/ROM states**
  over 27,858 normal inputs and **18,102 completed frames**. It catches and
  rides the balloon, then dismounts on the middle platform. The game itself
  ends this prefix with 30,900 points, 29 treasures, two lives, one death and
  0.60 health; the level-complete flag is zero.
- Actual average **29.779292 fps FAILS the 30-fps gate**. Footprint peak is
  **6,973,440 / 8,388,608 bytes**. Audio counters and residency pass, with zero
  clips/underruns/cache mismatches. Strict AV fails its silent opening window.
  All four actual raw PNGs (0/3733/9334/18026) were individually inspected;
  this is not continuous whole-scene rendering coverage.
- Three host reset/restores during the earned ride/dismount (26970, 27500,
  27800) preserve all 27,859 states. Each snapshot is 13,002 bytes. These are
  host checks, not actual Controller Pak evidence.
- Further normal host play now climbs all four risers, catches the balloon again,
  crosses the low beam and all four sliders, defeats all three Jaguars for
  15,000 points, and enters the authored ENDIT completion box. The public
  fixture waits for the actual complete flag below the earlier room-entry
  observation: **35,886 host states / 35,885 inputs**, ending with 45,900 points,
  29 treasures, two lives, one death and full health. The full actual
  `movable-cat-complete-ares-1` retains all **35,886 recorded states exactly**
  (zero tolerance), completes **22,119 frames**, and reaches the original
  completion flag. All **199 enemy-health receipts** agree, covering 183
  changes and eight initial samples across all eight named enemies.
- Full actual Cat averages **30.428347 fps** with a **7,346,176-byte** footprint.
  Profile/audio/residency pass; the strict AV check still fails its silent
  opening. All four raw PNGs (0/535/19650/22118) were inspected, including the
  Jaguar window and actual LEVEL COMPLETE screen. The earlier 29.779292-fps
  prefix failure and local-hitch requirement remain open despite this average.
  All four PCM windows contain 64,000 stereo frames with no clipping. Opening
  peak is zero; enemy/boss/exit peaks are 14,096 / 7,456 / 13,539. Informational
  per-window extraction preserves that silence without weakening the strict gate.
- Fresh actual Temple and Spikes retain all **26,526 / 34,836** recorded states
  and complete their ordinary routes. Profile/audio/residency/strict AV pass
  at **30.565051 / 30.961069 fps** and **7,251,968 / 6,408,192 bytes**. All eight
  PNGs were inspected and are byte identical to their preceding accepted
  captures. Temple also passes native room/score/kill/life-change order.

## Slider diagnosis and combat audit scope

A read-only contact trace retains all 29,875 states of the failed slider
experiment exactly. It identifies the north room wall at z=315.740, followed
by edge contacts with the moving platform. Following the platform north was
therefore the wrong input strategy. The public controller keeps the original
landing position south of the wall and boards on the observed returning cycle;
its original spatial landing tolerances remain unchanged. All four crossings
then pass, followed by the bosses and authored completion trigger in both the
host and the actual N64 replay.

`check_health_replay.py` now requires every selected host health change in
actual ROM telemetry, verifies additional receipts against the host, and rejects
ambiguous names, missing observations and nonfinite health. The current Spikes
run verifies 54 receipts covering 44 health changes plus five initial samples;
five repeated unchanged receipts are also checked. A negative control correctly
rejects using the short Cat balloon prefix to prove the later Jaguar fights.
This is host/ROM combat determinism, separate from native AI/damage fidelity.

A Cat-specific AV harness identifies Jaguar hits for its boss window. Rebuilding
the Temple and Spikes harnesses after that conditional addition preserves their
runtime ELF, filesystem and SDK-version payloads exactly. Whole ROM bytes differ
in debug symbols and the TOC cookie; `movable-shared-harness-payload-parity-1.json`
records that distinction. The tested ROMs are preserved.

## Remaining full-game work

The new engine behavior, actual MIPS probe, three full normal routes, unit tests,
conversion parity, native bounded response and host ride restores establish this
slice's scope. Strict Cat opening AV, its slower prefix and local hitches,
broader native contact/rope/AI/corpse/field fidelity, current-asset earned Cat Pak,
assembled campaign/menu/ending, the other six defaults, alternates/WATERB,
bonuses and secondary/hardware gates remain open. No new owner candidate or
release is claimed. Continue the Cat performance/field requirements before
claiming whole-level polish; the next unconverted campaign default is Lair.
