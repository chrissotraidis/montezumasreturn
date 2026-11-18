# N4 — moving flame damage and scared-controller defense

**PASS for flame contact and the complete-route regression. N4 remains
partial.** Native fire loss is explained by an oriented point-in-box test
at the ten physics substeps. Scared navigation also retains a close-range
attack; the earlier blanket attack restriction was too broad.

## Inputs and reproduction

Implementation and tracked contact fixture: `b64749e`. MacBook Air M2
(Mac14,2), macOS 27.2.1, ares 148 and the pinned normal libdragon/Tiny3D
SDK. U.S. V1.29W disc SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Use the private Python environment/Xcode SDK in N64_RESUME.

```sh
MONTE_ENTITY_AI_STATE=1 MONTE_ENTITY_MATRIX=1 \
  MONTE_ENTITY_ANONYMOUS_ROOM=NGCAVE python3 scripts/verify_native_feedback.py \
  build/n64/ref/torch-fire-native-matrices \
  --route scripts/fixtures/torch_replacement.py \
  --entity-ids 'PLAYER,GCGEORGE*,GFACT*' --clock-step 8 --seconds 85 --close-on-stop
MONTE_ENTITY_MATRIX=1 MONTE_ENTITY_ANONYMOUS_ROOM=NGCAVE \
  python3 scripts/verify_native_feedback.py build/n64/ref/torch-fire-contact-1 \
  --route scripts/fixtures/torch_fire_contact.py \
  --entity-ids 'PLAYER,GCGEORGE*' --clock-step 8 --seconds 65 --close-on-stop
python3 n64/tools/check_fire_reference.py \
  build/n64/ref/torch-fire-native-matrices build/n64/assets/t1
python3 n64/tools/check_fire_reference.py \
  build/n64/ref/torch-fire-contact-1 build/n64/assets/t1
bash scripts/n64/fire.sh fire-contact-committed
bash scripts/n64/temple.sh fire-zone-temple-complete
bash scripts/n64/check.sh fire-zone-baseline
```

The native probes rebuild an isolated writable reference, read its state
and issue keys only. The shared contact policy follows an observed flame
position, allows at most five real kick inputs and stops after six small
health-loss ticks. It never injects positions, damage or outcomes. Native
shutdown can leave one additional physics sample in the CSV after the
controller stops; the independent check includes that real sample.
All assets, matrices, traces, frames, PCM and ROMs stay ignored/private.

## Native evidence and correction

The replacement fight loses 0.284559071 health, but it is **not all fire**:
44 fire-loss ticks total 0.184559047, and a separate tick 1,460 loses
0.100000024 while the target is in native attack state 8. That hit matches
the authored close-range damage. The passive retreat test's lack of hits
did not establish that a scared controller can never attack. The engine
now keeps its existing data-driven close-range attack/cooldown while
retaining scared retreat; the passive probe still loses no health.

The independent checker loads the compiled box, parent visual scale,
HEALTH_PENALTY and scared-controller damage. It compares actual native
flame matrices with linearly interpolated player endpoints over ten
substeps. Inherited visual scale must be stripped: using the flame's
0.15 model scale predicts no fire contacts, while an axis-aligned world
box gives false positives. The oriented, unscaled-parent box predicts
**43 of 44 fire ticks exactly; all 44 within one substep**. The maximum
health-quantum residual is 1.21e-7. Linear interpolation of sampled
endpoints is an explicit approximation, not native AI trajectory proof.

The dedicated contact run has seven actual loss ticks, all predicted
exactly, totaling 0.024001002 health (maximum quantum residual 2.79e-7).
It retains three hats, score zero and 84 total treasures. Six ticks meet
the controller's stop condition; the final native shutdown sample is
included in that seven-tick measurement. Native and portable navigation/
animation paths and tick durations differ, so final health values are
not claimed to match between those separate feedback runs.

## Portable implementation

MR64EV02 extends each event object from 72 to 76 bytes with the authored
HEALTH_PENALTY. Its player-activator bit follows ACTIVATORS; an empty list
keeps the native default player behavior. The converter retains otherwise
invisible damage-zone frames. Temple has two such player-damaging zones,
both inherited from the torch flames, with rate 0.15 per second.

The player asks the event volumes at each of its ten physics substeps.
The test transforms Max's position into the oriented zone's frame, strips
the parent's visual scale and preserves the zone's own nonuniform scale.
Distinct overlapping zones add their rates. Disabled ancestors suppress
their children. Rope motion samples its completed frame with the frame's
elapsed time. The existing surface-contact damage remains separate.
Damage counters are diagnostics; player health and all existing enabled/
progress fields retain the save path. Factory removal timing still needs
its own lifecycle implementation.

Only the diagnostic attachment-entity option exposes visible joint
children to host feedback; ordinary platform fixtures retain their prior
geometry list. The fire fixture reads real flame coordinates on both
engines and uses the normal controller input path.

Twenty-eight tests pass. The synthetic damage probe checks rotation,
inherited-scale stripping, own nonuniform scale, additive volumes,
non-player filtering, disabled ancestors, ten actual player substeps and
one scared-controller attack followed by its cooldown. It uses invented
rates and geometry, separately from the native evidence above.

## Actual ares contact proof

The committed probe replays 953 inputs and matches **all 954 host rows
exactly** at recorded precision (tolerance 2e-6). Both engines report
**60 damaging substeps and 0.0144000 health lost through zones**. Max ends
at health 0.9856 with three hats, score zero and the guard still alive.
The close contact frame and HUD were inspected. Audio has 464,384 AI
frames, peak 13,004, RMS 1,705.1465, zero clipping/starvation and 47 effect
cues without steals/rejections. End heap is 3,076,144 bytes. Unpaced logic
averages 7.266 ms (worst 39.059), draw 13.733 ms (worst 24.138).

Fire ROM SHA-256:
`4c0f2b8e6fc70d96b848ede36a1d3b801f63fa9230df9adc15c46edbd140b394`.
The proof's hashes.txt records fresh input/bundle hashes. The earlier
uncommitted `fire-contact-initial` run agrees; the passive
`fire-zone-retreat-regression` still passes its 1,251 rows and no-injury
assertion after close-range defense is restored.

## Complete route

All **25,785 host and prior ROM rows match exactly**. Native room/score/
kill/life ordering, regeneration, thirteen music requests and fifteen
pickup-cue bindings pass. The route never enters a fire volume: its zone
counter is zero, as expected from its native no-injury cavern passage.
SEEYA state 4 retains 12,700 points, eight treasures and two hats after one
death. The total stays 84; the initial census and native constructor
attachment checks still pass with the new event stride.

Full ROM SHA-256:
`070dd8a55096b604b1e4aacd757113b611cb0313dd7a6f6c95995bfb6c8ae6b1`.
Full audio: 12,587,520 AI frames, peak 26,877, RMS 1,673.2056, zero clipping/
starvation. Effects: 952 played, twelve steals, zero rejected. End heap:
3,293,504 bytes. Verbose unpaced logic averages 9.455 ms, worst 83.265;
draw averages 10.438 ms, worst 41.337. These are not paced fps or heap
high-water measurements; the final integrated profiling run remains.

The fresh seven-ROM `fire-zone-baseline` passes eleven deterministic
bundles plus streams, N3 5/5 and host 63/125. Its short N4 walk averages
16.725 ms, worst 45.122 ms, with 3,016,936-byte end heap. That outlier is
explicit; it does not establish sustained 30 fps in every room.

## Remaining work

Factory PRODUCE execution, corpse/removal timing and recursive child
lifetime, the produced gem, AI phase review, room residency, final
integrated AV/Pak/restart proofs, secondary emulators and completion audit
remain. The current immediate death disable suppresses descendant damage;
the factory slice must retain the native death-animation lifecycle before
removing the old object and producing its replacement. N4 is still partial.
