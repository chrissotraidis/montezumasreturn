# Xcode iPhone and iPad device build

The existing unsigned device build used Ninja. The signed build used Xcode,
and its project failed during generation before it could reach signing.
The first Xcode run reproduced two independent errors: Xcode rejected
configuration-dependent options on individual generated C sources, and the
renderer archive and bridge headers were assigned to two build targets even
though Cargo generates them together.

The fix keeps the lifetime-marker options on the generated sources and uses
Xcode's debug settings. The Rust build now has one target that owns the
renderer archive, response file, and both headers. Its consumers wait on that
target. A later compile exposed that Xcode did not apply ARC to the native
UIKit and Metal sources. Both targets now explicitly enable ARC in Xcode.

To exercise the same Xcode Release target without signing or a connected
device:

```sh
./scripts/build_ios.sh --unsigned-device --xcode
./scripts/verify_ios_packages.py build/mobile/simulator/ios/MontezumaReturn.app \
  build/mobile/unsigned-xcode-device/ios/Release/MontezumaReturn.app
```

The final build passed on Apple M2/macOS 27.2 with Xcode 26.6 (17F113) and
the iPhoneOS 26.5 SDK. The output is an ARM64 iPhoneOS app targeting 17.0,
UUID `c50fb63e-0616-38d5-abb4-f8d5e4026769`. The package audit confirmed
iPhone and iPad orientations, UIKit/Metal/CoreAudio linkage, six control
layouts, launcher artwork, and the exact generated guest symbol map.
The SoundFont and FFmpeg notice matched the Ninja device build. The binary
contains the original-video decoder, and the archived dSYM resolves a
translated game function to a generated source line. No original disc
files were packaged. The Simulator and Ninja device builds passed again.

Original U.S. V1.29W ISO SHA-256:
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.

The signed command still uses the generic iOS destination, and now requires
the finished app to pass signature verification and contain an embedded
provisioning profile. No valid signing identity or physical device was available
for this check, so this is not an M8 physical-device pass.

Private logs are under `build/mobile/device-xcode-validation/`.
