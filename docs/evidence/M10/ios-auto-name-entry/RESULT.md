# Touch-only first player

**iPhone Simulator pass, 2026-11-09.** iPhone 17 Pro, iOS 26.5 (23F77),
Apple M2. A disposable install had the verified U.S. V1.29W disc and no
`player.lst`. The normal **Start Game** path ran without a guest startup
override. `RECOMP_KEYPAD=1` supplied touch controls on the Simulator, which
can report the Mac keyboard as attached.

The previous build showed the original `ENTER YOUR NAME:` screen with
the gameplay controls still active and a separate **Keys** button. In the
new build, the same original screen displayed the name keypad automatically.
The keypad follows the lifetime of retail routine `004a5e88`, identified
from its reference to the original prompt string and its call to the
retail text editor. The routine still owns input validation and save creation.

XCTest tapped **Start Game**, typed `Y` directly on the keypad and tapped
**Enter**. The original game displayed the typed name, wrote `Y*\r\n` to
`player.lst` and created a 2,434-byte `Y_______.plr`. On the original
campaign map, the touch log and screenshots showed the gameplay layout
again. The controls settings file matched the baseline byte for byte.

The same process selected the golden Temple on the map and chose **Level
Start**. After the opening and fall, a second XCTest pass moved Max in
the original `t1` level, room `CANNY`, with live state `3`. Scan `c8`
was held for 46 consecutive gameplay ticks and cleared on release.
The original position changed from `(-15.376, 80.425, 214.324)` to
`(-15.645, 81.490, 211.624)`. The disposable install's prior profile
was restored afterward.

Reproduce with [the touch test guide](../../../../scripts/ios_ui/README.md)
and `iphone-first-player.json`. Private traces, screenshots and the
XCTest results are in `build/mobile/ios-auto-name-entry/`. The Simulator
app UUID is `6718bead-f008-3ceb-a9e3-9609c0e3533f`. The unsigned Xcode
device build UUID is `7bf91757-10fe-34a8-939f-7b6ad02739a8`; both packages
passed the ARM64 package audit. The ISO import regression also passed
cancellation, rejection, repair, and save ZIP checks. This run did not
use physical hardware.
