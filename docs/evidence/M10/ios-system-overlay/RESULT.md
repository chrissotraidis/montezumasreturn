# Original game time through iOS system interruptions

The standard iPhone Simulator build at `da0fa31` suspended presentation and
input while Control Center was open. In the original Temple, UIKit caused a
10.970-second gap between consecutive original ticks. Temple's physics clamp
kept the displayed stage timer from jumping, but the original runtime's raw
guest time still included the interruption: the difference between host and
guest clocks was 0 ms both before and after a second Control Center visit.

The iOS host now stops the original clock while the system has focus. The
in-game native menu and system inactivity have separate pause reasons; when
they overlap, the original game resumes only after both clear. UIKit keeps
receiving events while the original simulation is waiting. A short lock keeps
the clock state coherent between UIKit callbacks and guest reads. Host wall
time and pinned diagnostic playback retain their own clocks.

The test uses the original U.S. retail Temple (`t1`, room `NGCAVE`, replay
off) on iPhone 17 Pro Simulator, iOS 26.5 (23F77), on Apple M2/macOS 27.2.
It opens the actual Control Center, returns to live gameplay, then opens the
game's Control Guide, visits Home, and returns to the still-open guide.
The plan and command are in the [iOS touch guide](../../../../scripts/ios_ui/README.md).
LLDB reads the two clock offsets without writing game state; the app runs
normally between reads.

| Interruption | Wall-clock gap | First resumed simulation step | First three stage steps |
| --- | ---: | ---: | ---: |
| Control Center | 10.848 s | 17 ms | 47 ms |
| Control Guide plus Home Screen | 23.236 s | 18 ms | 64 ms |

The raw guest clock excluded 34.021 seconds. Each resumed row was exactly
one original tick after the previous row, and the same process registered
three independent 14-tick Move presses across the test. No old scan remained
held. The script rejects the same trace with zero guest-clock adjustment.
The renderer retried an unavailable drawable when entering Control Center on
both builds, then resumed normally after focus returned.

Simulator UUID `e65a9870-1155-3a48-9c1c-fd1db5f81456`; unsigned Ninja device
UUID `0b03b772-1782-3418-863a-4e9bbdfd29b5`; unsigned Xcode device UUID
`d95c38ee-b9af-38ed-a9ad-293720e278a6`. All passed the package audit.

U.S. V1.29W ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
Private traces, process logs, and XCTest screen captures are under
`build/mobile/ios-system-overlay/`. Physical hardware remains unverified.

## Renderer recovery

The earlier build still selected a frame after iOS marked the window
inactive, then treated its own drawable guard as a renderer fault. The
presenter now keeps queued work while the window is inactive, lets submitted
work drain, and wakes on foregrounding. It still reports unexpected
drawable failures while the window is active.

The same iPhone 17 Pro Simulator plan passed on the rebuilt app. Window
frame completions stopped for 10.839 seconds at Control Center and for
23.415 seconds across the Control Guide and Home Screen. The first 1.25
seconds after each return contained 75 and 76 fresh frames, respectively.
The same process excluded 34.227 seconds from the original clock and resumed
touch movement. It logged no presenter faults; the audit rejects the prior
run's fault log. Frame timings record completed submissions on Simulator,
not physical display acknowledgements.

Simulator UUID `86e31ad7-ac12-35af-9c39-69e2f8f8e9bd` and unsigned Xcode
device UUID `2462d509-1a88-3e60-a97d-93ef6dd914ff` passed the package audit.
The renderer trace, original tick trace, and XCTest result are under
`build/mobile/ios-present-resume/`.
