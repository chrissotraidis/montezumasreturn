# Finish the Temple demo

Updated 23 November 2026 after the owner rejected the development pause menu.
The earlier package is a working baseline, not a finished presentation.
The original deadline remains **16:58:50 UTC / 10:58:50 Chicago** today.

## Required work

1. Use the retail title illustration and carved stone texture. Add a proper
   title/start flow and coherent, legible menu typography. Match the live HUD
   to this presentation while retaining its bounded cached text layouts.
2. Add stick/D-pad menu selection, clear A/Start confirmation and B back,
   resume, controls pages, save/load feedback, and safe restart/title/load
   confirmations. Keep gameplay and its clock frozen in menus. Starting a
   session must reset it; loading must restore the saved state exactly.
3. Exercise all menu screens and return-to-play transitions on actual N64
   emulation, including normal Controller Pak writes/loads. Inspect captures
   at native 320x240. Preserve the previous package as a fallback.
4. Run meaningful navigation and regression checks, then build a fresh
   interactive package, boot it, update controls/build documentation, and
   publish the complete source change. Physical Enter/pause was confirmed
   by the owner; do not confuse that with full manual gameplay evidence.

## Time limits

- By 15:15 UTC: complete frontend implementation and first emulator review.
- By 15:45 UTC: fix issues found in menu/gameplay transitions and freeze behavior.
- By 16:20 UTC: verify a fresh package, final screenshots and source build path.
- Deliver by 16:58:50 UTC. Do not restart full-campaign work or generic lighting
  benchmarks. Record any specific surviving issue honestly.

The remaining campaign, perfect native pixels, physical N64 hardware and broad
emulator certification remain outside this demo scope. Packaging alone is not
an acceptance check; visible menu quality and complete working flows are.
