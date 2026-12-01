# Harkinian Pad touch controls on iPhone and iPad (Simulator)

Date: December 1, 2026. Branch `codex/harkinian-touch`, from `main` at
`dbeb380`. Reference: [Harkinian Pad](https://github.com/chrissotraidis/harkinianpad)
at `2a0525a` (`patches/shipwright-ios-touch-controls.patch`,
`shipwright-ios-customizable-touch-controls.patch` and
`docs/touch-controls-design.md`).

**Scope:** iOS Simulator only. No physical iPhone or iPad has run this build.
Screenshots stay in the ignored `build/mobile/ui-driver/` folders because they
contain game images.

## What changed

- `port/overlays/harkinian-pad.patch` is applied last in the mobile toolkit
  order. It adds `harkinian-*` art styles: a translucent dark fill, a
  two-point white rim, and blue A, green B, amber C and red Start. The stick
  is a dark well with a blue knob at 43% of the base size and 68% travel.
  The patch also hides the gameplay overlay, and releases held input, while
  the native `•••` menu is open.
- `port/layouts/keys.*.json` use Harkinian Pad's accepted normalized
  centers and point sizes for phone landscape and tablet. Portrait, which has
  no Harkinian Pad reference, uses the same groups.
- `port/ios/native-menu.mm` gives `•••` the same circle and rim. It sits
  at top center on iPhone landscape and at 38 points in the upper right on
  iPad. Start becomes a red ▶ circle at Harkinian Pad's position.
- Action mapping and omissions: [decision of 1 December 2026](../../../DECISIONS.md).

## Builds

`scripts/build_ios.sh --simulator` completed for arm64 iOS Simulator (iOS 17
minimum, SDK 27.2). The first build took 4 minutes 43 seconds, and later
builds were incremental. Each build reapplied the whole patch order to the
pinned toolkit `05392eff`.

## Simulator results

| Device (Simulator) | Plan | Result |
|---|---|---|
| iPhone 17 Pro, iOS 26.5, landscape | `iphone-harkinian-touch.json` steps | Passed. The layout matched Harkinian Pad's phone grip. Max walked with the stick, and A, C-right and the red Start were exercised. `•••` at top center opened the menu with the gameplay controls hidden, and Resume restored them. Start opened and closed the original Pause. |
| iPhone 17 Pro, portrait | same plan, portrait step | Passed after the D-pad and Z were moved apart. No controls overlap, and `•••` and Start sit at the top right of the control area. |
| iPad Pro 13-inch (M5), iOS 26.5, landscape | `ipad-harkinian-touch.json` | Passed. The disc imported from Documents with the Harkinian-style launcher `•••`. In Temple, Max walked out of the opening corridor with the stick. The menu hid the gameplay controls, and the original Pause opened and closed. |

Max's position changed between captures in both layouts. This UI test did
not separately trace the original input log. The earlier
campaign-trace plans in `scripts/ios_ui` are still the per-key check.

## Not yet verified

- Physical iPhone and iPad touch feel, including the larger 13-inch iPad.
  Harkinian Pad scales iPad controls up to 1.12× by screen height; this port
  keeps the 1.0× sizes, plus the existing size setting.
- Whether a tap on empty screen reaches the original game as a left click
  during play. Synthetic touch clicks never map to the jump, kick or punch
  keys, which only a captured physical mouse uses. This was not measured.
- The layout editor and the opacity setting with the new art. Both are
  unchanged code paths.
- The Android RetroArch overlay and an FZ skin in the Harkinian style.
