# Halls boss projectile timing in the native reference

A headless run of the private native port entered the normal Halls in WSTART, placed the cross and both cubes, defeated Montezuma, collected his key and returned to the WSTART exit. The exit trace recorded tick 32,331, 31,500 points, three hats and 17 treasures. The current Halls controller shares the Cat fight timeout helper used by its inherited fight routine. The existing [native campaign reference](../../M7/campaign-chain/RESULT.md) records the same normal exit.

The boss script selects three throw actions. DIZZY and EXPLODE share the MSHOT animation, which sets mode 681 on frame 24. Their action lists target different factories (MFACT and MEXFACT). MCREATE sets the same mode on frame 15 and its action list targets MGFACT to produce MGEORGE. The next gameplay tick after crossing the specified frame matched each observed projectile birth in the boss room.

| Layout | DIZZY | EXPLODE | MGEORGE | Observed births |
| --- | ---: | ---: | ---: | ---: |
| WOOD | 3 | 3 | 1 | 7 |
| WOODX | 4 | 4 | 1 | 9 |

The clip and frame establish the release time. Distinguishing the two MSHOT projectiles requires the selected throw action. A Halls cartridge implementation still needs to preserve that selection, execute its timed action list, and reproduce these births during play.

Run the existing native feedback fixture with the Halls completion controller, direct WOOD entry, an 8 ms presentation clock and the normal Halls entity list augmented with DIZZY, EXPLODE and MGEORGE. Set MONTE_ENTITY_CLIP_IDS=MBOSS. Then run the source checker against each private entity trace.

```sh
python3 n64/tools/check_halls_throw_frames.py local/retail-us/DATA WOOD path/to/normal/entities.csv
python3 n64/tools/check_halls_throw_frames.py local/retail-us/DATA WOODX path/to/alternate/entities.csv
```

These runs provide native reference data for the N64 conversion. Physical playtests remain pending.

## Projectile lights between the produce message and birth

The two projectile factories can receive a light fade in the same event list that requests production. The factory now reserves the pending projectile's light state. Its fade becomes active when the actor is born. An unrelated dormant slot ignores the broadcast, and removing a projectile resets its light. The host and N64 component cartridges exercised the production event dispatch, factory drain and scene light controller with private native telemetry supplying the message tick and projectile position.

| Native layout | DIZZY / EXPLODE births | Authored fade commands | Fraction and rate comparisons | Largest absolute error |
| --- | --- | ---: | ---: | ---: |
| WOOD | 3 / 3 | 22 | 2,384 | 0.000000477 |
| WOODX | 4 / 4 | 31 | 4,271 | 0.000000477 |

The normal comparison spans 3,375 consecutive ticks around the boss fight. At tick 29,292 Max lost a hat. The native row reports the new life’s reset timestep after the light had already advanced with the previously scheduled 24 ms. The normal fixture uses the preceding campaign row's scheduled timestep throughout. The alternate comparison spans all 4,838 ticks. Both cartridges matched light activation, position, fade target and fading state for their recorded generations. The probes run without rendering. Ordinary boss behavior and the full playable Halls exit remain open.

Use n64/tools/halls_light_fixture.py with --observed-fades and --layout WOOD or WOODX. Place its output in FS_ROOT/halls-light, build n5_halls_light.z64 and run the result under ares. The original runs need projectile positions, light world frames, light controller telemetry and consecutive campaign rows. Private evidence is under build/check in the halls-fade-timing worktree.

## Selecting the throw

An opt-in native trace reads the boss controller's queue cursors, pending
commands, selected throw, action phase and timer. The queue has six circular
slots and keeps one empty to distinguish full from empty. A throw remains at
the front during its windup. Release mode 681 dispatches the selected action
and consumes the front request. Mode 682 ends the animation sequence.

In the normal WOOD fight, all 3,903 active boss states and seven releases
matched the portable queue on both the host and an 8 MiB ares cartridge.
WOODX matched across 4,717 states and nine releases. The alternate fight
held throw 1 and throw 0 simultaneously. Frame 24 released throw 1 at
tick 3,372, leaving throw 0 pending until tick 4,286. The checker compares
the resulting DIZZY, EXPLODE or MGEORGE birth on the next update against
the original entity trace. It also checks wrap, full-queue rejection and
empty releases. The normal native run reached its WSTART exit at tick 32,331.

The cartridge probe receives observed request arrivals and animation frame
crossings. It verifies queue order, release selection and final queue contents.
The Halls game still needs its own boss movement, throw timing, release actions
and full-stage run before this counts as a campaign exit.

Use the native controllers above with `MONTE_ENTITY_BOSS_QUEUE=1` and
`MONTE_ENTITY_CLIP_IDS=MBOSS`. For the normal run, allow the original
message loop to continue after the last controller packet and use
`--accept-level-exit wood`. Build the two private fixtures with
`n64/tools/halls_throw_queue_fixture.py DISC WOOD ENTITIES normal.bin`
and the equivalent WOODX invocation for `alternate.bin`. Place both
files in `FS_ROOT/halls-throws/` for `n5_halls_throws.z64`.
