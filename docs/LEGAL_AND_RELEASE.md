# Local builds and release

The supported input is the owner-supplied U.S. English Windows retail
V1.29W disc fingerprinted in [Inputs](INPUTS.md). Local builds generate
ARM64 code from the retail executable. The mobile app bundle does not
contain the ISO, Windows executable, or level archives, but its native
executable still contains translated game code. Treat macOS and mobile
builds, guest symbol maps, and original game captures as private artifacts.

| Material | Where it belongs |
| --- | --- |
| Handwritten adapters, scripts, tests, patches, and technical notes | Tracked source. Reverse engineering notes document observations and addresses; private decompiler output stays out. |
| N64 README illustrations | Original SVGs use the menu labels from the N64 frontend and treasure counts from the campaign replay. The pyramid artwork was drawn for the README. |
| Launcher background | Tracked artwork. [Its provenance](../port/ios/art/README.md) records generation without retail assets. |
| Original ISO, executable, WPR levels, movies, and extraction | Ignored `ref/` and `local/`. Preserve the original input and compare its hashes. |
| Private Ghidra projects, generated C, compiled game, symbol maps, saves, and screenshots | Ignored `local/` or `build/`. Do not include these in a source snapshot. |

Run the [source audit](../scripts/audit_source_snapshot.py) before preparing
a source snapshot. It checks Git objects, so ignored or unstaged files
cannot hide a staged copy. Check the reachable history too if preparing
the existing history for review:

```sh
python3 scripts/audit_source_snapshot.py --staged
python3 scripts/audit_source_snapshot.py --history HEAD \
  --retail-manifest local/retail-us/.manifest.json
```

The manifest is optional on a clean source checkout. With it, the audit
checks exact matches against every audited retail file, even if renamed.
It also rejects unexpected binary files and private paths, and checks the
authored JPEG by digest. It cannot detect rewritten excerpts or establish
ownership or publication rights.

## Project credits

Montezuma’s Return! is the work of Utopia Technologies. This unofficial port has no affiliation with Utopia Technologies, WizardWorks, Take-Two Interactive or the rights holders. The original names and artwork belong to their respective owners.

The Apple port uses Lancelot de Ferrière and contributors’ [Recomp Toolkit](https://github.com/wraitii/recomp-toolkit), [SDL 3](https://github.com/libsdl-org/SDL) for display, audio and input, and [FFmpeg](https://ffmpeg.org) for Smacker movies. [Ghidra](https://github.com/NationalSecurityAgency/ghidra) supports offline analysis. The N64 implementation uses [libdragon](https://github.com/DragonMinded/libdragon) and [Tiny3D](https://github.com/HailToDodongo/tiny3d). The [component records](#dependencies-observed-in-the-private-apple-builds) and [N64 runtime notices](../n64/REVIEW_NOTICES.txt) describe the individual licenses.

## N64 menu font provenance

The Temple controls cartridge at source `00e3432` uses two typefaces from the pinned libdragon font gallery at `39d0d6096130836a65710da6730290701d060272`. The build rasterizes them into three font resources. Both the font gallery notes and the embedded TrueType name records were checked against the exact inputs.

| Resource | Font input and SHA-256 | Provenance |
| --- | --- | --- |
| Body and small text | Lato v1.104, `e82542aed8293f49fc83c4aaea566b1f6b4fc7a9ab5da11e6fb9bc0973b5324b` | Copyright 2010–2011 tyPoland Lukasz Dziedzic, reserved font name Lato. The file names SIL Open Font License 1.1. [Designer’s site](https://www.latofonts.com/lato-free-fonts/) |
| Headings | Abaddon v1.2, `536216782530466b949622ba9c28848c1925b2082d0f0f5b79f35b5993c1318d` | Nathan Scott. The gallery note and the author’s listing say CC0. The actual TTF name records 13–14 identify CC BY-ND 3.0. Retain both records and the author credit in the release review. [Author’s listing](https://caffinate.itch.io/abaddon) |

New review packages include the runtime and font notices beside the ROM and hash the file in the package manifest. The file carries the Tiny3D and libdragon notices, the SIL Open Font License text, the at01 credit and both Abaddon license records. The earlier controls ZIP recorded credits in Verification.md. [Packaged notices](../n64/REVIEW_NOTICES.txt)

## Source review snapshot

The private source review for `56860fa` is `build/n64/review/source-56860fa/Source.zip`. All 1,312 ZIP members matched their Git blobs. The audit checked 1,006 reachable commits and 4,945 path/blob entries against the 154-file retail manifest. The 5,598,581-byte ZIP has SHA-256 `aa62a04098ad3a73ce5bb202e1903fff23a8296e62a6f8d860f9d17d8da73c76`. From the extracted archive on the development Mac, all 220 host tests passed. With the same private staged assets, the extracted source rebuilt the 62,750,720-byte assembled Temple bonus diagnostic byte for byte. The owner’s Mac playtest remains deferred.

On 29 November the private source ZIP for `b8c0921` was extracted into a fresh directory. All 206 core tests and 11 script tests passed there using the existing host Python environment and compiler. The extracted tree had no linked retail data, saves, source disc or Git checkout. This checks the source distribution on the development Mac. The owner’s independent Mac build and playtest remain pending.

A second extraction of the same ZIP passed the README build on the development Mac. Its private copy of the supported disc supplied the data, and the build created its own extraction, translation, dependencies and writable profile. The translation reported 3,585 functions and emitted 3,583 bodies with two traps. The resulting arm64 app passed strict recursive code-signature verification and its Info.plist passed validation. An automated headless run from the fresh build directly entered and rendered each of the nine default stages and nine bonuses. All 18 probes confirmed their guest arguments and produced frames. This rehearsal covers source setup and level entry on the development machine. The independent owner's interactive playtest is deferred.

The private build log, doctor output and smoke report are under `build/n64/review/source-b8c0921/` in the main checkout. The smoke report is `mac-build/build/fresh-level-check/report.json`. The generated translation, app, original input and frames stay in that ignored directory.

The standalone Temple production build also completed from an unpacked source archive at `ec473c7` on this Mac. It used the rehearsal’s newly extracted retail data and existing pinned cross-toolchain, Tiny3D, fonts and Python environment. Its 202 staged asset hashes and both 5,292,032-byte ROMs matched the 29 November prewarmed Temple review. The archive had no Git metadata and was unpacked within another checkout. Its build identified the extracted sources by content and produced an empty source diff. The checkout build continues to record its own Git revision and changes.

The ZIP contains 1,249 files. Every member matched its Git blob and the history audit compared 4,540 entries across 887 commits against the 154 retail files. The private archive is `build/n64/review/source-b8c0921/Source.zip`, 5,496,008 bytes, SHA-256 `1810f413d75f2fc917a25d20b6ea29017d0e399ec8ed3c5dfaa4110d2e8fdb90`. The verification receipt and both extracted-tree test logs sit beside the archive.

The source bundle for the playable Temple–Cat–Lair handoff, finale playback
diagnostic and Halls projectile lights is at
`build/n64/review/source-3e01bfa/Source.zip` in the main checkout. Its
1,156 files matched the source commit. The history audit examined 718 commits
and 3,999 distinct path/blob entries against the 154-file disc manifest.
The ZIP is 5,352,269 bytes, SHA-256
`f267c1118db2ff8736bd53fd288b7f69db2c9a541623e00944df428cb89778cc`.

For a fresh revision, create the output directory and run:

```sh
python3 scripts/package_source_snapshot.py HEAD build/review/Source.zip \
  --retail-manifest build/disc-manifest.json >build/review/verification.json
```

The command audits the reachable history, archives the exact commit, checks
every member against its Git blob, and writes a checksum receipt. Use a fresh
output path for each handoff.

The source-only checkpoint for `44ad5cd` includes the three-stage continuous campaign test and Halls light timing. All 1,191 archive members matched their Git blobs. The reachable-history check covered 760 commits and 4,166 path/blob entries against 154 retail manifest files. The private archive at `build/n64/review/source-44ad5cd/Source.zip` is 5,409,973 bytes, SHA-256 `168ae474877482bbb478b264dab577c93079d0507117d49836279a868d3b1eae`. Its audit receipt is alongside it.

The private source archive for the 17-stage assembly and in-game HUD is
`build/n64/review/source-a3797a0/Source.zip` in the main checkout. Every one
of its 1,137 file members matched the corresponding Git blob. The audit of
698 reachable commits checked 3,912 path/blob entries against all 154 retail
files and reported zero issues. The ZIP is 5,315,908 bytes, SHA-256
`7163d0cedd65f9d18b9afc1bb67f72dd2a8451d40946505458cafe4dd695e673`.

The private source checkpoint for the earned-score cartridge and verifier is
`build/n64/review/source-0fb888c/Source.zip` in the main checkout. All 1,123
file members matched their Git blobs. The history audit examined 680 commits
and 3,817 entries against the 154-file retail manifest and reported zero
issues. The archive is 5,358,765 bytes with SHA-256
`31dc22c50d7926bee259d1f6ed77a0d5b73e612d2cb80a88ee31dfc1a3b5c88b`.

The private source-only handoff for `a88a1d0` is `build/n64/review/source-a88a1d0/Source.zip` in the main checkout. All 1,090 members matched their Git blobs. The history audit checked 604 commits and 3,596 path/blob entries against all 154 retail inputs, with no issues. The archive is 5,223,721 bytes, SHA-256 `fc9bf0e6eec588ccf5c232a4d1b3fc414da41974a8cfa0a70b00ef61401f4bc7`. This revision includes the Temple controls, campaign fixtures and partial assembly probe.

The source-history audit of the Temple HUD merge `7785b3c` checked 595 reachable commits and 3,545 path/blob entries against all 154 files in the retail manifest. It reported zero issues. Every one of the 1,077 source ZIP members matched its Git blob. The 5,205,767-byte archive and audit receipt are in the campaign-links worktree at `build/links/source-7785b3c.zip` and `build/links/main-history.json`. ZIP SHA-256 is `875c4901cfce2d715dc0ea0a455a4a36663c487490980831cc508ca2bbcd4bca`.

The private source bundle for `618a72c` passed a byte-for-byte check of all 1,074 ZIP members against their Git blobs. The reachable-history audit covered 580 commits, 3,483 entries and the 154-file retail manifest with zero issues. The archive is 5,262,160 bytes at `build/source-review-618a72c/Source.zip` in the Lair worktree. Its SHA-256 is `61eef0a61b9db1ebea0da65022b000c493f253e52f212a324306ebd522b5b862`.

The updated source archive for revision `10458d7` contains all 1,072 tracked files, with every ZIP member verified. The reachable-history audit covered 574 commits and 3,466 entries against the 154-file retail manifest and reported zero issues. The 5,257,185-byte archive is in the Lair worktree at `build/source-review-10458d7/Source.zip`, SHA-256 `7a8d78980e631e3ebf5b6390effa19b6d0e25bab474958631a658eaf59c0102d`.

Revision `27f0e49` passed the reachable-history audit across 558 commits and
3,358 path/blob entries against all 154 files in the pinned retail manifest.
The private archive at `build/source-review-27f0e49/Source.zip` in the Lair
worktree contains exactly the 1,057 files in that revision. Every member
passed ZIP verification. Its size is 5,233,358 bytes and its SHA-256 is
`9558ca8e3948f521c88d3b038eefb4e5ac030dd6cc45e71afd844b9b3ca77467`.
The reproducible command is
`git archive --format=zip --prefix=montezumas-return-27f0e49/ -o Source.zip 27f0e49`.
This is a source review checkpoint. The owner's Mac playtest and publication
decision are pending.

## Dependencies observed in the private Apple builds

The [dependency lock](../third_party/deps.lock.json) pins Recomp Toolkit at
`05392effc17c354a7315fd0102d2a304925be80d`. Its `LICENSE` and `NOTICE`
cover its own code and list bundled components. They do not license the
original game or the game's translated code.

| Component | Verified source and use |
| --- | --- |
| SDL 3.4.16 | Build checkout `fa2c02bb6e21974a89ea9824bc53c9932abe5f9c`; zlib notice in SDL's `LICENSE.txt`. Linked statically. |
| FFmpeg 7.1.1 | The source archive matched the SHA-256 in `cmake/Dependencies.cmake`. The LGPL-2.1-or-later libraries are separate dylibs on Mac and static on iOS. The mobile configuration has Smacker decoding enabled and GPL, nonfree, version 3, and networking disabled. Both mobile packages carry the matching FFmpeg notice. |
| vkd3d-shader 2.1 and SPIR-V Headers | The downloaded vkd3d and Vulkan SDK 1.3.268.0 header archives matched the SHA-256 values in `cmake/Vkd3dShader.cmake`. The iOS link uses the static shader library. Its source headers identify LGPL-2.1-or-later; the SPIR-V headers carry the Khronos notice. This is a shader dependency, not a Wine runtime. |
| Rust compositor and graphics | The renderer's Cargo lock pins wgpu and Naga at 30.0.1; each declares MIT OR Apache-2.0. The locked per-target Cargo trees record the rest of the dependency licenses individually. |
| Lua, miniz, TinySoundFont, minimp3, and Open Sans | These are identified in the toolkit's `NOTICE` and local license files. Lua, miniz, and TinySoundFont carry MIT notices; minimp3 carries CC0 1.0; the bundled Open Sans faces carry Apache 2.0. |
| GeneralUser GS 2.0.3 | The bundled SoundFont matches the toolkit's unmodified copy and its own license. Both mobile packages contain that license. This is separate from retail disc audio. |
| Offline build and audit tools | Ghidra and the translator generate local code, but do not run in the app. The translator and graphics have separate Cargo locks. Toolkit Python tool dependencies are pinned in `tools/requirements-library.txt`. |

The [local audit evidence](evidence/M12/local-provenance/RESULT.md) records
the exact checks and the command for each Cargo target.

## Compatibility and publication status

The [local build instructions](../README.md) require the matching disc.
The native macOS campaign passed on Apple Silicon. The same original core
passed the full campaign on iPhone and iPad Simulator. The iOS device SDK
build compiles for ARM64 with a 17.0 deployment target; a physical iPad Pro passed disc import, touch controls and Temple gameplay. A full physical-device campaign remains unverified. Use the
[device instructions](../port/ios/README.md) when hardware and signing are
available.

The source beta excludes personal builds. No rights clearance for distributing game content has been obtained.
The current private package has FFmpeg and SoundFont notices but does not
include a consolidated set of notices for vkd3d, SPIR-V, or the Rust graph.
Before any publication, review the exact source or binary candidate and
its notices, the statically linked components, and the rights for the
material it contains. The source scan and local runtime tests do not clear
an app package or the repository for publication.

The private source checkpoint for `8b04f1b` includes the Temple cold-restore report, the sixth campaign map and the Halls request dispatcher. All 1,209 archive members matched their Git blobs. The audit compared 4,273 distinct path/blob entries across 792 reachable commits against all 154 retail manifest files. The 5,435,322-byte archive is in `build/n64/review/source-8b04f1b/Source.zip` with SHA-256 `f0c0f361a808160e450d1d1051f98b514c2b2c0700985620d5f43e33d9e697ff`.

The source checkpoint for the map-persistent campaign and earned ending is `build/n64/review/source-cc06c93/Source.zip`. All 1,222 members matched their committed blobs at cc06c93. The reachable-history audit checked 826 commits and 4,384 path/blob entries against the 154-file retail manifest. The ZIP is 5,455,421 bytes, SHA-256 `b140b6575608831d498c31596c8d4db8891d9bcaaac0867fcefdb844a589b0f9`.

The private 29 November source archive at `build/n64/review/source-783d4a1/Source.zip` includes the room-indexed Temple renderer, the Bonus 8 crossing and the archive build and packaging fixes. All 1,263 members matched their Git blobs. The history audit covered 911 commits and 4,614 distinct entries against 154 retail files. SHA-256 is `9dcddc255e9ef9b3efba430f51d34536846f5298aaf43ae0a3f46d2be354f5e5`. Its freshly extracted source passed 210 core tests and 11 script tests on the development Mac.

The private source checkpoint for `e31b264` is `build/n64/review/source-e31b264/Source.zip`. Its 1,273 archive members matched the Git blobs. The history audit covered 925 reachable commits and 4,661 distinct entries against 154 retail files. The 5,531,121-byte ZIP has SHA-256 `057196725d10e373c3e6b462413795c7c2236350117ed95fddb32244beca897a`. Its extracted tree passed 212 core and 11 script tests.

Starting from that extracted ZIP and a separate clean checkout of the same revision, the documented demo command produced identical 5,292,032-byte standalone cartridges in both byte orders for both renderer configurations. Standard little-endian SHA-256 is `20cb2684645c711adc091b80c723add45ecf98a465e068bc5840e06b70c8cc24`. The ParaLLEl-N64 configuration produced `80be1c69ebc571d3c53ae58cc82598452ebd4f931315db39e53710ca76e83372`. Both used the locally supplied audited game data and prepared toolchain. The staged assets matched the earlier indexed emulator review packages. The whole-ROM hashes above identify this source-build receipt specifically. Use the independently playtested packages for the controller and pacing evidence.

The source review at `build/n64/review/source-28ae1e8/Source.zip` contains 1,288 Git-verified files. Its SHA-256 is `97ad0d0c7744270aa705ed8217a681675937af00fcb024d9a738367fe45eeca4`. The audit checked 957 reachable commits and 4,755 path/blob entries against all 154 retail manifest entries. Extracting this ZIP and supplying the private reference tools and retail inputs rebuilt the 27-layout earned Temple Boss Start preview. All 2,725 staged files matched, as did both production ROM byte orders. [Rebuilt cartridge](evidence/N5/alternate-exits/RESULT.md#earned-temple-boss-start-on-the-cartridge)


## Source rebuild of the 27-layout campaign

The private review ZIP at `build/n64/review/source-4a179e6/Source.zip` contains 1,292 source files, each verified against its Git blob. The reachable-history audit checked 975 commits and 4,820 path/blob entries against the 154-file retail manifest. The archive is 5,567,468 bytes, SHA-256 `a1639ebcd94967fd111c51e483057e188dc5ec6e9a31534ffa59358cb13f5751`.

The extracted archive passed 217 core tests and 11 script tests. With the private retail data and local toolchain supplied separately, `bash scripts/n64/campaign_assets.sh source-enemy-counts boss-starts` regenerated all 2,725 staged files and reproduced both byte orders of the 62,242,816-byte campaign with enemy counters. The production cartridges, input data, screenshots and saves remain local. [Production checksums and cold loads](evidence/N5/alternate-exits/RESULT.md#enemy-counters-at-an-earned-checkpoint-and-after-cold-load)

At integrated revision `32f8213`, two fresh conversions and a third conversion from the extracted source ZIP produced identical 27-layout campaigns. All 2,725 staged files matched across the builds, including the regular, boss and bonus layouts and the ending. The extracted source passed 221 tests. Rebuilding requires supplying the private retail inputs and toolchain separately.

| Private review output | Bytes | SHA-256 |
| --- | ---: | --- |
| Source ZIP (1,320 Git-verified files) | 5,615,460 | `27f12fcf8b1858bf53675494911c9c62be0ecd0b4ea341747a03bd2812dc6c44` |
| Production campaign, big-endian | 62,259,200 | `15bfc1ccd9f28275caa46a0da6b3334761c733b5e42939038266cef95db40282` |
| Production campaign, little-endian | 62,259,200 | `b38503bd3a386b09c45a2667bfb49d04c6f0bf118a6b3db35544120de7e1eda4` |

The archive audit covered 1,022 reachable commits, 4,996 path/blob entries and 154 retail-manifest files. Local receipts are under `build/n64/review/source-32f8213/`, including the extracted-suite log, staged comparison and production hashes.

### Rebuilding the landing-camera review cartridges

The source ZIP at revision `6a16aa9` passed the reachable-history audit across
1,064 commits and 5,176 path/blob entries against the 154-file retail manifest.
All 1,341 archive members matched Git. The ZIP was 5,657,780 bytes with SHA-256
`bb36e45c1125abe0faa9151abe10c50dd1ce7a98671f09e936bc910b3ce0025e`.

With private inputs and the pinned SDK supplied separately, the extracted
source passed 222 core and 11 script tests. The ordinary standalone and
27-layout campaign build commands both reproduced the little-endian files in
the 7409724 private handoff byte for byte.

| Cartridge | Bytes | SHA-256 |
| --- | ---: | --- |
| Temple | 5,292,032 | `9e7e9f312acc05c0c43a68a24a9790d855e861ec58ad20fdfcd6f2c668412322` |
| Full campaign | 62,259,200 | `fd6ae76575b642f5bbc171d85f0e8eeec2ca65556a010a8cb102e157d1eda73f` |

Private receipts are under `build/n64/review/source-6a16aa9` in the
native-landings worktree.

### Reproducing the Android Temple and campaign render trial

The private source review ZIP for `4573f4a` contains 1,365 files. Every
member matched its Git blob. The audit covered 1,098 reachable commits and
5,340 path/blob entries against the 154-file retail manifest. The ZIP is
5,715,411 bytes, SHA-256
`5bbfd7e19a29ae295b054d6f532e1a0149a523906225d008b2a0b605f8cba555`.

On the development Mac the extracted source passed 224 core tests and 11
script tests. With the private retail data and pinned tools supplied
separately, the normal standalone and campaign build commands
(`MR64_PLAYER_OPENING=1`, `rdp-compat`, campaign mode `boss-starts`)
regenerated all 2,736 staged campaign files. Both the big-endian and
little-endian images matched their respective checkout builds byte for byte.
The extracted source also reproduced the complete private Android ZIP,
including both profiles, playing guide, notices and checksums, SHA-256
`13a2ea23c332cd6b90879b584a9c84b8a14e13bd7ca007ef298783d6fb2d7120`.
Receipts are under `build/n64/review/source-4573f4a` in the development
worktree. Physical-device and second-Mac checks remain open.

### Rebuilding the sidestep trial from source

The source ZIP for revision `52be149` contained 1,375 files verified
against Git blobs. The audit compared the 154-file retail manifest
against 5,382 path/blob entries across 1,102 reachable commits.
The ZIP's SHA-256 was
`278e4ac70736fd149bd1211f7cff413f0e5d1681a77a7ef549f2b772e544d55e`.
The extracted source passed 225 core tests and 11 script tests on the
development Mac. With private retail inputs and the pinned toolchain
supplied separately, all 2,736 staged campaign files matched the checkout.
Fresh standalone and assembled builds reproduced the complete Android transfer ZIP byte for byte, including the profiles,
notices, guide and both little-endian cartridges. Its SHA-256 was
`66b9aa2e6dea56eb20e7389e43b86983cb35b078db1e092db34a8bcc93c38988`.

## Rebuilding the diagonal walking playtest

The source ZIP for revision `9df34b8` matched 1,377 Git entries. The audit checked the 154-file retail manifest against 5,399 path/blob entries across 1,105 commits. Source ZIP SHA-256 was `b4523f97d5c64084297b273491b43c35698c4d04c35f6c7fc5493a888e631c14`. The extracted source passed all 225 core and 11 script tests on the development Mac.

With private inputs supplied locally, all 2,736 staged campaign files matched the checkout. The independent builds reproduced both cartridges and the complete Android transfer ZIP byte for byte. Transfer ZIP SHA-256 was `b9c7debdbda9c0e6ceec68ef1660a166a48706e71890021ccd41ede3bd41ec2f`.

## Rebuilding the resting-foot Android playtest

The private source archive at revision `2baf7c4` matched all 1,377 Git
entries. Its SHA-256 was
`59b844f4f9b42a0d8cb037d29878b3d1929ac944e8f8a68880e92c297fe7acff`.
The history audit compared 5,420 entries across 1,108 commits with the
154-file retail manifest. The extracted source passed 225 core and 11
script tests on the development Mac with its selected Xcode SDK.

Rebuilding both cartridges from that archive with private retail inputs and
the pinned toolchain reproduced all 2,736 staged campaign files, both
interactive ROMs and the complete transfer ZIP. The ZIP SHA-256 was
`528171fdd7eea27938a8931494130de133c3e60af981f9815b13409eb43b1159`.
The exact standalone little-endian file saved and cold-restored a mid-rest
frame. The exact assembled file reached NGCAVE and paused on the virtual
Android device. [Playable cartridge checks](evidence/N64_DEMO/temple-interface/RESULT.md#resting-feet-in-the-android-cartridge)

## Turn-release playtest rebuild

The source archive at `aee3b49` matched 1,377 Git entries. Its audit checked
5,428 history entries across 1,110 commits against 154 retail manifest
files. Source ZIP SHA-256 was
`8024c396b327b593e8793e16b7f16d18f81db37e81d4d86ddf4502a499722947`.
The checkout passed 225 core and 11 script tests. The checkout rebuilt
its assets from private inputs. A separate compilation from the
extracted source reused the preceding verified build's staged Temple and
campaign assets. Both builds produced identical little-endian cartridges
and complete Android transfer ZIPs. The transfer ZIP SHA-256 was
`67819aae7517e68b5e24a782b61fd4cb55bf9b43e900787a210ecd1577595c68`.

## Cave pacing playtest rebuild

The source archive for `1441caa` matched all 1,377 Git entries. Its audit
checked 5,431 history entries across 1,112 commits against the 154-file
retail manifest. Source archive SHA-256 was
`424ec91b70d46a0ab911c3f9fe3297e30180d608e75f4761460d97d68f83c720`.
The checkout passed 225 core and 11 script tests and rebuilt both
cartridges from the private retail inputs. A separate build from the
extracted source reused the verified staged assets from the resting-foot
build. Both little-endian ROMs and the complete transfer ZIP matched byte
for byte. The private package is `Montezuma-Cave-Pacing-Playtest.zip`
with SHA-256
`96cda9bae55ca2537caf91ab3e26a7b34ef35e72c989cc74fdab33ffb86040f7`.

### Updating the Android guide and testing handoff integrity

The guide now identifies the FZ startup failure and gives separate
title-load instructions for standalone Temple and a selected campaign
stage. The packager reads back each member and publishes the verified
archive with exclusive creation. A regression test simulates failed
readback, retries successfully and verifies that an existing handoff is
preserved.

The updated private package is `Montezuma-Cave-Pacing-Playtest-Guide-2.zip`,
SHA-256 `ab0740fa0361ef213750b7d001a9e002429764c68f5e379c17825bee3ecd5066`.
The guide and checksum list are the only changed members. Both cartridges
and their profiles match the first cave pacing package.
[Cross-version restore checks](evidence/N64_DEMO/android-mupen/RESULT.md#cold-upgrading-standalone-temple-and-campaign-stage-saves)

The audited source archive at `ab4e90a` contained 1,378 files. The audit
checked 1,114 commits and 5,442 history entries against the 154-file
retail manifest. Running the packager from that extracted source with
the same private inputs reproduced the guide update ZIP byte for byte.
All 226 portable-core tests and 11 script tests passed.

## Rebuilding the corrected Temple slide playtest

The source ZIP for `b8d5665` matched all 1,379 Git entries. The
reachable-history audit checked 1,119 commits and 5,463 entries against
the 154-file retail manifest. Source ZIP SHA-256 was
`0c68151ebcfac2d1bae6b027a7a18fc50c0f9a20cd7165d391eb3e9ba831c21c`.
The extracted source passed 226 core tests and 11 script tests.

The checkout built both interactive cartridges from the private retail
inputs. The Android Temple ROM passed its 213-file filesystem check.
The Android campaign ROM passed its 2,736-file check, including both
ending streams, and occupied 62,373,888 bytes. A separate build from
the extracted archive reused the previous playtest's staged assets and
reproduced each little-endian ROM and the complete Android ZIP byte for
byte. The ZIP SHA-256 is
`c9f93f9c0441526fd3b885f84e337ecaea99086f4ffd522f5da6ecb425380e80`.

The private transfer file is `Montezuma-Temple-Slide-Playtest.zip`. Its standalone and campaign cartridges passed the [Android opening and save checks](evidence/N64_DEMO/android-mupen/RESULT.md#playing-the-corrected-slide-and-restoring-the-previous-android-campaign).

## Rebuilding the graphics-memory revision from GitHub

A fresh clone of the published N64 branch supplied source commit `74fb985`.
The private source ZIP matched all 1,379 tracked files. Its history audit
covered 1,125 commits and 5,480 distinct entries against the 154-file retail
manifest. The ZIP's SHA-256 was
`38bfb9b6b60a4ed695dad47f18b2bb937e270120b85397d15554eedfb07b2685`.
The extracted source passed 226 core tests and 11 script tests.

The release history check now detects a shallow clone that ends at a commit
whose parent is missing from the reported ancestry. Tree and index audits can
still inspect the files available in that clone. The regression fixture
removes a private file, clones just the clean tip, and verifies that fetching
the ancestry exposes the private historical path before packaging.

Temple asset conversion also accepts an external SDK selected by
`N64_INST`. The music cache identifies the audio converter by its bytes.
Moving an identical SDK reuses the cache and replacing the converter changes
the cache key. All 213 Temple asset files matched in a conversion using the
external SDK path.

Starting with empty conversion caches, the extracted source rebuilt the
standalone Temple and all 27 campaign layouts from the private retail inputs.
This reused the installed toolchain, fonts and MIDI dependencies. Both new
cartridges were byte-identical to the development checkout's builds. The
campaign filesystem check verified 2,736 files, including both ending streams,
in a 62,373,888-byte ROM. Packaging these new cartridges also reproduced the
private ZIP built from the previously staged assets, SHA-256
`c36b45559f47f0236c95c440cd4710ec6c96ae9075b0b059f5cb2d9e343c8bd3`.
Android gameplay verification of this revision is queued separately.

## Rebuilding the first-person lighting revision

A fresh GitHub clone at `9a1b993` supplied the source for both Android cartridges. The source ZIP matched all 1,389 tracked files. Its reachable-history audit checked 1,140 commits and 5,533 distinct entries against the 154-file retail manifest. The extracted archive passed 228 core tests and 12 script tests.

Using the installed SDK, fonts and MIDI tools, the extracted source converted the private retail data into a fresh build directory. The standalone Temple contained 213 verified files. The campaign contained 2,736 verified files across all nine normal levels, nine boss starts, nine bonuses and the ending. Both output ROMs matched the development builds in both byte orders. The complete Android ZIP matched byte for byte, with SHA-256 `9f6b397842145a1696d995936f2cf94893f0b5f59a1f933aecf6b2017a2375d9`. The earlier phone playtest download remains available while this revision awaits emulator playtesting. [Android rebuild commands](N64_DEMO.md#transferring-both-builds-to-android)

The standalone desktop review packager also reads back every archive member before publishing its checksum and ZIP. With the above Temple build, an injected readback failure left both output paths unused. A subsequent package contained the verified cartridge and excluded user saves. A matching checksum left by an interruption allows a retry, and a conflicting existing checksum is preserved.

### Rebuilding the integrated authored-contact cartridges

The audited source ZIP for revision `b080c6f` contained 1,401 files. Its SHA-256 was `28b4220c9add29c3e1cb5a8f5d9bb442b08be9205a0c3a166fd8fe1f3bc29eeb`. From the extracted source and the private staged assets, the SDK linked byte-identical standalone Temple and campaign cartridges. The archived Temple converter also regenerated all 196 of its output files byte for byte using the private disc and the configured audio tools.

| Private RDP compatibility build | Canonical .z64 SHA-256 | Little-endian .n64 SHA-256 |
| --- | --- | --- |
| Standalone Temple | `881dc1f7eda63a83ae7b5564791402a2dbf306feff42e83893ff5221baceff86` | `396175adf772e5c19967b7080493062129b9bd90a592e097ef3599ea1ed2b73b` |
| Assembled campaign | `ababbc9617ad25d517e06cce836b2d4925aa547ddf7cf51d0105ebf75df1f570` | `2982aa6c745e9191b7ae37e91d7509656632b7f905c0fecdbefe29c364aad77f` |

### Rebuilding the squared-distance revision from GitHub

A fresh clone supplied revision `6ed5933`. The source ZIP matched all 1,404 tracked files. The audit checked 1,172 reachable commits and 5,647 distinct entries against the 154-file retail manifest. The private source ZIP's SHA-256 was `e2f8045c2771f1faa5616ef6eb566401bfcbe357005888ae40fe75053b242eb0`.

The extracted archive started with empty asset and audio caches. The ordinary demo and boss-start campaign build scripts reconverted the private retail inputs using the installed SDK, fonts and MIDI tools, with first-person controls, authored Temple contacts and the RDP compatibility renderer enabled. The linked ROMs matched independent development builds using the previously staged assets. The cartridge checks verified 213 files in Temple and 2,736 files in the campaign, including both ending streams. The campaign room-music check covered all 27 layouts.

| Interactive cartridge | Canonical .z64 SHA-256 | Android .n64 SHA-256 |
| --- | --- | --- |
| Temple | `952156839995fa0b923e0cc5103220da2378902de866f816541d5a2c6336a999` | `efcf3a910e3983a3ea23d5b04c9ac0d847910423d91a7d92f21f02affaf5dc55` |
| Full campaign | `12d05ea261bdc1ae8b348daaf45df29738ac0643e34f17d63da68b1611e3db64` | `c89ed30b0a233d0d9eac38cb2d51f9bc9ac4f334dc7ec66251d21b5cf4357a06` |

The private Android package, including both profiles and play instructions, passed archive readback with SHA-256 `fb147a2255036f12fce5ca19e9ccb406fe839ef216130294cd75e4e519dfbfd1`. Android timing for this revision remains under test.

### Shaft camera playtest package

The standard authored-contact Temple and campaign builds from `ad94519` each reproduced a separate build made with the previously staged assets. The cartridge filesystem checks covered 213 standalone files and 2,736 assembled files. The Android packager checked both ROM byte orders and matched the per-game settings to the launcher. Reading the finished archive verified every member.

| Private output | SHA-256 |
| --- | --- |
| Temple-Demo.n64 | `521bedbcf1835a0a929d300a62541aef30527c90f1b2d300419e6e4518451547` |
| Campaign-Entry.n64 | `5fd89273204edfb232beb10ccfd3e24fae97bcbe942e5399bb8ad6fa0785abbf` |
| Android transfer ZIP | `8ab9c920b7348d3639a43e3d471070737645b1ff2d8ba003c7d189538d8235b6` |

The separate assembled diagnostic contained 2,745 files, including the nine controller recordings. Replaying the exact staged assets on the host reproduced every gameplay row across 435,510 inputs from the nine normal routes. Android and cartridge playback of this revised diagnostic remain pending.

A fresh GitHub clone of `ad94519` reproduced the distributed shaft-camera Android ZIP byte for byte. The source archive audit matched 1,406 files to Git and checked 1,178 commits and 5,675 distinct entries against the 154-file retail manifest. The audited source ZIP had SHA-256 `59e7467d379fbb5784cf1dc69e1d3e817a8d94c6a847510eae1334d80299edf8`. Starting with empty conversion caches, the extracted archive rebuilt both cartridges from private retail data using the normal demo and campaign commands. The resulting Android package had the same SHA-256 as the private playtest download above.

### Android playtest with the ordered ending

The private `Montezuma N64 - Temple and Campaign 166dadf.zip` contains the production standalone and full-campaign ROMs from the normal authored-contact compatibility build commands. The package SHA-256 is `83e4a5c23d03a3218d9b19fac11cf574472288b2e5a27feec437f7abf9992164`. The Temple ROM SHA-256 is `91a85c62b1f3a42a82049e3ef6cf272d3c97e4f394e954f6e961356a82cf59c2`. The campaign ROM SHA-256 is `c9353d9b6f733e2470702fdb40123e5dfbe99d771ced3881bba6bf65bbc0e30c`. The filesystem audits covered 213 and 2,736 entries. The ZIP also includes the matching per-game ParaLLEl options and Android guide.

Both exact little-endian ROMs booted from the title, accepted controller inputs and saved to fresh Controller Paks on virtual Android 15. Fresh core processes loaded Temple at 15.167862 seconds (CRC `66484c86`) and the campaign at 15.087863 seconds (CRC `c344159e`). Independent checks read both Pak directories and verified their saved bytes against the cartridge receipts. After the loads, Temple emitted 55,458 stereo frames and the campaign emitted 55,396. The corrected ending passed the separate earned Halls save and map test. A subsequent virtual Android New Game replay reached the final map. Movie color and elapsed timing, uninterrupted gameplay audio, physical Android/Kishi and physical N64 remain open. [Android ending and audio results](evidence/N5/ending/RESULT.md#uninterrupted-virtual-android-new-game-through-the-ordered-ending)

A clean GitHub checkout of `166dadf` reproduced the private Downloads ZIP byte for byte. The source audit checked 1,409 files, 1,189 commits and 5,706 history entries against the 154-file retail manifest. Its source ZIP had SHA-256 `59da8f2b12df1196a6e1746c7d6f8caab91ab1af7524f67ddf417ba605b0a737`. The extracted archive rebuilt both ROMs with fresh conversion caches.

### Rebuilding the Temple and campaign room-visibility update

A fresh GitHub clone at `794bab7` supplied 1,411 tracked files. The source snapshot audit checked 1,205 reachable commits and 5,740 entries against the 154-file private retail manifest. The extracted archive passed 238 core tests and 12 script tests.

Starting from empty conversion caches, the standalone and campaign build scripts regenerated the cartridges using the private retail input and installed toolchain. The filesystem checks verified 213 files in Temple and 2,736 in the campaign. Both Android ROMs and the complete transfer ZIP matched a separate development build byte for byte. The host renderer selected identical ordered room lists at all 435,519 sampled campaign positions before and after moving static link classification to stage load. Android pacing and save/load checks for this build are pending.

| Private artifact | SHA-256 |
| --- | --- |
| Standalone Temple .n64 | `f2086541bbc32d995e2ad013d31c4257b8f73541d114ffece242fa98b582c0df` |
| Full campaign .n64 | `00d4b3ba575b641b953557050135b26690b6613be2ce17843df8beac5f3321c8` |
| Android transfer ZIP | `062f4f4cc66a77734ab8dd189eeacab9d89f2bb796a6a41aac1abb472c2098d8` |

### Rebuilding the portal depth update

A fresh GitHub clone at `aca8a62` supplied 1,415 source files. The private
source snapshot audit checked 1,220 commits and 5,770 history entries against
the 154-file retail manifest. The source ZIP SHA-256 was
`c2f74b2efcfa20621f4a912827e6ce18379e580e82c4a51d0574f2d48364d4b1`.

The extracted source and empty conversion caches rebuilt standalone Temple
and the boss-start campaign with first-person controls, authored Temple
contacts and the RDP compatibility renderer. Both ROMs and the complete
Android ZIP matched the private development builds byte for byte.

| Private output | SHA-256 |
| --- | --- |
| Temple-Demo.n64 | `05a500f35d56f76779074252cd4abaab1f08a12cb5ea42e211ec8fe2f41b368c` |
| Campaign-Entry.n64 | `b7ca05b27a426d44a1dc37cc6f0480c25469def2aa70362220fc34f0bffb87bd` |
| Android transfer ZIP | `26991e956b1ca368a5276b41b6d6506a65d17dda1e18cc740eabc9b44585af47` |

On virtual Android 15 with ParaLLEl-N64 and CXD4, both production ROMs
entered the Temple cave from New Game and wrote generation 1 to Controller
Pak slot A. A fresh emulator process reopened each note and resumed stereo
audio. The stage time, note size and CRC agreed between save and load.

| Cartridge | Restored stage time | Note bytes | CRC | Resumed stereo frames |
| --- | ---: | ---: | --- | ---: |
| Standalone Temple | 15.199862 s | 12,816 | `5c090eab` | 55,458 |
| Full campaign | 15.167862 s | 12,833 | `bc5fff79` | 55,390 |

Both ROMs inside the private Android transfer ZIP matched the files used in
these four runs by SHA-256. The ZIP passed its member CRC checks. The
playtest copy is named `Montezuma N64 - Temple and Campaign aca8a62.zip`.
Physical Android, physical Kishi and stock M64Plus FZ remain open.

### Rebuilding the placed-sprite update

A clean clone of GitHub revision `0733482` supplied 1,416 source files.
The source snapshot audit checked 1,232 commits and 5,809 history entries
against the 154-file retail manifest. The private retail extraction and pinned
toolchain rebuilt Temple and the campaign from empty asset caches. Both ROMs
and the transfer ZIP matched the development outputs byte for byte.

| Artifact | SHA-256 |
| --- | --- |
| Source ZIP | `736ebb029be7cd9a2bb8258cf5a3ad4f842cac0fe4fd635b2869f33eeca3464d` |
| Standalone Temple .n64 | `7b152d049dae5a23059bb59ee43ede0e08f65816222d9f116fb2cb7b58afcc9e` |
| Campaign .n64 | `4d2e8459ca0c90f23f85644803d08e31900e45674dd937663310b92d5d2fe3f7` |
| Private Android ZIP | `29076cdf8484c4897b57edcdef3e2d13eb6341c72fcfb4bf37be18d51d4df4b2` |

The clean cartridge audits covered 213 files in Temple and 2,736 in the
campaign. Production Android framebuffer and prior-save upgrades are queued.

### Rebuilding the Controller Pak read-error fix

A fresh GitHub clone at `fe81a67` supplied the source archive. Its audit
checked 1,422 files, 1,241 history commits and 5,835 history entries against
the 154-file retail manifest. Starting from empty conversion caches, the
archive built the standalone Temple and the 27-layout campaign with the
authored contacts, first-person player and RDP compatibility settings.
Both ROMs in both byte orders and the Android transfer ZIP matched the
development outputs byte for byte. The two DragonFS images were also
byte-identical to those in the preceding sprite-renderer builds.

| Artifact | SHA-256 |
| --- | --- |
| Source ZIP | `27fa27a7f7cee428769abf9a0e87ae06d628bf5cc3e8a3da678e80b209737cec` |
| Standalone Temple .n64 | `ec83e77b4c3d32418d498503651e1963227e67752f880fed3f023bbd9da9071b` |
| Campaign .n64 | `f53ac6de5461424abb80c6e63df15d6839688daab033cce8f9fff6d7c0c2b803` |
| Private Android ZIP | `529ab253d2d7bc79f392a48b9c25e8831247646973ef0d156da915c4d21a9197` |

Android interactive checks on the corrected ROMs are pending. The private
`aca8a62` package remains the tested Android transfer build.

### Rebuilding the Lair collision change

A source archive from a fresh GitHub clone at `230a198` built both interactive
ROMs and the private Android ZIP from empty conversion caches. The audit
checked 1,422 source files, 1,252 history commits and 5,857 history entries
against the 154-file retail manifest. Both little-endian ROMs and the ZIP
matched the development outputs byte for byte. The development ROMs passed
their 213-file Temple and 2,736-file campaign DragonFS audits.

| Artifact | SHA-256 |
| --- | --- |
| Source ZIP | `6909eebc7559df4e2a4b8070871eb31f976f8adf3ff39c7bf1bfbd26f9f5c7b9` |
| Standalone Temple .n64 | `e85f2472bdc4036eb48836a45c9f99834242bc80170c035c6cc23db252fa0046` |
| Campaign .n64 | `c9d895fbe76a427badb2e3f44139d913b355d512277486390535e0fcd637ab1f` |
| Private Android ZIP | `4dbbacff7a1b1b47d5c4267d57ae5f1a83c50a5aa4dc530f2b73aa40617480d5` |

The standalone and campaign build scripts now finish writing the converted
little-endian cartridge in a temporary directory before publishing its final
name. For both production inputs, a forced 4 KiB write limit failed without
leaving an output ROM. Two concurrent retries then produced one complete
output and one existing-file error. Both outputs matched the previously
verified conversions byte for byte (5,423,104 and 62,390,272 bytes).

### Android playtest package from 230a198

The private download is `Montezuma N64 - Temple and Campaign 230a198.zip`,
SHA-256 `4dbbacff7a1b1b47d5c4267d57ae5f1a83c50a5aa4dc530f2b73aa40617480d5`.
Both archived ROMs matched the copies played on virtual Android 15 with
ParaLLEl-N64/CXD4. Both saved in Temple, cold-loaded the same slot, generation,
CRC and stage clock in a fresh process, and resumed with 55,460 stereo frames.
The standalone build also reopened an earlier earned 84/84 save, reproduced
the 65,450-point scorecard, and restarted at 0/84 through Play Again. All
32,768 loaded Pak bytes were preserved. Stock M64Plus FZ and physical
controller compatibility are still open.

A separate clean GitHub checkout at `cb73316` produced a source archive of
1,426 files. The audit covered 1,262 commits, 5,883 entries and all 154 retail
manifest files. The extracted source passed 241 core tests and 12 script tests
with the installed Mac SDK. Its two ROMs matched independent builds at the
same revision. Compared with the 230a198 download, the only changed cartridge
table member in each ROM was the debug symbol file. Both stripped executables
and both DragonFS images matched. The separately rebuilt ZIP SHA-256 was
`e36b707b1bf7e914888d48d53869eca1a662580e32065e4828bc7c4096940240`.

### Clean rebuild after the Monkey Madness lighting update

A fresh GitHub checkout at `e397509` supplied the 1,426-file source archive.
The audit covered 1,268 commits and 5,907 distinct history entries against
the 154-file private retail manifest. The extracted source passed 242 core
tests and 12 script tests. The scratch build converted all 27 campaign layouts
and reproduced the independently assembled playable ROMs and Android ZIP
byte for byte.

| Private artifact | SHA-256 |
| --- | --- |
| Standalone Temple .n64 | `cf1e9389a92aabcf87b445700d0c8a190762875d51bb619f69095b759ef27279` |
| Full campaign .n64 | `f7787e7f5af806f4b3535ac2f20a968d6e629a030fb1af6118334b0394ec7a0f` |
| Android transfer ZIP | `59babd29fd43ebda4f68ff14aad933e4a44b6fa6913925fb5152f9acdb0403d2` |

Every layout kept its save identity from the 230a198 Android package. The
host simulator reopened nine regular-stage and twelve bonus saves. All
232,878 remaining states matched through the exits or bonus results and the
source save bytes were preserved. Android New Game and cold-load tests for
these exact ROMs are queued.

### Clean rebuild after the contact and force-zone update

A fresh checkout of GitHub revision `1a9335f` produced a 1,426-file source
archive. The audit checked 1,278 commits and 5,926 history entries against
the 154-file retail manifest. All 244 core tests and 12 script tests passed
in the extracted archive. Building both interactive ROMs and the Android
package from it reproduced an independent local build byte for byte.

| Private artifact | SHA-256 |
| --- | --- |
| Standalone Temple .n64 | `8fb5bbd67094e708cdb9e18fe80877e460d1f2f48cf7cf3925c5b492261f13d6` |
| Full campaign .n64 | `cd29690994e39555f08b76db730d353b430da645caadca395f5383e8782de7e1` |
| Android transfer ZIP | `204ce933ef9ecbcc41b346d1036b376a9fde2b30d718e7ce5106f4f333e930fc` |

All 213 standalone filesystem entries matched the e397509 rebuild. Among
2,736 campaign entries, the Cat Caves room mesh and room-lighting allocation
were the only changes. All 27 save IDs matched. Android startup and cold-load
evidence for the published playtest handoff applies to the earlier 230a198
package. [Android handoff](#android-playtest-package-from-230a198)

### Rebuilding the camera-facing sprite update

A fresh checkout from GitHub at `a25b472` produced a 1,426-file audited
source ZIP. The extracted source rebuilt both private cartridges and the
Android ZIP byte for byte against an independent local build. All 27
campaign save identifiers matched the `1a9335f` clean build.

| Private artifact | SHA-256 |
| --- | --- |
| Standalone Temple .n64 | `0732b8b535c1df62796033525a013b8c14dedcdcfe3ba466e47a9c002558332f` |
| Full campaign .n64 | `59207aaf0e0a4db9b4906f4b7fffd851eb21d54c78c712012c06e6e3f779da93` |
| Android transfer ZIP | `f6f075f942f5c5a81dc48ac9420ff09c1b55ed082e4c420a82277765c8d75cb6` |

The subsequent complete-Pak-note revision `a25d2a3` also rebuilt from
its freshly audited 1,427-file GitHub source archive. All 244 core and
12 script tests passed in the extracted tree. The clean Android ZIP matched
the independent two-ROM package byte for byte at SHA-256
`2d23ffb72158312d0fe16a85d07f6a2583f27b49bcaf0bde0ac60fb0ee0bfe87`.

### Clean rebuild and earlier Android saves after the pickup audio change

A fresh GitHub checkout of `0f329c7` produced a 1,428-file audited source
archive. The extracted source rebuilt the standalone Temple and campaign
ROMs using the local retail inputs and pinned SDK. The resulting 53,529,094-byte
Android ZIP matched the independent build byte for byte.

| Private artifact | SHA-256 |
| --- | --- |
| Standalone Temple .n64 | `52f723524e03e290aa41aee6502f302a81c2938f1c612d0eda9aa441485a773b` |
| Full campaign .n64 | `89d0fc2cf156d3a308bab7c67ab789cf8b589853455ae121a48f217730e8b2b5` |
| Android transfer ZIP | `755a9a965e19e5b54fe359b030252965035d0e4e3d528bf4c6743b9c801050c0` |

The host simulator built from the same archive reopened copies of two
Controller Pak notes from earlier RetroArch sessions. Temple resumed at
15.279860 seconds and the campaign at 15.295860 seconds. Position, yaw and
stage time matched the Android logs at both subsequent input changes in each
case. Both modified-checksum trial notes were rejected, and the saved originals
retained their bytes. The recommended Android playtest is still
[the frontend-tested 230a198 package](#android-playtest-package-from-230a198).

### Checking an Android ROM after transfer

The cartridge audit recognizes big-endian, little-endian and byte-swapped
headers directly. It reads the copy you intend to play and follows its
startup filesystem pointer. With the staging directory and DragonFS file
from that build, run:

```sh
python3 n64/tools/check_campaign_files.py "$TEMPLE_BUILD/fs/t1" \
    "$TEMPLE_BUILD/obj/t1.dfs" "$ANDROID_COPY/Temple-Demo-ParaLLEl.n64"
python3 n64/tools/check_campaign_files.py "$CAMPAIGN_BUILD/staged" \
    "$CAMPAIGN_BUILD/obj/campaign.dfs" "$ANDROID_COPY/Full-Campaign-ParaLLEl.n64"
```

The 230a198 copies in Downloads passed the clean build comparison for all
213 standalone and 2,736 campaign files. The newer full-Temple replay
contains those same 213 files plus its controller recording, `temple.bin`.
