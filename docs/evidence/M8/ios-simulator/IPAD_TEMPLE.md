# Native iPad Simulator: Temple touch and lifecycle

The same ARM64 iOS Simulator app used for the iPhone test ran on an isolated 11-inch iPad Air (M4), using the iOS 26.5 runtime and Xcode 26.6. This test selected the original Temple directly with the retail command line `-wt1.wpr t1`. The iPhone test covers the ordinary name and map flow separately.

The launcher imported the pinned U.S. disc image staged in the app’s Documents folder, and its real import pipeline changed the launcher from missing data to ready. The game played the original Temple introduction, reached `t1` room `NGCAVE` with replay off, and updated the original campaign telemetry at live speed.

The iPad Simulator reported an attached Mac keyboard. `RECOMP_KEYPAD=1` made the standard tablet layout visible; the test then used [XCTest touch gestures](../../../../scripts/ios_ui/README.md). SDL logged the finger edges and the touch router assigned them to the actual MOVE and JUMP controls. The original guest received scan `c8` for the move and `1d` for the jump. In the final run, Max moved 2.129 world units while MOVE was held, then rose 0.753 units above the floor after JUMP.

The first Home test reached the iOS background event but exposed a host abort: the retail game requested a Windows system cursor as it lost focus, and the UIKit SDL backend does not create those cursors. `port/ios/lifecycle.patch` keeps the iOS pointer under UIKit’s control and leaves desktop cursor handling intact.

With the fix, the Home action switched to the iPad Home Screen. The host logged background and foreground lifecycle events and resumed presentation and audio. The same process stayed in Temple room `NGCAVE`; guest ticks 1984 and 1985 bracketed a 7.139-second wall-clock gap, during which only 0.010 seconds advanced on the guest stage clock. After reactivation, a second MOVE touch moved Max another 1.185 units.

Local evidence: `build/mobile/ipad-temple/fixed.log` and `campaign-fixed.csv` contain the SDL events and original guest ticks. `build/mobile/ui-driver/20261109T110431972185Z-E713A275/` contains the passing XCTest result and captures of Temple, the Home Screen, and the resumed game. This is Simulator evidence; no physical iPad was tested.
