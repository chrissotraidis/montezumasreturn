# Balanced mobile framing and touch polish

The previous expanded view took away about 45% of the vertical scene on
iPhone 17 Pro in landscape. Its separated HUD bands also left hard edges
around the viewport. Balanced now uses the full height on that phone and
about 80% of its width. It shows 92% of the original vertical scene and
the full horizontal scene. Full Width remains available for players who
prefer a closer crop. Original Frame restores the unmodified framebuffer
and the retail HUD. Menus and movies still use their original mapping.

The new HUD displays health, air, treasure, score, and lives from a
read-only snapshot of the original game. It includes the countdown when
the game reports an active timer. The touch controls retain the GalaxyPad
layout and actions, with clearer edges, more legible glyphs, and inset
phone face buttons. Start remains below the three-dot menu.

- iPhone 17 Pro Simulator: the live Temple plan opened all three Display
  choices, returned to Balanced, and paused and resumed with Start in
  both orientations. The guest trace recorded 75 forward ticks and 14
  ticks with forward and jump held together. The visible HUD displayed
  0/84 treasure, zero score, and three lives, matching the guest trace.
- iPad Air 11-inch (M4) Simulator: Balanced displayed the compact HUD and
  Start paused and resumed the same Temple session. The guest trace
  recorded 29 forward ticks, 13 jump ticks, 12 punch ticks, and 12 turn
  ticks.
- The Simulator and unsigned device packages passed the iOS 17.0, layout,
  default controller profile, and disc payload checks. Simulator UUID:
  `ce12eba1-4828-3711-a781-960121145e4b`. Device UUID:
  `db12a59b-c066-34b0-8840-a0ae04928342`. No physical device was tested.

Private screenshots, campaign traces, and package reports are in
`build/mobile/view-refinement/`.
