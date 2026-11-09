# Running jump with two touches on iPhone and iPad Simulator

The normal ARM64 app ran the original Temple on iPhone 17 Pro in
portrait and iPad Air 11-inch (M4) in landscape (iOS 26.5 Simulator,
Xcode 26.6, Apple M2). In each run the test held Move, pressed Jump
with a second finger, released Jump, then released Move. SDL logged
two distinct finger IDs, and the original DirectInput trace recorded
both forward `c8` and jump `1d` during the overlap.

| Simulated device | Original ticks with both keys down | Original forward ticks after Jump released | Rise at peak | Forward distance to peak |
| --- | ---: | ---: | ---: | ---: |
| iPhone 17 Pro | 14 | 28 | 0.81 units | 1.71 units |
| iPad Air 11-inch (M4) | 14 | 28 | 0.82 units | 1.71 units |

The original Temple room `NGCAVE` and process stayed the same. The
trace showed no held Move or Jump after both fingers were released.
XCTest also emitted a zero-duration contact while setting up the
second path. The raw log retains it; the original engine did not hold
Jump until the second finger's timed press. The audit uses both the
held contact order and the live original simulation.

Both runs used the normal Simulator binary (UUID
`33ce83d1-8d19-32ea-9227-c22619cd2ebe`). The imported U.S. V1.29W disc
SHA-256 was `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
All 154 imported files still matched afterward, and the existing
iPhone profile was byte-identical. The two-finger helper is compiled
only into the independent Simulator UI test runner. The production
game executable does not link XCTest.

See the [touch driver](../../../../scripts/ios_ui/README.md) for the
test plans, required traces, and verification command. Raw logs, the
gameplay CSV, screenshots, and the numeric audit are under
`build/mobile/ios-running-jump-01/`. The iPhone XCTest result is at
`build/mobile/ui-driver/20261109T135748122092Z-7E8E357A/touches.xcresult`;
the iPad result is at
`build/mobile/ui-driver/20261109T135958543131Z-E713A275/touches.xcresult`.
Physical multi-touch behavior remains unverified.
