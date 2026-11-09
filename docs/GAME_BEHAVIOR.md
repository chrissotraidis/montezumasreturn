# Original game behavior

The comparison build is the U.S. retail software executable, `DATA/wmonte.exe`.
The title/menu identifies it as **V1.29W**. The runtime banner abbreviates
that to V1.29. The baseline is the supplied ISO, SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`;
the executable SHA-256 is
`14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.

For a reference run on Apple Silicon, use the project-local CrossOver
bottle:

```sh
MR_REFERENCE_FMV=OFF scripts/reference_crossover.sh
```

CrossOver 26.3.0 and cnc-ddraw 7.1.0.0 are used only for the reference.
The original executable and data are byte-for-byte disc copies, except
that the local staged configuration disables full-motion video. The script
mounts the original ISO read-only and supplies its real volume label and
files to CrossOver. Keep the window focused for DirectInput.

1. Wait for the title illustration and tap **Space** to reach the map.
2. Click the unlocked, gold **Temple** icon at the top of the map.
3. Click **Level Start** on the Temple submenu. Boss Start and Bonus Round
   appear unavailable at this point; the menu says all treasures are
   required for bonus round entry.
4. Wait for the level to load. The reference requests `t1.wpr` from the
   working directory. It displays the **TEMPLE** overlay in the first-person
   view, with textured canyon walls, green plants, visible player legs,
   health/status bars and two spare hats. The opening view changes from the
   angled canyon to a different wall/floor/plant composition over time.
5. **Escape** opens the in-level menu. It offers Resume Game, Options,
   Controls, Restart and Exit Level. Escape again resumes the scene.
   From the initial pause selection, Down three times and Enter chooses
   Restart. Enter confirms the Yes/No prompt and reloads Temple.

Once the opening descent had settled at a wall, isolated Right changed
the camera, Up left the wall view pixel-identical, and Down moved back
far enough to expose the edges of the obstruction. Left Control alone
changed the vertical viewpoint in the same scene. These are usable
reference behaviors for rotation, movement, wall contact and jumping.
They do not establish the corresponding numeric physics parameters.

The default key table at x86 virtual address `0x4f82cc` maps Up/Down to
forward/backward, Left/Right to rotate, **Left Control** to jump/swim,
Left Shift to punch, **Space** to kick, Z/X to slide, Page Up/Page Down
to glance, and Caps Lock to lock the glance. Only the tested subset
above was observed in gameplay.

With FMV enabled, this CrossOver build successfully reads the original
`MAXINT2.SMK` and then fails at a null instruction address during Temple
entry. With FMV off one earlier run hit a rotation validation failure
for `GLNKICK` / `glruparm`; a later debugger run and standalone run both
reached the original scene without any instruction or asset patches.
See [the reference evidence](evidence/M0/retail-us-crossover/RESULT.md).

Only the Temple opening was tested. This does not prove pickups, later
levels, audio, video playback through Temple, save/load, or end-to-end
completion.

The [later Temple route](TEMPLE_ROUTE.md) uses the supplied level assets
to identify where to go after the retail recording ends. The original
record/play options take a filename attached to the flag; use a short
basename in the private game working directory:

```sh
MR_REFERENCE_FMV=OFF scripts/reference_crossover.sh -- -Pt1.rec t1
MR_REFERENCE_FMV=OFF scripts/reference_crossover.sh -- -Rtrial.rec t1
python3 scripts/audit_replay.py local/retail-us/DATA/*.rec
```

`-P` uses the recorded game intervals; `-R` writes a new recording to
the staged working directory. Give `-R` a new filename so it does not
overwrite one of the staged retail replays.

To sample the original process while playing, run the read-only probe
from a second terminal. It requires LLVM 18 with COFF tools and makes no
foreground or debugger changes:

```sh
MR_REFERENCE_SAMPLE_MS=15000 scripts/reference_trace.sh > local/reference/live.csv
```

The probe reports tick, time, position and facing. It verified 66 coherent
samples of the paused original Temple at tick 3209 (31.568 stage seconds,
last game interval about 13.45 ms). The original game floors live intervals
at 1/120 s (`0x45cefc`), so a runtime that executes updates much faster
than 120 Hz advances live simulation faster than wall time. Recorded
playback obtains its next interval from each matching EF record instead.
