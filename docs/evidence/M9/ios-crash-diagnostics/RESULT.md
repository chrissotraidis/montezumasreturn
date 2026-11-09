# Native iOS crash diagnostics

The iOS runtime used to print the original x86 registers and then call an
immediate process exit. A controlled abort in the installed Simulator app
confirmed that this skipped the native crash report. The host now prints
the same guest context, then lets the original fatal signal reach Apple's
crash reporter. For a synchronous memory fault it returns to the faulting
instruction with the default signal disposition, preserving the bad address.

Normal mobile builds now archive a private dSYM by build UUID. The
[Apple symbolication workflow](https://developer.apple.com/documentation/xcode/adding-identifiable-symbol-names-to-a-crash-report)
requires the exact executable UUID. `ios_crash_symbols.py` checks the report
and the archive before resolving app frames with `atos`. It does not use
the Simulator symbols for the device build, even when the app version matches.

The test ran the original Temple on an iPhone 17 Pro Simulator with iOS 26.5,
Xcode 26.6 and an Apple M2. The app used the pinned U.S. V1.29W ISO
(`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`).
Once gameplay was active, the test loaded a temporary Simulator-only fixture
and detached the debugger before the fault. The installed bundle was unchanged.

The abort test matched the app process, a native `EXC_CRASH`/`SIGABRT`, and
build UUID `610b983e-a76e-3c21-9b1f-ed44035b0965`. The app reported the guest
registers. The archived symbols resolved 91 app frames, including 20 with
file and line information. The existing player list and profile kept their
original digests, and the next test launched Temple again.

The protected-memory test produced `EXC_BAD_ACCESS`/`SIGBUS` in the new
process. Apple's report retained the same address the runtime printed
(`0x10b2d8000`). The archived symbols resolved 97 app frames, including
27 with file and line information. The same two profile files were
unchanged again. An older crash report with an unavailable UUID was rejected.

```sh
./scripts/build_ios.sh --simulator
./scripts/verify_ios_crash.py "$SIM_UDID" build/mobile/crash-abort-check
./scripts/verify_ios_crash.py "$SIM_UDID" build/mobile/crash-memory-check --fault memory
./scripts/ios_crash_symbols.py report build/mobile/crash-abort-check/MontezumaReturn.ips
```

Run the two tests in order on a test simulator with the newly built app
installed, the ISO already imported, and the game closed. Raw reports,
app logs, and the resolved JSON stay in ignored `build/mobile/` directories.
The archived evidence is `build/mobile/ios-crash-native-abort-01/` and
`build/mobile/ios-crash-native-memory-01/`.
The unsigned ARM64 device build linked and archived its own matching dSYM;
crash capture on physical hardware remains unverified.
