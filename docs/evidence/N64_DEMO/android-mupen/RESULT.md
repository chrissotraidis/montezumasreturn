# Android M64Plus FZ campaign startup

A player reported an immediate exit on their Android device. On a private
arm64 Android 15 virtual device, the published FZ 3.0.335-beta Java header
reader and native core both accepted the previously handed-off full campaign.
The original phone, app build and rendering profile have not been observed.

## Import results

| Cartridge | Size in bytes | Native core MD5 after normalizing byte order |
| --- | ---: | --- |
| Earlier full campaign in Downloads, little-endian | 62,259,200 | 3E698E48F50DB87A90FCE7E1D7477034 |
| Campaign built from 7409724, little- or big-endian | 62,259,200 | 5F5AF4AE7091FABACF6254495FDC256E |
| Temple built from 7409724, little-endian | 5,292,032 | C444FB07711E1C155C849A2A609B37DE |

For each file, the unmodified Java file constructor ran under Android ART and
returned a valid header, the expected cartridge name and entry PC 80000400.
The native arm64 core completed ROM open, header read, settings read and
close with its bundled game database. It left expansion memory enabled.
Both current campaign byte orders yielded the same normalized MD5. The older
handoff's file SHA-256 was
`b38503bd3a386b09c45a2667bfb49d04c6f0bf118a6b3db35544120de7e1eda4`.
These checks cover local file parsing and core import. Rendering, first input,
the phone's file picker, touch and Kishi mapping still require a gameplay test.

The comparison used the author's fz-master revision f3c381b, the Android 34
Java API, NDK 26.1.10909125 and the API 35 AOSP arm64 system image. The
private captures and build live under `build/landing/android` in the
native-landings worktree. The Android CPU startup probes and a separate
Mupen64Plus-AE frontend run are scheduled behind the standalone Temple test.
The AE frontend is version 3.0.246-beta and uses its own bundled core.
[Published FZ source](https://github.com/fzurita/mupen64plus-ae/tree/f3c381bcc58e4adce897aba323193d3f407e30e3)
· [AE Android package](https://f-droid.org/packages/org.mupen64plusae.v3.alpha/)
