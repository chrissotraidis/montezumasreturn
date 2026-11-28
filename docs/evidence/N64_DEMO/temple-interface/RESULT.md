# Temple interface playtest, November 28

Playable source a027c4f. Build with `bash scripts/n64/demo.sh <fresh-label>`. Use the resulting filesystem for the n4_frontend.z64 controller probe. The ignored temple-ui worktree build holds original-resolution captures in build/ui/final, the previous and revised screens in build/ui/comparison.png and the playable images in build/n64/demo/temple-interface-02.

1. **Title.** The previous stone panel covered the entire lower part of the illustration. The revised three-item menu occupies its lower right. A pointer and a highlight both identify the selection. The logo remains visible, and the menu identifies this cartridge as the Temple demo.
2. **Play.** Previously the game reserved 55 of 240 rows for text and borders, including internal room identifiers. Health and treasure now occupy the upper corners. Health has a continuous fill within five divisions. Air takes the treasure position during immersion and recovery. The segmented silhouette and fill length communicate depletion independently of the color change.
3. **Pause and return.** The first revision placed the statistics over the title artwork. At game resolution the cover and text competed, and the level disappeared. The second revision keeps the frozen room visible, uses the original Temple portrait and frame, and places Max’s hat beside the life count. Score, clock, checkpoint status and the controller menu are available here. The final pass restored fine health increments and identified the demo at title selection.
4. **Controls and Pak.** The controller and keyboard pages pair a binding with its action in adjacent columns. Lettered buttons and the pointer supplement color. Destructive choices still open on Go Back. Long Pak notices have a full-width line.

Nintendo’s Super Mario 64 manual illustrates separate power and collection indicators and describes course navigation on Pause. Its Ocarina of Time booklet ties actions to labeled controller icons. These informed the hierarchy and prompts. The art comes from Montezuma’s Return! [Mario manual](https://www.nintendo.com/eu/media/downloads/games_8/emanuals/nintendo_8/Manual_Nintendo64_SuperMario64_EN.pdf) · [Zelda manual](https://db.hfsplay.fr/files/2019/10/16/Legend_of_Zelda_The_-_Ocarina_of_Time_USA_Rev_B_STMNKpC.pdf)

| Check | Result |
| --- | --- |
| Production .n64 / .z64 | 5,275,648 bytes each. SHA-256 070418e052457cfd2d11edcaa5cb127bad253b32ab74245bbfc7f16def291f36 / 14a4a8d2f17afb0506b4da97dd642fff740ead7a40e2fe3c473d82577e65a699. |
| Gopher64 v1.2.2 | Direct cold open of the production .n64 with 8 MiB. Keyboard Start opened the main menu, entered the opening, paused in the cave and resumed the same scene. |
| ares v148 frontend probe | All 10 screens, 42 captures, 344 frames. One Pak save and two exact stage/position restores. Completion and game-over screens used explicit fixtures. 122,880 mixer samples audited, zero mismatches, clips or underruns. |
| Host checks | 183 tests passed using the installed macOS 12.1 SDK. |
| HUD condition fixtures | Seven sequential draws to one retained framebuffer in ares. Full, 68% and 15% health, underwater with 100% and 18% air, then 75% during recovery. The final recovered frame matches the initial frame pixel for pixel. Raw captures in build/ui/conditions. |
| Physical evidence | N64, analog video, viewing distance, physical controller, flash cartridge and Pak power-cycle pending. Low-health and underwater feedback in a moving scene still need a route playtest. |
