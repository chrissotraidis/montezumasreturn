# Land punch interruption

The previous controller forced every accepted land hit into recovery. Read-only
native observations show that a nearby punching enemy can take damage while
continuing its attack. `STUN_WHILE_PUNCHING` explicitly requests interruption;
the audited native parser defaults it to false. This slice applies that authored
choice through the portable controller's existing attack context.

Shared Temple and Spikes gameplay regressions pass. No new owner build is promoted.
Candidate 23 and the two completed default-level count are unchanged.

## Implementation and limits

Combat recipe bit 8 retains the authored land interruption override in the
existing 16-byte record. The loader accepts previous flags and rejects a flyer
(delayed damage) recipe carrying the land override. During an existing walker
attack cooldown, with no lurk/stun timer and a target within reach, the strike
applies damage without forcing HIT unless the override is set. Ordinary HIT
immunity and delayed flyer damage retain their previous behavior. No actor,
snapshot or Pak fields are added.

This maps an observed native rule onto an approximate controller. It does not
reconstruct the native state machine, HESITANT/navigation behavior, collision
contact or impulse generation. In particular, current attack cooldown is not an
exact native animation/state clock. No position clamp, enemy kill, scripted
damage or camera override is used.

## Native reference

Private evidence root: `build/n64/diagnostics/cat-lava-20261122-1` in the isolated
`temple-seam-20261120-1` worktree. `tony-native-hits-1` uses the ordinary Cat Caves
start and completes the first-key reference route. Its first Tony fight has 11
health applications. The scoped read-only strength/phase audit retains 15
pending-hit changes and a maximum strength error of 0.00000006; HIT suppresses
two pending receipts. The full-trace generic checker failed on an unmatched
health decrease; only the explicitly scoped first-fight audit passes.

Native state dispatch indexes `state >> 1`: PUNCH is state 8, HIT 16 and DIE 18.
Earlier raw table-index labels must not be interpreted as those state numbers.
The portable contact impulse remains different even where the supplied-impulse
damage operator agrees. Same-key replay from a divergent native opening is not
a controlled actor comparison and remains a retained failed experiment.

## Current execution evidence

- All 152 host tests pass after the final fixture changes (28.313 seconds). The focused
  controller probe exercises continued punching, explicit interruption and a
  lurk timer; converter tests cover default/false and true authored values.
- The original Cat feedback route defeats Tony and earns 4,000 points. Its actual
  N64 prefix matches all 4,345 host states exactly, with 2,247 completed frames
  and four individually inspected captures. Audio and residency pass. It measures
  **29.2367 fps / 5,670,912 bytes**, so the 30-fps requirement fails. Its short scope
  also fails full-level completion/sampling gates; opening silence is not an AV
  acceptance pass. It stops at the third stalactite.
- Ordinary controller adjustments clear the stalactites and defeat RPKING. A
  passive-key observer adjustment then guides Max to the generated key and earns
  **6,600 points with 80% health**. The chamber-exit assertion still fails because
  CRUNCH remains enabled. Actual N64 replay matches **7,210 states exactly** and
  retains **3,868 completed frames / 5,900,288 bytes**. Audio/residency pass, but
  **29.022417 fps fails** the 30-fps requirement. The full profile remains unpassed
  for this incomplete prefix, and its silent opening fails the strict AV gate.
  All four raw PNGs were inspected; they are quarter-prefix samples, not a key
  pickup or exit capture.
- Fresh adaptive Temple completes with 12,700 points and two lives. All 28 room
  transitions, 14 score changes, four kills and the life change match the native
  event reference. Actual N64 replay retains **26,196 exact states / 13,316
  completed frames**, **30.726275 fps / 7,276,544 bytes**. Profile, audio, residency
  and four AV windows pass; all four actual images were individually inspected.
- Fresh adaptive Spikes completes in the host: **33,065 states**, 18,000 points,
  22 treasures, two lives and 82.74% health. All five enemies are defeated.
  `fixtures.spikes_n64_combat_recovery` reproduces those states and input bytes
  exactly. Its ordinary controls observe forward hammer clearance, retry the
  second-pad jump and keep distance during the skull fight. The previous fixed
  recordings fail after the combat change; they are not exact regression passes.
  The previous 19,500-point/23-treasure run revisited pickups after another death.
  Actual N64 replay retains all **33,065 states exactly**, **23,509 completed
  frames**, **30.868081 fps / 6,313,984 bytes**. All 55 emitted enemy-health
  observations match, including 50 required health changes. Profile, audio,
  residency and all four AV windows pass; the four actual images were inspected.
  The first audit selected the default Temple completion label and failed that
  check; selecting the existing direct-level completion argument passes without
  changing any thresholds. The retained skull-arena image has dark enemy body
  rendering. Native `spikes-earned-01/frame_105000.ppm` shows gray textured limbs
  while N64 `frame-22667.png` has black limbs. These are different poses, so this
  is a concrete visual follow-up rather than a matched-pixel comparison.
- Nine host reset/restores preserve snapshot bytes, body/draw frames and entire
  replay states exactly. Temple uses ticks 24146/24400/25000; Spikes
  585/23000/31400; Cat 1000/1100/6000. Records range from 12,634 to 14,117 bytes.
  These are host checks, not new physical Controller Pak evidence.

## Next requirement

The generated key's authored `pickup_actions` reopen the blade paths and disable
CRUNCH. The converter currently omits that action list even though pickup
correctly awards points and fires the runtime trigger list. Implement that
normal conversion path next, with explicit handling of unsupported mixed lists.
The host's passive-key `active` field currently reflects AI awake status; its
observation also needs a precise contract. Do not remove the blade assertion.

Full Cat completion, continuous-fireball rendering/audio and resource policy,
BALLYUP's axis-radial force, a texture fallback, broader visual fidelity and full
N5 remain open. No full-game or hardware acceptance follows from this slice.
