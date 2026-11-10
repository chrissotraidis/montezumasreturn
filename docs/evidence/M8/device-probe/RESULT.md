# First physical-device capture workflow

**Simulator verification, 2026-11-09.** The device build compiles, but this
run did not connect or sign for a physical device. Xcode found no connected
devices or valid code-signing identities.

The regular iOS app accepts an explicit `MONTE_IOS_PROBE` run ID. It creates
a new private directory in the app's Library/Caches and records the main
executable's Mach-O UUID, device model, OS version, original campaign
trace, and window frame timings. The run uses the regular launcher and
gameplay, with no special level arguments or debugger.

An iPhone 17 Pro Simulator running iOS 26.5 used the verified U.S. retail
disc and a fresh test profile. XCTest started the original game, named
the player, selected Temple through the original campaign map, and
pressed and released Move. The same app session was stopped through the
three-dot menu before the capture was copied. Its UUID
`ee97246a-6013-3825-b066-d79002a33188` matched the installed package.
The audit reported 3,276 consecutive original live Temple ticks in
`NGCAVE`, 46 Move ticks, roughly 3.0 world units of movement, and 4,935
distinct completed window frames across the capture. The console recorded
the claimed Move touch and release. The renderer did not report display
acknowledgements on this Simulator run; window completions are reported
separately from actual display evidence.

The verifier rejected the capture in physical-device mode and rejected a
copy with a mismatched executable UUID. Runtime checks refused an invalid
path-like run ID and preserved all three files when the original ID was
reused. The previous Simulator test profile was restored.

Both ARM64 packages passed the package inspection. The unsigned Xcode
device executable UUID is `96685889-cf2f-3eb7-93b9-5afcc8efdc15`. Use the
[physical device instructions](../../../../port/ios/README.md) with a
signed app and retain the actual device report, console, screen capture
and three app files. The signed installation and device transfer still
need a physical run; this Simulator check validates the capture and audit.
Private artifacts are in `build/mobile/ios-device-probe/`.
