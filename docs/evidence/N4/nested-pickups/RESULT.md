# N4: nested pickups and the level-complete event

Host event comparison passed on implementation `3401571`. N4 is not passed;
the ROM still uses the earlier walk test until the following slice.

Hypothesis: the missing 2,500 points are five DRUM pearls omitted because
the converter only compiled top-level pickups. Compiling nested pickups,
resolving their body frames at runtime, and handling SEEYA's bare `TYPE GAME`
action should let the host route finish with the native 12,700 points and
an explicit level-complete state. Changes: `mr64events.py`, `events.c`,
`actors.c`, the host trace and N64 route fixture.

Baseline on `c5c37a7`: `build/n64/setup-temple.csv` finishes at tick 26,384
in SEEYA with 10,200 points. Native `temple-full-2/campaign.csv` reaches
12,700; its five 500-point DRUM changes occur at ticks 18,048–18,109.
The setup regression passed all ROMs in ares 148, five N3 routes and
63/125 host segments before engine changes.

Pass check for this slice: the complete host route reaches state 4 in
SEEYA with 12,700 points; room, score and kill ordering are compared with
the native run; repository N64 checks still pass. ROM actor gameplay is
the following slice and is not proved by this host check.

## Experiments

- Adding nested pickup records without the DUMMY parent frames reached
  state 4 but only 11,700 points (`nested-temple.csv`).
- Keeping the invisible parent frames and sampling each pickup body's
  animated centre reached 12,700 (`nested-temple-2.csv`), but the order
  failed: four DRUM pearls and an extra TREASURE pearl. Equal final scores
  alone do not pass this check.
- Using the unanimated object centre reached 14,700
  (`nested-temple-4.csv`): six DRUM pearls and three extra TREASURE pearls.

Next experiment: capture the native DRUM and TREASURE objects during the
same full reference route, rather than tune a radius or route to the final
score. Private run: `build/n64/ref/nested-pickup-native`.

## Measured fix and result

The fresh native run reached the original finish at tick 26,097 with
12,700 points. Its entity trace confirms animated pickup centres and
0.5-unit pearl spacing under scale-2 DUMMY parents. Child origins now use
the parent's unscaled frame. The route waits for the measured pearl phase
before the first drum takeoff, and aims at EAGLEX2 first during combat.
Only controller keys drive Max.

The final host trace (`nested-temple-7.csv`, entities in
`nested-entities-7.csv`) reaches state 4 at tick 26,169 in SEEYA with
12,700 points. `build/n64/nested-order.json` passes all four checks:

- all 28 room transitions in the same order;
- all 14 score changes in the same rooms and order;
- deaths: EAGLEX2, EAGLEX1, WATGEO, GOG;
- level-complete state in SEEYA with the native score.

The diagnostic pickup log confirms the same DRUM pearl identities and
order: second, first, fourth, fifth, sixth. The checker rejects the old
10,200-point run and the intermediate 12,700-point run with reversed bird
kills (`nested-reject-baseline.json`, `nested-reject-kill-order.json`).
All ten format tests passed. `bash scripts/n64/check.sh nested-pickups`
passed every ROM in ares 148, five N3 routes and 63/125 host segments.
The N4 walk test completed all 5,013 frames with no fall-through, 16.327 ms
average frame time, 33.805 ms worst frame, and 2,970,136 bytes heap used.
Its captured frames remain in `build/n64/runs/nested-pickups/n4_walk/`.

Reproduce from the repository root after conversion:

```sh
export PATH="$PWD/local/n64/venv/bin:$PATH"
export SDKROOT="$(xcrun --sdk macosx --show-sdk-path)"
bash scripts/n64/assets.sh t1
bash scripts/n64/sim.sh build/n64/nested-sim.log
MR64_EVENT_TRACE=1 MR64_ENTITY_NAMES=SOUTHBRIDGE,NORTHBRIDGE \
  python3 n64/tools/sim_feedback.py fixtures.temple_n64 build/n64/temple.bin \
  --trace build/n64/temple.csv --entities build/n64/temple-entities.csv \
  --dt-from build/n64/ref/temple-complete-1/campaign.csv
python3 n64/tools/check_campaign.py \
  build/n64/ref/temple-full-2/campaign.csv build/n64/temple.csv \
  --reference-entities build/n64/ref/temple-full-2/entities.csv \
  --actual-entities build/n64/temple-entities.csv
```

Input disc SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All converted data, traces, logs, frames and builds remain ignored.
Remaining differences include timing, actor motion and damage; this event
comparison does not establish their fidelity or ROM gameplay.
