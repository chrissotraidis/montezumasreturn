# ARM64 AOT startup

Mac: Apple Silicon, macOS 27.2 (26B123), Xcode macOS SDK 26.5.
Original game: U.S. retail V1.29W; exact ISO and EXE hashes in
[INPUTS](../../INPUTS.md). Toolkit revision: 05392effc17c354a7315fd0102d2a304925be80d.

The first translation produced 3,580 functions with 3,578 emitted bodies and
two entirely trapped bodies. The headless host and app are Mach-O ARM64
executables built with `RECOMP_PCODE_LIB` and `RECOMP_PCODE_BRIDGE` empty.
Private artifacts: `build/translate.log`,
`build/native/recomp/translate-report.json`, and successive run logs in
`build/native/first-boot` through `build/native/fifth-boot`.

The startup failure at the Watcom inline table was corrected. A subsequent run
passed GetLogicalDrives, GetDriveTypeA, GetFileAttributesA on D:, and
GetVolumeInformationA against the read-only ISO. It reached the V1.29 log
banner, DirectInput acquisition and the 320×200 indexed display mode.
Unsupported Miles calls stopped it before presentation. This proves original
startup code execution; game simulation and gameplay are not yet proved.

## Native front end and Temple transition

```sh
scripts/build_native.sh --regenerate
RECOMP_TRACE_IMPORTS=SmackOpen,MessageBox scripts/run_native.py
```

The rebuilt app presented the original indexed software framebuffer. It played
the disc's Utopia logo movie, with 11.2 seconds of non-silent native PCM in
`build/native/window-focus/audio.wav`. The native window rendered the title
(`build/native/window-framebuffer/live.png`) and accepted a name through
keyboard input. Fixing the GetWindowPlacement return state allowed the
game's original activation logic to leave the name menu. The game rendered
the map and accepted actual clicks through Temple and Level Start
(`build/native/window-placement/current.png`, `stage.png`, and `run.log`).

The latter run entered the event loop and began Temple startup, but trapped
at the unimplemented x86 ENTER in the original Watcom sorting routine.
It has not yet produced an authentic gameplay frame.
