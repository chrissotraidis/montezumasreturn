# Current iPad app: original menus and level entry

**iPad Simulator, 2026-11-09.** iPad Air 11-inch (M4), iPadOS Simulator
26.5 (23F77), Apple M2. Used the regular ARM64 app
`6e9aca92-8b36-36dd-bacf-bd5fc538c4ef`, after the shared retail menu
changes. The imported U.S. V1.29W disc was already verified.

The normal launcher started with an empty test profile. The amber keypad
appeared automatically and the original game wrote the `MAX` save. The
campaign map Back arrow returned to the original main menu. Touch opened
the original Options, Controls, and Player Menu screens in landscape.
The gameplay pads stayed clear of those screens. **Start Game** reopened
the map, and the original Temple **Level Start** began the game.

In live Temple the three-dot menu opened the original Pause. A direct tap
opened Options, Back returned to Pause, and **Resume Game** restored the
gameplay controls. The trace shows a 6.919-second wall-clock gap between
consecutive original gameplay ticks, with 0.072 seconds of level time
across the next three ticks. The resumed Move gesture held `c8` for
46 original ticks, moved Max about 3 world units in `NGCAVE`, and cleared
on release.

The new pause verifier also passed the earlier iPhone 17 Pro trace. It
rejected a private copy of the iPad trace with an injected five-second
level-clock jump. The verifier checks continuity, clock advancement,
and post-pause input; the captured screens establish which menu actions
produced those transitions.

The level-entry sweep ran next on the same installed app with a fresh
process per archive. All nine main and nine bonus layouts reached 41–52
original live gameplay ticks and produced two distinct color frames each.
The 18 starting rooms and archive digests matched the earlier sweep.
All 154 imported disc files and both files in the test profile were
unchanged. This is a new level-entry pass, separate from the archived full
campaign. The archived iPad campaign was re-audited without launching it:
all 313,548 gameplay ticks matched macOS across nine stages, and the
finale log still verified all 1,530 frames.

Run `ipad-original-menu.json` from the original main menu, following
[the touch guide](../../../../scripts/ios_ui/README.md), then run:

```sh
python3 scripts/ios_ui/verify_original_pause.py /path/to/campaign.csv
./scripts/smoke_ios_levels.py "$SIM_UDID" build/mobile/ipad-level-check --seconds 75
```

Close the game before running the level sweep. To check the existing
private full campaign without starting an app:

```sh
./scripts/verify_ios_campaign.py "$SIM_UDID" \
  build/mobile/campaign-ipad-final-01 --audit-only
```

Private screenshots, trace and results are in
`build/mobile/ipad-current-menu/`. The previous disposable iPad
profile was restored after testing. No physical iPad was used.
