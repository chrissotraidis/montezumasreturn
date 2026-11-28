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
