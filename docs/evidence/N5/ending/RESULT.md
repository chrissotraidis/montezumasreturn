# Campaign finale playback

The native reference plays the original FINAL.SMK through all 1,530 frames before advancing to results. The disc file contains 320×200 Smacker video and 22,050 Hz stereo sound over 101.99 seconds. [Native finale and campaign return](../../M7/native-progression/RESULT.md)

Two fresh encodes and cartridge builds included the complete movie beside the eight default and nine bonus stage records. The H.264 stream has 1,530 frames at 320×192 with pixel aspect 24:25, retaining the original 8:5 display ratio. The separate VADPCM track retains stereo at 22,050 Hz. A fixed single encoding thread made both streams and the complete cartridge byte-identical across builds. Comparing every decoded video frame with the resized Smacker reference at the same frame index gave mean SSIM 0.950683.

| Component | Bytes | SHA-256 |
| --- | ---: | --- |
| Video | 4,684,724 | 058ad0ced040668abb1b789175408df4fdb5da7ff8fa9372a81db29f3ef42b64 |
| Audio | 2,307,429 | 777427f02dc4a8f9664a9a60c5190d9a7838b62f9ea872c12ef28b28945d1adb |
| Playback diagnostic with stage filesystem | 48,283,648 | 85bb546010d5ed68dea286d9b348befa134ea95ef0468d01704dfc8258995863 |

Build with the pinned SDK and a previously assembled stage filesystem.

```sh
bash scripts/n64/campaign_ending.sh build/n64/campaign-assets/map-label-a finale
python3 scripts/n64/run_ares.py build/n64/campaign/finale/n5_campaign_ending.z64 \
    build/n64/campaign/finale/ares --audio SDL --timeout 360
python3 n64/tools/check_ending_frames.py build/n64/campaign/finale/fs/ending/FINAL.h264 \
    build/n64/campaign/finale/ares
```

The diagnostic enters the movie directly, measures presented frame order and the audio mixer position, and checks return after the last frame. The production campaign still needs an earned Halls exit to invoke the movie and return to results.

In ares v148 with 8 MiB and SDL audio the diagnostic presented all 1,530 frames in order, with zero skipped indices. Frame 1,529 was presented at 101.933 movie seconds, 101.936 seconds after the first frame on the guest clock. The stereo channel reached 102.002 seconds and stopped naturally. The original unpaced test presented the same pictures but only mixed 52.313 seconds of sound. The revised playback fills free AI buffers while waiting for each picture's sound time. Two captured N64 framebuffers were compared with independent decoding at frames 300 and 1,450. Their rendered RGB channel values differed from the desktop decoder by 0.83 and 0.72 levels on average out of 255. The private capture sheet is in the campaign-hud-integration worktree at `build/ending/n64-finale.png`.

## Finale in the normal playable cartridge

The campaign assembler now encodes the full movie into the playable filesystem. The build extracts both linked streams from the big-endian production cartridge and compares every byte against staging. The playback diagnostic reuses those staged streams. Compatibility with older private campaigns is retained by encoding the movie when their staged ending is absent.

In the build based on 2bd80ec, both byte orders were 48,627,712 bytes. The production .z64 SHA-256 was `136bba35547faf5c0cf404ffaa07bbf98801aa45b8c8f376978a4d7f646ab2c3` and the .n64 was `23b6ef3f96c9d749c39ca52574ea6807b5c105cae89d1f05f21114989aeca513`. The production and playback builds used identical 48,068,832-byte DragonFS images with SHA-256 `ab5be8d79dd88a927a407d8352eb827867c687c78e9c096ed6c888a945bc9b91`. The asset-check cartridge opened all eight included default stages and nine bonuses in ares.

Playback from that filesystem presented frames 0 through 1,529 without a skipped index. Elapsed guest time was 101.936 seconds, with stereo audio ending at 102.002 seconds. Mean absolute RGB error at frames 300 and 1,450 was 0.8334 and 0.7229 levels out of 255. The log also reports three RSP cache-coherence warnings. Both reported CPU instruction addresses resolve to the SDK decoder function `h264bsdMarkDecRefPic`. The physical-console effect remains unknown. The normal campaign still needs Halls assets, the earned exit and the return to results. Private receipts are in the assembled-finale-assets worktree under `build/n64/campaign-assets/with-finale` and `build/n64/campaign/shipping-final`.

## Earned WSTART exit, movie and return to the campaign map

The normal-entry host route defeated the Halls boss and carried his key to the west exit. The 8 MiB assembled diagnostic cold-loaded its private 14,046-byte Halls note through the ordinary title selector and consumed the last 50 controller samples at 16 ms each. The authentic WSTART completion event opened the finale. At release, the cartridge had 31,500 points, 17 treasures and one hat.

All 1,530 pictures arrived in order. The last presentation was at 101.933 seconds. The stereo cursor reached 102.002 seconds and the mixer reported the channel had stopped. After the movie, the cartridge reconstructed Halls, restored its earned state and displayed the real results panel. It showed 17/69 treasures, 31,500 stage points, a 5,000-point health bonus, zero spare-hat points and a final score of 36,500. The ordinary Stage Map choice selected Halls in the ninth position with that same score.

Four RSP cache-coherence warnings occurred during movie playback. Three point to the SDK's h264bsdMarkDecRefPic and one to allocator bookkeeping at startup. Physical decoder behavior remains unverified. The native boss's autonomous attacks and damage windows remain separate from this earned-exit integration check. The two reviewed cartridge framebuffers are next to the private nine-stage preview, and the full log is under `build/earned-finale/ares` in the nine-stage-integration worktree.
