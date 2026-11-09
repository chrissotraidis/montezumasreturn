# iOS memory warning during Temple

The iOS host handles the UIKit low-memory notification through SDL's app
event watcher. It releases idle presentation targets and composites while
keeping textures leased by current or queued frames. The DirectDraw recorder
also releases recycled frame arenas and shadow buffers on its own thread.
The warning leaves the original simulation, audio, and profile in place.

On iPhone 17 Pro Simulator (iOS 26.5, Xcode 26.6, Apple M2), the regular
touch app ran the original Temple from the imported U.S. V1.29W ISO
(`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`).
The test posted the [UIKit notification](https://developer.apple.com/documentation/uikit/responding-to-memory-warnings)
in the running process with LLDB. The first run reclaimed 19,722,480 bytes
of idle texture allocations and 745,472 bytes of idle DirectDraw storage.
A repeat near Temple entry reclaimed 4,149,296 and 2,871,296 bytes,
respectively. The malloc allocator reported no additional release in either run.

The repeat stayed in the same process and continued from original gameplay
tick 66 through tick 3,262, with 3,360 recorded presentations in that interval.
The on-screen Move pad sent the original forward scan from tick 1,554 to
1,597. The original coordinates show Max moving 3.51 world units within
`NGCAVE` after the warning. One GPU completion timeout occurred around the
debugger stop in this repeat; the presenter retained the target and recovered.

Build with `./scripts/build_ios.sh --simulator` and install the normal app
on a booted simulator with the ISO imported. Launch it with
`SIMCTL_CHILD_RECOMP_KEYPAD=1`, `SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1'`,
`SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE` and `SIMCTL_CHILD_RECOMP_FRAME_TIMINGS`
pointing to writable trace files. Once Temple is active, use the process ID
printed by `simctl launch`:

```sh
xcrun lldb --batch -p "$APP_PID" -o 'thread select 1' \
  -o 'expression -l objc++ -- (void)[[NSNotificationCenter defaultCenter] postNotificationName:@"UIApplicationDidReceiveMemoryWarningNotification" object:nil]' \
  -o 'process detach'
```

Logs, traces, the touch result, and the screen capture are under
`build/mobile/ios-memory-warning-01/` and `build/mobile/ios-memory-warning-02/`.
The recorded sizes are allocations released by the app, rather than changes
in process memory footprint. The ARM64 device SDK build links; real device
memory pressure and performance remain unverified.
