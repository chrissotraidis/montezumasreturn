# Grounded walker support and the HDKEE guard

19 November 2026. N5 component; full T2 and the full-game goal remain open.

## Failure and change

`build/n64/diagnostics/t2-after-boojump-profile-20261119-1` reaches the HDKEE
bars, reverses BOOJUMP/SKALLEY2 and returns to the guard. The direct-pursuit
walker has already walked into the southern stairs/pit: below Y=-10 at tick
12,197, then below -62,000 with all twelve health at the combat timeout.
The native guard remains on the upper floor and can be defeated.

Grounded walking now checks geometric support ahead before applying its
own steering. Lookahead is radius + desired step + braking distance; the
floor segment allows half a radius up and one diameter down. Missing support
can select a supported horizontal component or brake normally. Static grids,
two-sided walkable triangles and enabled moving/streamed model or sphere
bodies share this query. It does not clamp positions or rescue fallen actors.
Stun/strike recoil, airborne movement, corpses, flyers and movable products
retain their existing physics. Asset and SV05 layouts are unchanged.

This remains an explicit navigation approximation. Land AI 2.6 AREA_PLANE,
authored jumping, dodge and route-search states are not implemented. No
original-derived code was added to the engine. Private property studies are
in `build/n64/inventory/t2-guard-navigation-props-20261119-1.json`.

The portable input fixture dives inside WORKS before approaching the rim
button, waits for the observed south-spike phase, follows an elevated guard
with normal jump inputs, and budgets the key approach from its actual fight
position. The north-corridor return also completes its waypoint when the
original fixed duration undershoots. These are ordinary controller actions;
there are no actor edits, teleports or synthetic key grants.

## Evidence and reproduction

Use the private Python environment and Xcode SDK from N64_RESUME, then run
`bash scripts/n64/guard.sh <fresh-label>`. The component begins at normal T2
entry and ends in FUNNEL after earning the guarded hidden key and returning
through the raised bars. It is separate from campaign assembly.

The first actual ROM proof is
`build/n64/level-runs/t2-guard-final-20261119-1`: 16,322 exact player states,
16,322 guard position/health rows matching four-decimal host telemetry within
0.000051, six host restores, and an actual 17,598-byte mid-fight
snapshot/reset/load/rewrite at tick 15,422. All 38 captures were inspected
through four contact sheets. Room geometry, the living guard/weapon,
damage, defeated guard and raised-bar return are visible. This first proof
checks hidden-key removal on the host; direct ROM inventory telemetry is
added to the final proof below.

The final proof, `build/n64/level-runs/t2-guard-final-20261119-2`, repeats
all 16,322 exact player/swim states, matching guard rows within 0.000051,
and 81,610 puzzle-target rows. It adds
114,254 exactly matching inventory counts. HDKEY1 changes 0→1 at tick 10,434
(WELL) and 1→2 at tick 16,027 (HDKEE); the actual ROM therefore proves the
second key, alongside the host object's enabled-state transition. Six host
restores at 1,450/7,355/10,400/15,400/16,000/16,200 use 17,598–17,604 bytes;
the last occurs after the guarded key. The actual ROM again restores a
17,598-byte damaged, living guard at tick 15,422 and continues through its
defeat. Asset binaries match the first run exactly. All 38 final captures
were independently inspected through `frames-1.png` through `frames-4.png`.

The final state is FUNNEL at stage 354.017181, 10,500 points, eleven treasures,
three lives, no deaths, 0.1 health and full air. Audio measures 9,456,128 frames,
peak 14,459, RMS 1302.7608, zero clipping/underruns and zero mismatches in
61,440 audited samples. The 4,358,144-byte private ROM SHA-256 is
`ece61132a9cd384616a3db879f7d273b6651d20c35a92abc8823056fc1b6731f`.
This diagnostic run does not prove a frame-rate or full-memory gate.

The native comparison retains `build/n64/ref/t2-native-full-20261118-1` (its
later ESCAPE failure remains a failure). SKG_GUARD reaches health zero at tick
16,921; the portable guard does so at tick 15,818. Native minimum Y is
-0.750336587; portable is -0.762298. Alive XZ bounds are native
X=65.2168961..77.0602036, Z=29.9582577..31.6454391, portable
X=66.9824..77.0857, Z=30.1236..31.4501. The comparison is in
`build/n64/inventory/t2-guard-native-comparison-20261119-1.json`.
These are independently steered fights, not trajectory or damage parity.
The checker uses a radius-wide upper-floor band to reject the former fall;
that diagnostic band is not a native trajectory tolerance.

Shared-engine regression:
`build/n64/campaign/t2-guard-temple-20261119-2` passes 26,321 exact host/ROM
states, native room/score/kill/life order and regeneration. It finishes SEEYA
with 12,700 points, eight treasures and two hats after one death. Twelve late
captures, including Gog's approach/combat/defeat and the finish, were inspected.
`build/n64/t2-guard-tests-20261119-2.log` passes 64 tests. The new synthetic
probe covers ledge avoidance, returning toward support, external recoil off
the ledge, two-sided slopes, vertical grid extent and scaled/offset/rotated
streamed moving-body support. This does not establish the N5 performance gate.

## Retained failures and remaining work

The early support query used an incorrectly narrow grid reach and could miss
a slightly embedded floor; the new vertical-grid test catches it. Early
trials also stalled Gog; the accepted query matches the
collider's two-sided faces and allows his downward step. The failed Temple
run remains `t2-guard-temple-20261119-1`. Diagnostic guard runs 1–12 preserve
rim approaches, fixed spike timing, a plinth fight, corridor undershoot and
key-approach duration failures. They are not passes of the final implementation.

The longer final host route earns the key and returns through the bars, then
stalls at the FUNNEL-to-ELBOW return near (79.505, 0.129, 22.733), tick 16,494:
`build/n64/diagnostics/t2-guard-support-20261119-12`. Native launches near (76.19, 2.52, 22.55), then reaches ELBOW. A new source
inventory finds two FUNNEL bumpers whose BASEFILE/shape/response are inside
OBJATTRIBS wrappers; the current converter does not recognize these roots.
See `build/n64/inventory/t2-funnel-all-objects-20261119-1.json` and
`t2-funnel-native-transition-20261119-1.json`. Investigate wrapper parsing next.
The axis-radial force-field warning remains a separate open requirement. Moving bumper
activation, texture triggers, inventory UI/BODY_FADEAWAY, level-specific
surfaces, full T2 Pak capacity and all remaining N5 campaign/UI/assembly/save/
performance/secondary-emulator/hardware gates remain open.
