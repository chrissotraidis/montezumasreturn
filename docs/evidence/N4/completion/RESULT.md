# N4 completion audit

Status: **PASSED — N4 complete in ares, 18 November 2026.** This audits sections 3 and 7 of
[N64_GOAL_LOOP](../../../N64_GOAL_LOOP.md), ending the authorized N0–N4 run.
Final milestone [PR #40](https://github.com/chrissotraidis/montezumasreturn/pull/40)
records the merge. N5 requires Chris's new go-ahead.
Engine `3e40560`, final runner `f93c081`;
MacBook Air M2/macOS 27.2.1, ares 148, pinned libdragon/Tiny3D/toolchain.
Disc SHA-256 remains
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All game-bearing artifacts remain private/ignored; only new engine/tools,
source metadata and text evidence enter Git. No translated/decompiled
original source was copied.

## Required proof coverage

| Requirement | Evidence and result |
| --- | --- |
| Clean conversion/build, deterministic inputs and size | `final-n4-baseline` passes clean conversion/build of fourteen deterministic bundles/music/effects and all seven ROMs; final AV rebuilds Temple from the immutable disc extraction. |
| Unattended boot and original event order | `final-n4-av` and `undefined-death-temple` pass 26,421 exact host/ROM states, all 28 native room transitions/14 score changes/four kills and the PLACE hat loss. SEEYA reaches 12,700 points/eight treasures/two hats/one death. |
| Rendered original geometry, textures, objects and animation | [Initial converted rooms](../../N1/temple-convert/RESULT.md), [429-object census](../named-objects/RESULT.md), [69,435 native joint samples](../native-animation/RESULT.md), and [390 actual matrices/twelve death captures](../undefined-death/RESULT.md). Four final AI/PNG windows pass and were visually inspected. |
| Original movement and N64 pad mapping | Five [N3 routes](../../N3/max-segments/RESULT.md) pass in the final baseline; resumed host whole recording remains 63/125. [Final live-loop pad/menu/restart fixtures](../final-pak-controls/RESULT.md) pass; physical controllers remain separate/NOT RUN. |
| Pickups, triggers, ropes, drums, wake/checkpoint and completion | Full native event-order proof, [nested pickups](../nested-pickups/RESULT.md) and [complete Temple actor route](../rom-actors/RESULT.md). Behavior and limits are documented in [physics](../../../N64_PHYSICS.md) and [actors](../../../N64_ACTORS.md). |
| Enemies, damage, death and restart | [Directional strikes/recovery](../strike-response/RESULT.md), [fire](../fire-damage/RESULT.md), [factories](../factory-lifecycle/RESULT.md), [feathers](../feather-factories/RESULT.md), [depth](../body-depth/RESULT.md), [eagle animation retention](../undefined-death/RESULT.md) and final restart pass. All 76 actual combat records are exact; native strength/phase checks remain distinct from portable determinism. |
| HUD, original room music and effects in captures | [Final menu/HUD captures](../final-pak-controls/RESULT.md), [music](../room-music/RESULT.md), [effects](../sound-effects/RESULT.md), [factory audio](../factory-sounds/RESULT.md); four final actual AI/PNG windows pass. |
| Controller Pak earned progress and fresh-process continuation | [Final SV05 proof](../final-pak-controls/RESULT.md) passes: 13,468-byte earned checkpoint, exact full writer/2,421-row reboot, unchanged read-only Pak; current-asset failure/sentinel/menu fixtures pass. |
| Current/direct-neighbour payloads, 8 MiB and 30 fps | [Residency design/proof](../room-residency/RESULT.md) passes. Final proof passes at 30.2960 completed fps and 5,650,432 bytes including recorder/stack reservation. |
| Secondary emulator checks | [Checked failures/unavailability](../secondary-final/RESULT.md): final ParaLLEl CPU/backend failure, Mupen no retained image, no established official macOS simple64 build. Compatibility is not passed. |
| Current evidence/status, merged main and next N5 task | This completion record, TEST_MATRIX, STATUS and resume plan name the N5 stop boundary; merged under the milestone PR policy. N5 has not started. |

## Final integrated measurements

`final-n4-av` passes the unchanged 30 fps/8 MiB gates on source `f93c081`.
All **13,218 submitted frames actually complete**, with 13,218 completion
measurements and exactly four retained-image waits. Elapsed time is
**436.295653 seconds**, **30.295970 fps**. The final queue is drained before
reporting. No failed serialized or earlier production result is relabelled.

Conservative recorder-inclusive footprint is **5,650,432 / 8,388,608 bytes**:
static image end 556,584, arena peak 4,874,712, observed live allocation peak
4,926,344 and 65,536 reserved stack bytes; 5,341 allocation calls. The reserved
stack is not a measured high-water. All 28 cache-set changes and 13,246
frame-boundary prune audits pass. Raw payload peaks are room 59,936/196,608,
model 109,760/327,680, curves 261,776/262,144 and sprites 95,288/262,144 bytes.
Retained combined peak is 288,840 bytes. Logical activity and the existing
collision primitive/order are preserved.

Logic averages 9.914 ms/worst 59.389; draw submission averages 12.403 ms/worst
69.658 (tick 13,830). RDP completion latency averages 0.303573 ms/worst 2.906,
overlapping CPU work. Maximum sampled deadline backlog is **14.552059 seconds
at tick 5,000**, and final elapsed exceeds recorded stage time by 6.739073
seconds. These local hitches remain visible despite the passing full-run
average. The 1 ms coprocessor sampler retains 436,295 samples, maximum gap
1.209 ms; unsupported busy-counter timing remains null.

Four actual opening/enemy/boss/exit windows each retain 64,000 stereo AI
frames at 31,995 Hz and a completed framebuffer. All four images were visually
inspected and are pixel identical to the residency proof's corresponding
windows; the twelve death views separately cover changed eagle poses. Actual
AI output totals 14,034,944 frames, peak 20,065, RMS 1,711.8095, with zero
clipping/starvation. The coherent-read audit compares 30,720 values with zero
mismatches across 27,412 processed buffers. Sample-generation positions and
frame metadata are retained; queue latency prevents a sample-exact screen/
audio synchronization claim. Music/effect order gates pass.

The 4,980,736-byte ROM has SHA-256
`b479376b1d107b1a47811d3733c7c49216c515f333be2c093a940b9d093127ef`.
A verified copy, private hashes/manifests, captures, pacing rows and reports
remain in `build/n64/campaign/final-n4-av/`. The complete controller recording
remains SHA-256
`83e42b6e7d05616462f957a0dc46ea17b9079bd424cf00d645d9fcca574fa1c5`.

`final-n4-baseline` passes all seven ROMs, fourteen deterministic bundles,
music/effects and N3 routes 5/5. The whole host recording remains 63/125,
median error 0.1574/p90 1.9501, matching the resumed baseline. Three movement
routes have zero floor fall-through, averaging 22.153/29.161/16.327 ms, worst
32.173/32.899/31.164 ms. The legacy object walk renders every tick and beyond
the production residency set: **37.731 ms average/61.150 ms worst**, heap
1,374,992, two events, zero floor fall-through. This remains a reported
diagnostic regression, not the production completed-frame gate.

The final feather regression `final-death-feathers` passes 5,001 exact game
states and 19,878 particle records within 0.000001, with 39 births/expirations
and peak 22. The changed eagle death pose therefore retains the bounded
factory/particle behavior. Forty-four host/synthetic tests pass; fifteen SV05
host restores include the six eagle death phases and preserve all joint/draw
frames and the complete replay exactly. Synthetic tests are not substituted
for actual gameplay evidence.

## Scope and remaining limits

This is the accepted ares Temple milestone, not a full-game or hardware claim.
The original AI navigation/orbits/role choices and Max limb contact/recoil
remain approximations, explicitly reviewed in N64_ACTORS and the strike/eagle
evidence. Native event order, native joint/response checks and exact portable
host/ROM determinism are distinct claims. Native pixels/trajectories, global
RNG/PCM identity, physical controller/accessory behavior and physical N64
performance are not established. The HUD/font is an N64 adaptation.

The timing gate is a full-run average; local hitches, deadline backlog and
the legacy short-walk regression remain explicit. RSP activity is sampled,
RDP completion latency overlaps CPU work, and the emulator's nonmonotonic busy
counter cannot establish GPU busy nanoseconds. The memory bound includes the
recorder and a reserved stack; it is not a measured stack high-water.

Music's whole-disc size audit is 19,352,920/20,000,000 bytes and PCM effects
12,854,628/14,000,000. Temple fits the 64 MB cartridge cap. Other-level content
allocations remain estimates; N5 must audit special MIDI effects/metadata and
the assembled full-game cartridge. No other-level support or movies are
added by those size inventories. Secondary compatibility remains unresolved.

## Reproduce and stop boundary

Use the SDK/private-Python environment in [N64_RESUME](../../../N64_RESUME.md):

```sh
python3 -m unittest discover -s tests
bash scripts/n64/temple.sh <fresh-label> n4_depth_temple
bash scripts/n64/pak.sh <different-fresh-label>
bash scripts/n64/controls.sh <different-fresh-label>
bash scripts/n64/particles.sh <different-fresh-label>
bash scripts/n64/temple.sh <different-fresh-label> n4_av_pipeline
bash scripts/n64/check.sh <different-fresh-label>
```

After Chris authorizes N5, the first task is to establish the next level's
native reference, convert `t2` and add/verify its initial viewer before
extending gameplay/progression. Its first converter command is
`bash scripts/n64/assets.sh t2`. **Do not execute that N5 step without the new
go-ahead.** Menus, remaining stages/bonus rounds, progression/ending and movies
belong to N5. PadMint/release work still needs its separate authorization.
