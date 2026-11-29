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
