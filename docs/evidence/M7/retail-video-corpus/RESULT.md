# Retail Smacker corpus

All 39 original disc Smacker clips decoded through the native Win32
file-handle and Smacker adapter on Apple Silicon. The checks validate
the reported frame count against decoded indexed pixels, retain
palette/pixel digests, check the destination pitch padding, and verify
that native PCM was queued. `FINAL.SMK` decoded all 1,530 frames;
`maxint2.smk` decoded all 355 frames; `utopia1.smk` decoded all 159.

The opening two clips also ran in the native game. This adapter test
does not claim the final movie has been triggered by a completed campaign.

```sh
cmake --build build/native/host --target dx_tests
scripts/verify_native_video.py build/native/video-regression
```

Input identity: [U.S. V1.29W disc](../../../INPUTS.md).
Private report: `build/native/video-regression/report.json`.
