# M0 — U.S. software retail reference on Apple Silicon

**PASS for a Temple reference:** Original V1.29W title, map, Temple entry,
camera turn, movement, wall contact, jump input, pause/resume and
restart were reproduced. This is a compatibility reference. It does not
establish native execution or an original-game full playthrough.

- Host: Mac14,2 (ARM64), macOS 27.2 (26B123).
- Runtime: CrossOver 26.3.0.39832 / Rosetta / WoW64 Windows 7 bottle,
  with [cnc-ddraw 7.1.0.0](https://github.com/FunkyFr3sh/cnc-ddraw/releases/tag/v7.1.0.0)
  (MIT) using its GDI renderer. The game reported V1.29W in the Temple menu.
- Repo base: `9612982`; command below was tested from the worktree with
  the new reference launcher.
- ISO SHA-256: `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- `DATA/wmonte.exe` SHA-256: `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
- `DATA/main.wpr` SHA-256: `c84371cbe72d7f2939a8085844b045a496f9085ecd1e279a58f1e9a7230a7160`.
- `DATA/t1.wpr` SHA-256: `b6be19c0931f359cc8c524aa6c143330467ba7f83a21dec8479af50a97e192c9`.

```sh
MR_REFERENCE_FMV=OFF scripts/reference_crossover.sh
```

After the title, Space → click the gold Temple icon → click Level Start.
The successful standalone run waited approximately one second after Space
and two seconds after the final click, when a rendered Temple frame was
captured. Escape opened the pause menu and a second Escape resumed. The
standalone run had no attached debugger.

From the initial pause selection, Down three times and Enter opened
`RESTART? YES / NO`. Enter confirmed. The game logged the old camera
world position `(-16.34132, 79.77517, 215.70934)` inside CANNY, reloaded the
Temple areas, and presented the HUD and scene again. From a settled view
after restart:

- Right for 480 ms changed the camera while the keyboard otherwise
  remained idle.
- Up for 850 ms against the close wall left the center half of the
  viewport byte-identical to the post-turn frame. Down for 750 ms in a
  subsequent pass exposed the wall edges, supporting the wall-contact
  interpretation.
- Left Control for 450–500 ms without directional input changed the
  vertical composition of the scene, consistent with the original
  Jump/Swim binding. Exact height and timing were not measured.

The center-half comparison decoded RGB with FFmpeg
`crop=iw/2:ih/2:iw/4:ih/4`. Before and after pressing Up, the raw crop
SHA-256 was
`1a86b79e656921d804742781beff3e4bf4afe54618e2ef875cfc5bf1e43c541f`.
Right, Backward and Control each produced a different crop. The input
helper can be rebuilt with `xcrun swiftc scripts/reference_input.swift -o
local/reference/reference_input`.

All pixels and logs below are local-only in `local/reference/evidence/`.

| File | Observation | SHA-256 |
| --- | --- | --- |
| `tree-boot.png` | Original title illustration | `8f11cc3a6d542f128646d55132fa42308d8882ae843bfd856c91bf5cdf101bdc` |
| `tree-menu-raise.png` | Temple submenu, V1.29W in footer | `35f7cd0af83364e0a1a9304273855ff3e58fa34120a4936a41a93a87b99ce0d8` |
| `script-temple-before.png` | Standalone Temple entry, avatar legs, textured scene and HUD | `8c2fcdf357a189fa0c9503f6de5884dcf86d9e64c32c56184ebf3afde22e74cc` |
| `script-temple-after.png` | Standalone pause menu reached via Escape | `a5dd3902ddb856e28ae754534c3a80f8a160ebac8574fcb9c503906ef32258a4` |
| `script-restart-confirm.png` | Scene after leaving pause; despite the capture filename, no restart was confirmed | `2f639608b854ca4c979cdc66e963529e6fbb6acf998591a4fff1d8d1e909ffb5` |
| `script-temple-errfile.txt` | Original log with V1.29 banner, event loop and area loads | `b53bd4a88ac149ae620f008eab0128330e502233b29d48264ba39f60cb8ff0a0` |
| `ref-restart-confirm-dialog.png` | Actual restart prompt | `167634c3480b86f49a8cafa1a35552a87fd76e048f01f3ca2eed667439b6e6fc` |
| `ref-restart-spawn.png` | HUD and scene after restart | `37b5e16b76d2e091ce9f250083d1b7644ced75dd0f243137bbbdd23ff9737eed` |
| `ref-control-sequence.mov` | 9.985 s: settled scene, turn, blocked forward, jump input and pause | `a2a7615c4b1afbbe73ef3b988730bc0e789db2669553ae16cf02ef99a42be1ea` |
| `ref-after-backpedal-jump.png` | Vertical composition after Left Control | `4342d86b3d4a0a9c1a5923e8de59d825bed302ae0d863e738ac7757e8feb55af` |
| `ref-restart-errfile.txt` | Original camera state dump and repeated area loads after restart | `64af10a65f6c9505be9a2a3d1c251b933d9356ecd6189c401faf384bf297724b` |

Bounded failures before this result:

1. Mapping the macOS mount directly caused Wine `vol d:` to report
   `Invalid function`, and the game stopped before opening its config.
   A directory tree of per-file symlinks into the actual read-only mount,
   plus the ISO9660 volume label supplied to Wine as mount metadata,
   corrected both label reporting and case-insensitive filename lookups.
2. CrossOver's builtin DirectDraw fails the game's
   `SetDisplayMode(320, 200, 8)` with `0x80004001`. The pinned cnc-ddraw
   wrapper presents that software-rendered indexed surface.
3. FMV-on run opened `D:\VIDEO\MAXINT2.SMK` and later showed a null
   instruction-address error. The compatible reference uses the original
   game's `FMV=OFF` setting in its copied `Monte.cfg`.
4. An FMV-off attempt aborted with a degenerate rotation message for
   `GLNKICK` / `glruparm`. The comparison at x86 address `0x418f1b` is
   an adjacent quaternion dot product versus about -0.99. On the next
   debugger run the error branch at `0x418f26` did not fire, and the
   standalone launcher reproduced the scene as well. No patch was
   applied. The reason for the earlier failure is unproved.

The mounted image may also be used by the native port's test harness. The
reference leaves it mounted; detach the mount after all project runs finish.

A separate read-only Win32 probe sampled the still-running paused reference
without attaching a debugger or bringing it forward:

```sh
MR_REFERENCE_SAMPLE_MS=1500 scripts/reference_trace.sh > local/reference/live-sample.csv
```

The 66 consistent rows report original tick 3209, player position
`(-16.3529644, 13.7024126, 176.472351)`, stage time 31.5684261 s,
and last applied interval 0.0134474002 s. The sample verifies the
read-only telemetry bridge and its original-game addresses; the
paused interval itself is not a movement-speed benchmark.
Capture SHA-256:
`fce7aa6d2244be62ed365896aaa2259b042c1d821fee18b163c46420b139e0ad`.
