# Temple HUD and menu texture uploads

In the interactive cartridge the 64×64 RGBA16 stone sprite was blitted five times horizontally for each HUD band. Each invocation uploaded the sprite again and let the scissor discard the clipped rows. The renderer now uploads strips of up to 32 rows, wraps the texture horizontally and draws every visible vertical repetition before replacing TMEM. The source sprite, filters, crop and borders are unchanged.

Built the actual frontend probe at baseline 77d0d98 and candidate edea90c with the same Temple filesystem. Both completed all ten screens, one Pak save and two exact restores in 344 frames in ares v148. All 42 framebuffer PNGs match byte for byte. The candidate mixer reported 453,120 frames, zero clipped samples, zero underruns and zero mismatches across 122,880 audited samples. All 180 host tests passed.

A separate MIPS timing probe used the same frontend and retail assets on both commits. It rendered to a 320×240 RGBA16 surface, discarded one warm-up draw, measured 64 draws per case, and waited for the RDP to finish each draw. Times are medians in emulated microseconds.

| Draw | CPU submission before / after | Submission through RDP completion before / after |
| --- | --- | --- |
| Both HUD backgrounds and borders | 647 / 112 | 949.5 / 274 |
| Complete Pause menu with default selection | 4,054 / 2,001.5 | 4,282.5 / 2,312 |

These measurements isolate the affected draws. Whole-game pacing, local stalls and physical-console experience retain their separate evidence. The fresh interactive .n64 also opened in Gopher64 v1.2.2, entered NGCAVE with the retail HUD, and responded to Pause. No game save was written during that compatibility check.

Private raw outputs in the release-campaign-loop checkout are under `build/n64/hud-uploads/` and `build/n64/demo/temple-hud-01/`. To rebuild use `bash scripts/n64/demo.sh <fresh-label>`; run the n4_frontend.z64 target with the generated fs directory to exercise the menu and Pak regression.
