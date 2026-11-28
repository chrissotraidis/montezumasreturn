# Temple map and Cat Caves entry

The 8 MiB assembled cartridge earned the normal Temple exit and continued into Cat Caves in a single emulator session. The fixed-clock recording used ordinary controls from the title onward. All 55 sampled states across 27,246 Temple inputs matched the host, including the final SEEYA state with 12,700 points, two hats, and eight treasures. The results total was 20,200.

The test selected Temple on the map, returned focus to Cat Caves and held Start through the transfer. Cat opened in SEEYA with three hats and no points or treasure. Four control transitions matched host coordinates and yaw exactly. The clock froze on pause and resumed at the same time. After 76 Cat updates the clock read 1.216000 seconds and yaw was −2.279139. The held confirmation suppresses the first released turn input. The Cat pause screen showed its own artwork and restart option. The mixer submitted 15,104,512 stereo frames with zero underruns, clipping or audited mismatches.

The original serial receipt is in the campaign-cat-entry worktree at `build/transition/earned-serial`. Reviewing its five framebuffers exposed a first-frame label error: the earned results briefly offered Play Again even though A opened Stage Map. The integrated build now assigns the map action on the same simulation tick as the exit and tests the label before the first results draw.

The 17-stage integrated cartridge repeated the entire transfer. Its first results framebuffer now shows Stage Map over the last Temple scene. The next captures show the Cat map selection, opening HUD with zero of 88 treasures and the Cat pause portrait. All 55 Temple samples and all four Cat control transitions matched the host again. The game allocated 3,244,728 bytes at Temple entry, 1,030,488 after retirement and 3,054,424 at Cat entry. The audio check passed over 15,113,728 stereo frames with zero underruns, clipping or audited mismatches. The comparison image is `build/n64/review/campaign-temple-cat-20261128/transition.png` in the main checkout.

## Original progression and map

The normal native campaign finished Temple with 12,700 stage points. The original results bonuses brought the saved best to 20,700. The stock map then opened Cat Caves from that earned profile. Its stored highest stage index is 1. Main-stage access records 0 through 3 have value 0, and records 4 through 8 have value 4. The original first room of Cat Caves is SEEYA. [Native Temple campaign handoff](../../M7/live-temple-route/RESULT.md) · [Profile fields](../../../PROGRESSION.md)

This first playable N64 branch offers Temple replay and Cat Caves. It reconstructs the pyramid and emblems from the player's PYR, LVICON and LVICONU artwork. Up and Down change the selected stage. A or Start enters it. The retained eight-of-84-treasure route leaves Bonus 1 restricted. Map progression lasts for the current session. The remaining native branches and persistent campaign unlocks are open.

## Cartridge observations

In the earlier short ares fixture, a test-only completion flag opened the ordinary results screen. The fixture moved the focus to Temple, returned it to Cat, selected Cat, released Temple's draw lists, geometry, audio and gameplay allocations, and initialized the 29-room Cat stage. The observed lower-heap allocation went from 3,242,320 bytes at Temple entry to 1,012,752 after retirement and 3,036,656 at Cat entry. These are allocator samples. A whole-run footprint peak still needs measurement.

Cat entered SEEYA with three hats, zero points and zero treasure. The cartridge accepted normal turning, forward movement, pause and resume. At the last check its yaw was −2.229048 and the stage clock was 1.216 seconds. The independent host Cat simulation returned these exact values. Audio reported zero underruns, clipped samples and audited mismatches. Visual review of this fixture identified the Temple portrait and title on Cat's pause screen. Source `9278437` supplies Cat's portrait and label and carries the confirming button across the handoff. The subsequent continuous run above verified the corrected Cat screen and held-Start transfer.

With the full ordinary controller recording, all 50 cartridge samples at 500-input intervals through input 25,000 matched the host on room, position, score, hats, treasure and stage time. The last sample was in PLACE with 6,700 points, seven treasures and three hats. Independently, the complete host recording reproduced all 27,246 inputs and the previous complete host trace byte for byte. It finished at SEEYA with 12,700 points, two hats, eight treasures and 0.40 health. Its results total is 20,200. [Fixed-clock results proof](../../N64_DEMO/temple-interface/RESULT.md)

## Saves and production cartridge

The assembled build keeps the existing Temple note names and gives Cat its own pair. A host fixture exercised the production Pak decision logic and snapshot codec using two private file-backed notes and a 123-page capacity. Temple saved and exactly restored 12,812 bytes. On the same filesystem Cat initially reported an empty slot, then saved and exactly restored 12,994 bytes. The original Temple note kept its entire contents. With 21 pages left, subsequent saves for either stage reported a full Pak and preserved both existing notes. The emulator-backed and physical Pak checks remain open.

Two independent conversion and build labels produced identical 37,027,840-byte production cartridges. The little-endian .n64 SHA-256 is `326424ec58e3504f75f05eeac2e9dbacb1a49adb858141a07c2fd66a25623e9e`. The big-endian .z64 SHA-256 is `c0eee838d14b02a96073d0a84cb27062976640485df3a8d6507345acdac3ef3f`. The transition fixture used the same 203 Temple and 185 Cat files, plus the private Temple recording. Stock Gopher64 cold-opened the production little-endian ROM to its illustrated title. Its capture sequence stayed on PRESS START, so it supplies cold-boot evidence only. The host suite passed 194 tests and the script suite passed 10.

The private production builds and receipts are in the campaign-cat-entry worktree under `build/n64/campaign-assets/temple-cat-release-{a,b}` and `build/transition`. To reproduce the continuous test during a coordinated emulator session, pass a completed campaign build and a fixed-clock route generated by `temple_live_finish.sh` to `scripts/n64/campaign_transition.sh`.

## Loading Cat Caves after a cold boot

On the assembled cartridge, press Start at the cover, choose Load Game, then choose The Temple or Cat Caves with the stick or D-pad. A or Start loads the selected stage's newest valid Controller Pak note. B returns to the title with Load Game highlighted. The game's default stage remains Temple. Loading a valid Cat note restores the saved room and progress. An empty, incompatible or unreadable Cat note keeps the selector open with the reason. The player can choose Temple or return to the title. A title load only reads the Pak.

Nine host cases exercised the production menu actions, Pak reader and snapshot codec. The host supplied file-backed Controller Pak operations, the real converted stage assets and ordinary movement inputs. Cat notes written in DWAYZ after leaving SEEYA were loaded in fresh host processes. With both stage notes present, Cat restored generation 1 at 4.783995 seconds. A Cat-only Pak restored the same state. With two valid Cat generations, the later one restored 7.183964 seconds. Corrupting that generation recovered the older one. The reverse selection restored Temple in CANNY at 1.584000 seconds. Each successful restore serialized back to the exact selected note bytes.

A Temple-only Pak, damaged Cat note, Temple payload under a Cat filename, and missing accessory returned the appropriate errors. Each case kept Cat selected and B returned to Load Game. Every case preserved all note filenames and bytes. The checked-in navigation probe also exercises the two title choices, failure, backing out and returning to Temple from Cat. The private fixture and receipts are in the campaign-title-load worktree under `build/title/pak-host`. Run `python3 build/title/pak-host/check.py` there to repeat the nine cases.

The assembled play, frontend and transition cartridge targets linked. These checks cover portable gameplay state, the menu and the save protocol on the host. The following cartridge checks extend those host observations. A physical Pak run remains pending.

The cold-load cartridge probe drives the ordinary assembled frontend with Controller 1 samples. Prepare its ROM and two new 32 KiB Pak images using the assembled filesystem and the host fixture's valid CANNY and DWAYZ notes. The rollback image flips one byte in the Cat payload. Both fresh filesystems passed libdragon's integrity check and both extracted note pairs matched their intended bytes. Run each phase separately during a coordinated emulator session.

```sh
bash scripts/n64/campaign_cold_pak.sh prepare build/cold-title STAGED_DIRECTORY HOST_NOTES_DIRECTORY
bash scripts/n64/campaign_cold_pak.sh run build/cold-title success
bash scripts/n64/campaign_cold_pak.sh run build/cold-title rollback
```

The success phase checks the Cat selection, restored DWAYZ state, pause and resume. The rollback phase checks the damage notice, B returning to Load Game, the new Temple selection and the restored CANNY state. The host checks the captured notice region, selected-screen transitions and the entire Pak after the emulator's persistent-memory flush interval. Each run creates a fresh writable copy of its seed. Both cold boots passed in ares with the complete 17-stage filesystem. The valid Cat note restored generation 1 in DWAYZ at 4.783995 seconds. Pause and resume worked from that state. The damaged Cat note returned to the selector with its reason visible; Back returned to Load Game, and the Temple note then restored CANNY at 1.584000 seconds. Four success captures and five recovery captures passed. The test compared each complete 32 KiB Pak against its private seed after the writeback interval. Both were byte-identical. The six-frame comparison is `build/n64/review/campaign-temple-cat-20261128/pak.png`.
