# Aztec Circus from normal entry

## Conversion and interactive cartridge, 28 November 2026

Default FLINGY now converts 35 rooms, 79 textures, 15 music tracks and 77 effect streams. THWACK's five nested transforms fit in the three path records by pairing compatible sinusoidal translations and rotations. The paired channels retain separate phases and clock rates. The MIPS path-direction test exercises the transform, reverse and reset. Four missing source textures use the converter's reported fallback, BUFTRICK has an empty unresolved neighbor slot and GONE2 still reports an unsupported radial force.

At FIVEJUMP the native opening heading is −0.11771 radians. Normalizing the authored heading modulo a turn reproduces that initial view and the original timed pad inputs now work. The canonical save asset ID remains 4158e75a.

The first production build aborted at effects initialization. Its authored stone cue requests 3× playback. The converter accepts pitches through 4× but the cartridge rejected pitches above 2×. The runtime now accepts the converter range and reserves sufficient sample-buffer bandwidth separately for the WAV and XMI channels. The four-pad prefix exercises effects playback and initialization. To exercise the exact cue separately, a private synthetic ROM redirects the jump binding to the authored 3× cue. Ares played it six times and submitted 371,200 stereo frames with no clipping, underruns or audited mismatches. The original production bindings remain at their three point sources.

Gopher64 v1.2.2 opened the standalone little-endian production image into FIVEJUMP, displayed the pause menu and resumed the room. All three captures belong to the process running that cartridge. The private image is `build/links/Aztec-Circus-Correct-Pitch/Aztec-Circus-Correct-Pitch.n64` in the campaign-links worktree, 5,652,480 bytes, SHA-256 adbfeb8e998c0074deb56984f4417a7c7bc8413446a74e250c6e5edc11796131.

## Ordinary cartridge routes

| Route | Ares v148 result | Runtime |
| --- | --- | --- |
| Four pads | All four pads active at 18.19 s. Max crossed the rotating can into CIRFLIN2 at 34.27 s. All 2,268 host and MIPS states matched at zero position error. | 1,140 completed frames, 31.244 fps, 5,429,248 bytes peak footprint and 1,174,528 stereo frames. |
| Five stones and flinger | A three-second wait on the entry bank clears the rotating arm. Max crosses five stones and takes the angled bumper to CFHOOK at 54.32 s with 5,000 points, three hats and full health. All 3,402 states matched at zero position error. | 1,707 completed frames, 31.246 fps, 5,568,512 bytes peak footprint and 1,755,136 stereo frames. |

Both runs passed residency and the four paired framebuffer and audio windows. The mixer reported zero clipping, underruns and audited mismatches. These prefixes fall short of the full profile's required frame and sampling counts.

Use `fixtures.aztec_n64_four_pads` or `fixtures.aztec_n64_flinger` with the normal first-room host simulator and the native normal Circus clock. Stage the resulting recording at `t1/temple.bin` for `n5_level_prefix_av.z64`. Private traces and receipts are in `build/links/Aztec-Circus-Retail-Start/pads-pitch` and `flinger-complete`.

## Basket and long ropes

The normal cartridge route reached DROPHALL with 7,500 points and 40% health. It times its departure from the BOINGRM rim using the westbound basket's measured position, crosses the HEADER sliding boards and diagonal lift, and rides two horizontal ropes. Max turns to face east after catching the long rope from its side. Ares matched all 10,560 host states at zero position error. The 5,290 completed frames averaged 31.253 fps, with 6,031,360 bytes peak RAM and 5,424,640 submitted stereo frames. Audio, four paired AV samples and all ten room residency masks passed. Only the full profile's length requirement remains unmet on this route. Use `fixtures.aztec_n64_long_rope`; local receipts are under `long-rope`.

## Butterfly bridge and launcher

On the normal cartridge route a short braking input allowed Max to board the third moving arm, cross the butterfly bridge and reach BASHOOT2 with 8,500 points at 222.43 s. All 13,899 MIPS states matched the host exactly. The 6,961 completed frames averaged 31.071 fps with 6,187,008 bytes peak RAM. Sixteen room residency masks, four paired AV windows and 7,177,728 stereo frames passed with zero clipping, underruns or audited mismatches. Only profile length fell short. Use `fixtures.aztec_n64_butterfly` and the private `butterfly` receipt. A further host experiment used the authored launcher to hit the west gong; the second shot and the campaign exit remain open.

The west shot starts from the same basket position as the native run. Its return diverges on the ramp. In the native trace the ball rolls back to (37.57, −5.68, 109.41). On the portable host it settles near (32.59, −3.15, 127.20) and the ordinary second reload fails. Collision triangle 91 in BASHOOT2 uses FLOOR691. The default record maps that texture to FULLICE in FLINGY.TSM and defines static and kinetic friction of zero in FLINGY.SAT. The movable integrator currently uses a fixed kinetic coefficient of 0.5. Private evidence is in the host flight and return traces under `build/links/Aztec-Circus-Retail-Start` and the native normal-finish entities/campaign traces. The first-gong host result does not verify the second reload or stage completion.

### Neutral entrance pearl visibility

At the first neutral FIVEJUMP input, the native Mac viewport shows four bright
pearls. The corresponding virtual Android ParaLLEl campaign picture shows no
bright pearl centers. On a 320 × 240 grid, the native centers are (45, 84),
(122, 90), (184, 92) and (251, 88). Run
`python n64/tools/check_circus_pearls.py NATIVE.ppm CARTRIDGE.png` with the
matched private captures. A native viewport compared with itself passes.
The Android frame fails the count before the three-pixel position check.

The room declares sixteen rotating pearl pickups. Their flat, two-triangle
model has camera-facing sprite mode enabled in the original object script.
The cartridge converter exports the model geometry and texture. The ordinary
object draw path currently omits that sprite mode. A replay can collect items
while their appearance is wrong. A corrected cartridge frame is still needed.

All sixteen FIVEJUMP pearl instances are present and enabled in the cartridge's
converted object table and host simulation. After one neutral 16 ms step, four
body origins project inside the screen. Using the gameplay camera, their
rounded centers from left to right are (51, 82), (127, 89), (188, 90) and
(256, 87). This establishes that the pickups occupy the missing part of the
image. It does not establish the sprite orientation, material brightness or
exact phase of the native ring. An unmodified direct-entry cartridge and a
camera-facing pearl experiment were built against the same Circus assets for
a paired framebuffer test.

A read-only native census then tracked all sixteen active FIVEJUMP treasures
for the first ten neutral updates. The first native step lasts 33.333 ms.
Feeding the native step durations to the host and comparing each pickup after
each update gives a maximum center-to-center error below 0.000009 world units
over 160 comparisons. The moving ring's phase matters when assessing the image:
running its first step at 16 ms puts the bright centers several pixels farther
right. The host path observer now resolves the eight-byte FIVEJUMP room name
once, so it can trace this room without reading into the adjacent packed field.

The cartridge pearl also retains the cutout and bright center. Decoding the
packaged 64 × 64 CI4 sprite and comparing it with the reduced retail texture
gave the same opacity at every texel (1,786 opaque). The retail texture has
873 opaque texels with every RGB channel at least 150, and the cartridge has
881. The mean absolute opaque-channel errors on an 8-bit scale were 7.33 red,
6.47 green and 8.04 blue. This comparison checks the texture supplied to the
renderer. The framebuffer check remains necessary for orientation and shading.

Using the first ten native step durations for both Android test cartridges
isolated the sprite orientation. The ordinary renderer displayed zero of the
four pearls. Orienting the pearl geometry toward the camera placed the four
centers at (45, 83), (122, 90), (183, 91) and (251, 88), all within one pixel
per axis of Mac presentation 55. This was a private model-specific diagnostic.
The production renderer still needs the placed object's authored sprite mode.

### Authored sprite mode in the standalone and campaign builds

The production converter now stores the authored camera-facing setting for
each visible placed body object. Instances that share a mesh can use different
settings. The renderer uses the simulated body center and the current view
direction to pose these sprites on each draw, including stationary pickups.
The bit table follows the existing active-room masks in objects.bin, and older
object files continue to use the existing draw path.

Across 27 campaign, bonus and alternate stage conversions, the new objects.bin
files retain the complete previous file as a byte-identical prefix. A total of
1,011 instances have the new bit, including 78 in the normal Circus stage.
All flagged instances and their ancestors have positive uniform scale in these
assets. All 27 saveid.bin files matched the previous production build exactly.
The standalone Temple cartridge passed its 213-file audit and the assembled
campaign passed its 2,736-file audit. The host suite passed 241 tests, including
a shared-mesh test with one sprite and two ordinary instances. Android image
and cold-upgrade checks on the production implementation are pending.

The shared portable core replayed the production sprite-build data from a fresh
start in every regular and bonus stage. The standalone Temple trace matched all
75,740 previous states from the spawn to SEEYA, ending with 84/84 treasures and
61,450 stage points. The assembled assets matched the previous state at every
input across the nine regular routes (435,510 inputs). This was a per-stage host
test. The earlier uninterrupted map and ending run used an emulator.

All nine bonus routes finished with the expected score and every treasure in
24,686 inputs. In stage order their counts were 20, 82, 58, 107, 29, 58, 32,
48 and 30. The host also loaded twelve private notes from the earlier builds,
including four GEMBOX positions. Every state from each load to the bonus finish
matched the corresponding fresh-start route.

### Reopening regular-stage saves after the sprite update

Each regular route exported a fresh midpoint note with the previous campaign assets. A new host process loaded that note with the rebuilt assets and replayed the remaining ordinary inputs through the stage exit. Every recorded gameplay field matched the uninterrupted reference at all 217,771 states, including the nine load frames. These checks exercise the portable save payload. Android Controller Pak upgrades are a separate cartridge check.

| Stage asset | Saved room | Save tick | Payload bytes | Matching states through exit |
| --- | --- | ---: | ---: | ---: |
| t1 | TOJAMES | 37,870 | 12,828 | 37,871 |
| rec | WTPNHALZ | 22,389 | 13,010 | 22,390 |
| un | BASKTETT | 24,621 | 14,307 | 24,623 |
| water | STREAMER | 30,119 | 13,692 | 30,121 |
| platter | TOOTHBAR | 22,559 | 12,181 | 22,560 |
| flingy | SQUIRTUP | 21,284 | 13,314 | 21,286 |
| t2 | BOPPER | 23,785 | 14,103 | 23,787 |
| christ | KEY1 | 17,709 | 13,228 | 17,710 |
| wood | ROUND | 17,421 | 13,882 | 17,423 |

### Area and color of the four bright pearl centers

At Mac presentation 55 and the phase-matched camera-facing Android test
frame, 542 of the 665 pixels bright in either picture were bright in both
(81.5%). From left to right the intersections/unions were 183/215,
118/143, 100/137 and 141/170. In those overlapping pixels the mean absolute
red, green and blue errors were 11.46, 11.64 and 12.29 on an 8-bit scale.
This measures the bright cores only. The four centers still passed the
three-pixel position check. The Android frame came from the model-specific
diagnostic; the production renderer's new capture remains pending.

Run the existing `check_circus_pearls.py` command on the pair to obtain both
sets of measurements. The scaled native image compared against itself gave
four exact area matches and zero color error. Changing each channel of
one pearl by one level preserved all four positions and registered a
one-level error only on that pearl. The earlier Android frame without
camera-facing pearls still failed the position check.

The current production object renderer subsequently passed the same
phase-matched virtual Android picture check. All four centers matched the
camera-facing diagnostic, with the same 542/665 bright-core overlap and
channel errors. The older assembled replay on ares and virtual Android
showed none of the four bright cores at the normal Circus entrance.
