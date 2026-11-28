# Cat Caves map and Lair entry

Clearing Cat Caves opens the stage map with **Lair of the Lavalord** selected. Up and Down also select The Temple or Cat Caves. A or Start enters the highlighted stage. The highest earned selection persists while replaying earlier stages during the same session. A fresh campaign retains the original Temple start. The title’s Load Game selector can read a Lair Controller Pak note after a cold start.

## Original progression

The native campaign’s Cat clear records 37,400 stage points and saves 48,400 after bonuses. The original profile advances its highest unlocked stage from index 1 to 2. The native Lair run reopens that earned profile and selects UN from the original map. Its entrance room is ASTARTT. The new selector uses the original third portrait, LVICON2, inside LEVFRAME. The map enables the third emblem after the Cat clear. Its earlier Temple and Cat image is byte-identical to the previous build. [Original Cat clear](../../M7/live-cat-caves/RESULT.md) · [Original earned Lair entry](../../M7/live-lair-route/RESULT.md)

## Host handoff and Pak

The ordinary Cat recording began in SEEYA and reached ENDIT after 35,886 observed states, with 45,900 points, 29 treasures, two hats and full health. The host passed the earned completion to the production frontend. It awarded 5,500 health points and 5,000 spare-hat points and selected the UN directory from the three-choice map. Cat’s stage score and bonuses differ from the native run.

The host opened the selected directory in a fresh simulator process. Lair started in ASTARTT with three hats, zero points and zero treasures. Controller movement took Max through the first lift room, STBASK2T. The same input recording reached UNDONE at state 38,093 with 19,200 points, 17 treasures and three hats. Both full runs matched their previous state traces with zero position error. The navigation probe also checks selecting Temple from Cat’s map, restarting Cat and entering Lair’s pause menu.

Seventeen host Pak cases exercised the three-stage title selector, production save reader/writer and snapshot codec over file-backed notes. The new LAVALORD.A and LAVALORD.B generations were 14,280 bytes each. Cold loads restored the latest or recovered the older valid generation after damage. Cat data under Lair’s filename was rejected. Returning to Temple or Cat restored the corresponding state, and each load preserved all note bytes. Lair’s asset identity is d59e6597. The existing Temple and Cat note names and asset identities are unchanged.

## Cartridge build

The assembled play, frontend and Temple transition targets linked from the same staged game assets. The 41,631,744-byte playable cartridge contains both map variants and the Cat and Lair portraits. Extracting each of the four sprites directly from the ROM reproduced the packaged artwork. The little-endian ROM SHA-256 is `c1d0cbd7f5230faa31c1138cf9037a667c30ef69957f6b8cfc94b6f1c303f9b0` and the big-endian SHA-256 is `d0e237d309cebede37945b20a08207b2ab6095017a2be8390283c8a1ee3a7d1d`. The host suite passed 195 tests and the script suite passed 10.

A continuous same-session Cat-to-Lair cartridge run, inspection of its rendered menu and portrait, and hardware Controller Pak testing remain pending. The build and host receipts are in the earned-cat-lair worktree under `build/lair` and `build/title/pak-host`. Run `python3 build/lair/routes.py` and `python3 build/title/pak-host/check.py` there to repeat the host checks.
