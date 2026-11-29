# Local inputs

The user supplied the U.S. English Windows retail image in `ref/`.
It is the only game input tested. No public download is needed.

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Montezuma's Return! (USA).iso | 255111168 | 9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af |
| DATA/wmonte.exe | 958976 | 14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b |
| DATA/gwmonte.exe | 860160 | fd0b7d495c10dc308f3292dab4d09ce90e207655b09fbd30b957f1efe186d1c4 |
| DATA/revenge.exe | 239051 | 7e50fd7e30c16e19df8fdd57c50b948bf743b18800f3df517735496c0b6c5811 |

`scripts/inventory_inputs.py --extract local/retail-us` verifies the disc,
produces file hashes and protects the extraction against accidental drift.
The game runs against a separate writable install, `local/play-us`. The
optical drive is backed by the original ISO mounted read-only by macOS.

## N64 Temple controls

`bash scripts/n64/build.sh campaign` builds the interactive
`build/n64/rom/n4_play.z64` alongside the controller replay probes. Run it
with an isolated emulator configuration, the Expansion Pak enabled, and a
gamepad assigned to controller port 1. Game-bearing ROMs stay private.
Enable video synchronization for normal wall-clock pacing; in the isolated
ares configuration this is `Video/Blocking: true`. Automated controller
replays normally run faster, with a separate synchronized live pacing proof.

| N64 control | Action |
| --- | --- |
| Stick up/down | Move forward/backward; climb a captured rope |
| Stick left/right | Turn; turn direction reverses while on a rope |
| A | Jump; release a rope |
| B | Kick |
| Z | Punch |
| C up/down | Look up/down |
| C left/right | Strafe |
| Start | Pause/resume |
| Stick or D-pad up/down in menus | Select an item |
| A in menus | Confirm selected item |
| B in menus | Back; resume from Pause |
| L while paused | Save current Temple progress to Controller Pak |
| R while paused | Open the saved-game load confirmation |
| A after completion or game over | Confirm Play Again or Title Screen |

The interactive ROM opens at its title screen. Start opens the menu; choose
Start Temple, Load Game or Controls. Restart and return-to-title are selected
from Pause, with safe confirmations that default to Go Back.

In the assembled campaign, choose **Players** on the title menu to switch profiles. **Original saves** opens checkpoints from before named players. Choose **New player**, use the D-pad to highlight letters, press A to add a letter, L to erase the last letter and Start to save the name. B returns to the player list. The Pak retains the selected player across restarts.

Pause freezes gameplay and the stage clock. Restart restores health, hats,
score, treasure, enemies, triggers, moving-body clocks, animation clocks and
the original spawn. Losing a hat uses regeneration instead and preserves
the run's inventory and enemies' damage. These are different operations.

Controller port 1 must have a formatted Controller Pak. The ROM's advanced
homebrew header requests one in ares. Saving uses two owned notes,
`MR64.HB-TEMPLE.A` and `.B`, with checksums and an asset-set identifier.
The boss-checkpoint snapshot uses 44 pages per note (88 for both generations).
Other games' notes are preserved. A missing/full/invalid Pak is reported in
the pause menu; the game does not format or repair it automatically.
Gameplay stays paused and audio emits intentional silence during filesystem
I/O. Loading resumes the room's music from its start.

For automated ares runs, use `run_ares.py --save-memory --save-dir <private-dir>`
to persist the virtual Pak. The runner waits through ares 148's thirty-second
autosave cycle before stopping its owned process. Use the same private save
directory for the reboot/load check; normal baseline runs remain isolated.
