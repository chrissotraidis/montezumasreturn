# Large text on the compact iPhone launcher

The temple launcher at `85a5c1b` clipped its decorative header at the
maximum iOS text size. The wordmark and tagline pushed **Start Game**
off the first screen on an iPhone SE (3rd generation). The new test
failed on that build: the native button existed but could not be tapped
without scrolling. Removing the duplicate decoration fixed portrait;
the same test still caught a clipped **Start Game** button in landscape.

At accessibility text sizes the launcher now shows a compact game title
and places the disc actions above the longer explanation. It keeps the
large system fonts on the disc card. The rest of the card can be scrolled,
and moving controller or keyboard focus to another action scrolls that
control into view.

On an Apple M2 with macOS 27.2 and iOS Simulator 26.5 (23F77), the installed
ARM64 app passed `iphone-launcher-large-text.json` at
`accessibility-extra-extra-extra-large` in both the 375×667 and 667×375
viewports. **Start Game** and the three-dot **Menu** were fully in the
viewport and tappable without scrolling. The separate `final-fresh` run
used the same app with the test disc temporarily moved aside. **Choose ISO
in Files** fit and was tappable in both orientations, and tapping it opened
the real Files picker. The test restored the disc and text size afterward.

`scripts/verify_ios_gamepad.py` passed on the same installed build after
restoring the test disc. In the original Temple room `NGCAVE`, the virtual
controller moved Max 1.797 world units, turned him 0.356 radians, cleared
the held turn after disconnect, and jumped 0.502 world units after reconnect.
This exercises the Simulator's SDL path; physical pairing was not tested.

Set the Simulator text size with `xcrun simctl ui "$SIM_UDID" content_size
accessibility-extra-extra-extra-large`, start the installed app with the
original disc imported, then run `scripts/ios_ui/run.py --udid "$SIM_UDID"
--plan scripts/ios_ui/iphone-launcher-large-text.json --resume-stalled-runner`.
The before and after recordings and private XCTest result bundles are
under `build/mobile/launcher-accessibility/`. Final Simulator UUID
`8ae2b79c-da4f-3239-b962-e1694c38c65a`; unsigned device UUID
`1085d04d-3b4e-391d-a90d-6befd99e55ab`. Both passed the package audit
against the original U.S. V1.29W ISO, SHA-256
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

## Detected ISO follow-up

The one-tap import introduced in `588cff9` clipped **Browse for another ISO**
on the first portrait screen at the maximum text size. The filename and
both actions now appear before the heading and explanatory text when the
launcher is compact and accessibility text is enabled.

On a disposable iPhone SE (3rd generation) Simulator, the fixed app
(`a93db7ae-badf-3c24-ad01-2d66f75c00c7`) opened Files from the empty launcher.
With the original ISO in Documents, XCTest confirmed that the filename,
**Verify & Import ISO**, **Browse for another ISO**, and the three-dot menu
all fit without scrolling in portrait and landscape. It tapped the direct
import in landscape, then verified **Start Game** in both orientations.
The imported tree matched all 154 audited files. The matching unsigned iOS
device package (`e472a1cd-6976-3a35-b1c0-0d688aefad15`) also passed package
inspection. Screenshots, logs and the pre-fix failure are under
`build/mobile/current-clean-repro/compact-disc/`.
