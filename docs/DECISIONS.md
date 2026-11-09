# Decisions

1. Start with the supplied U.S. retail software executable. No second region
   was supplied; retain the Glide build for later comparison.
2. Use the pinned Recomp Toolkit to test game-specific static translation.
   It supplies DirectDraw, DirectInput, Win32, audio and a native host. Disable
   its runtime translation fallback. Reconsider if original renderer code
   demonstrably requires runtime code generation that cannot be mapped to
   audited AOT bodies or replaced faithfully.
3. Keep the original CD check. Present the original ISO to Win32 as D: using
   an actual ISO9660 mount, its reported volume label, and case-insensitive
   read-only file access. Do not patch the game to bypass the check.
4. The Watcom inline decimal table helper has a small native override with
   the same register, stack and return effects. The inner call's return
   address points to constants; it is not a continuation.
5. The native software path presents the complete guest framebuffer as one
   image. Mixing it with inferred Direct3D layers lost the frame border and
   HUD in gameplay. The original rasterizer still determines every pixel.
6. Keep callback targets found through runtime observations or validated
   PE relocations in the private map generator. Do not enable fallback
   interpretation for callbacks the first analysis missed.
