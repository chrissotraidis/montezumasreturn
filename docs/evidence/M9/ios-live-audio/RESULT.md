# Live Temple audio on iPhone and iPad Simulator

The installed normal app played the original Temple movie soundtrack, then
mixed the original Temple MIDI sequence and digital effects during gameplay.
The capture came from the live stereo mixer whose output feeds SDL's Core
Audio stream. It did not use the offline campaign verifier or record the Mac's
speaker output.

Both runs used the same ARM64 Simulator app from `4abb7d4`, build UUID
`b703287f-7464-3966-a051-9f061b2241eb`, on Apple M2 with Xcode 26.6 and
iOS 26.5 Simulator. The imported U.S. V1.29W ISO SHA-256 was
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The apps ran sequentially, with the existing disc and profile intact.

| Simulated device | Stereo capture | Live SDL audio pulls | Late or starved pulls | Temple MIDI notes started |
| --- | ---: | ---: | ---: | ---: |
| iPhone 17 Pro | 58.795 s | 2,755 | 0 | 720 |
| iPad Air 11-inch (M4) | 58.752 s | 2,754 | 0 | 719 |

An independent FFmpeg decode of the disc's `maxint2.smk` served as the
reference. Six one-second stereo windows from 2 through 21 seconds of the
movie matched the live captures with normalized correlations of 0.987–0.999
on each device, with at most one sample of lag. Two silence spans at about
22.234 and 23.27 seconds are also present near the end of the decoded source.
The live and reference mixes use different resampling, so this was a waveform
comparison rather than a test for identical PCM bytes.

After the movie, the original Miles calls started both the Temple XMIDI
sequence and PCM effects; the retail trace advanced in `NGCAVE` to tick 1,957
on iPhone and 1,965 on iPad. Both captures have nonzero stereo samples during
those gameplay windows. Each run closed through the original `ExitProcess`
after the test's wall-clock cap and finalized its WAV. The iPhone `MAX` save
hash was unchanged before and after the run.

Repeat on a booted test simulator with the ISO already imported and the game
closed. The capture path must be writable from the installed app:

```sh
BUNDLE=local.montezumas-return.native
DATA=$(xcrun simctl get_app_container "$SIM_UDID" "$BUNDLE" data)
CAPTURE=$(mktemp -d "$DATA/tmp/monte-audio.XXXXXX")
SIMCTL_CHILD_RECOMP_HOST_AUDIO_CAPTURE="$CAPTURE/audio.wav" \
SIMCTL_CHILD_MONTE_CAMPAIGN_TRACE="$CAPTURE/campaign.csv" \
SIMCTL_CHILD_RECOMP_TRACE_IMPORTS=AIL \
SIMCTL_CHILD_RECOMP_GUEST_ARGS='-wt1.wpr t1' \
SIMCTL_CHILD_RECOMP_MAX_SECONDS=59 \
  xcrun simctl launch --stdout="$CAPTURE/stdout.log" --stderr="$CAPTURE/stderr.log" \
    "$SIM_UDID" "$BUNDLE"
# After the process exits:
ffmpeg -nostdin -v error -i local/retail-us/VIDEO/maxint2.smk \
  -map 0:a:0 -ar 48000 "$CAPTURE/intro-reference.wav"
```

The raw captures, logs, gameplay CSV, and waveform comparisons are in
`build/mobile/iphone-live-audio-01/` and `build/mobile/ipad-live-audio-01/`.
This check does not measure physical speaker output, Bluetooth routing,
interruptions by phone calls, or match the timbre of a period sound card.
