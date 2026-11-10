# Local source and Apple build provenance

**Local audit, 2026-11-09.** No source, package, or other artifact was
published. No Simulator or game process was launched for this audit.

The starting revision `38e80d0` had 404 tracked files and 223 reachable
commits. The source audit compared 863 unique historical path/blob
pairs with all 154 entries in the pinned U.S. retail extraction
manifest. It found no retail match or unexpected binary. The only
allowlisted binary was the independently generated launcher JPEG,
whose SHA-256 was `566e8bcc8632aa3d54d40b4842b2414704b4272ceb31b2903547cb3de1bf1748`.
The synthetic fixture test checked a staged binary with a text extension,
a renamed text file matching a synthetic disc entry, and a deleted
application bundle still reachable in Git history.

The mobile package verifier checked the bundled SoundFont and its
license, the FFmpeg notice, and the existing disc separation checks on
Simulator `6e9aca92-8b36-36dd-bacf-bd5fc538c4ef` and unsigned Xcode
device `6277d6fb-48f7-3ef1-a6c0-5d7de3f9120e`. It rejected an isolated
package copy whose FFmpeg notice was changed. The actual GeneralUser GS
bytes match the pinned toolkit copy; SHA-256:
`9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe`.

The downloaded FFmpeg, vkd3d, and SPIR-V Headers archives matched the
SHA-256 pins in the toolkit CMake files. The simulator link line identifies
the static SDL, FFmpeg, vkd3d-shader, Lua, and Rust graphics libraries.
The Mac executable's load commands identify separate FFmpeg dylibs.
The iOS SDK build and Simulator configuration both enabled the original
Smacker decoder and disabled GPL, nonfree, version 3, and networking in
FFmpeg. The local [release review](../../../LEGAL_AND_RELEASE.md) records
the dependency notices and gaps. Physical device detection found no
devices, and the Mac had no valid code-signing identities.

To reproduce after the usual local builds:

```sh
python3 scripts/audit_source_snapshot.py --history HEAD \
  --retail-manifest local/retail-us/.manifest.json
python3 -m unittest scripts/tests/test_audit_source_snapshot.py
python3 scripts/verify_ios_packages.py \
  build/mobile/simulator/ios/MontezumaReturn.app \
  build/mobile/unsigned-xcode-device/ios/Release/MontezumaReturn.app

kit=local/tools/recomp-toolkit
for target in aarch64-apple-darwin aarch64-apple-ios aarch64-apple-ios-sim; do
  cargo tree --locked --offline --manifest-path "$kit/graphics/d3d8-wgpu/Cargo.toml" \
    --target "$target" --edges normal,build --prefix none --format '{p} | {l}'
done
cargo tree --locked --offline --manifest-path "$kit/translator/Cargo.toml" \
  -p recomp-translate --target aarch64-apple-darwin --edges normal,build \
  --prefix none --format '{p} | {l}'
```

Private reports are in `build/mobile/release-provenance/`. The audit checks
tracked bytes and build inputs; it does not clear publication or verify
installation on a physical device.
