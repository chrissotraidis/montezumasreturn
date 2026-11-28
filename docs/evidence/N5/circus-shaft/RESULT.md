# Aztec Circus through the elevator and Thwack shaft

The normal FLINGY route starts in FIVEJUMP with three hats. Max opens the four pads, crosses the flinger and ropes, reaches the launcher, loads the same ball three times and opens the west, south and east gates in that order. He loses one hat fighting the SQUIRTUP guard, returns from the earned launcher flag with the gate state intact, defeats the guard, rides the elevator and roller, crosses the upper Thwack stones and descends to FANBOUNC. The controls use the native normal-finish clock and the ordinary shared simulation.

## Cartridge measurements

Ares v148 matched all 24,306 host states across 24,305 controller updates, with zero position error. WLINK, SLINK and ELINK opened at ticks 14,740, 16,417 and 17,426. All four paired framebuffer and PCM windows passed. The replay presented 12,498 completed frames over 401.423337 emulated seconds (31.134 fps) and peaked at 6,666,240 bytes of 8 MiB. All 23 visited-room residency checks passed. The audio counters reported 12,855,296 stereo frames, zero underruns, zero clipped samples and zero mismatches across 30,720 audited samples.

The average conceals slowdown in the launcher room. Between progress samples 15,000 and 18,000, 1,500 presented frames took 62.101726 emulated seconds, approximately 24.15 fps. This measurement uses the instrumented ROM in ares. Physical hardware pacing remains unmeasured.

## Native comparison

| First entry | Native stage seconds | Portable stage seconds |
| --- | ---: | ---: |
| BASHOOT2 | 217.950 | 221.777 |
| SQUIRTUP | 300.261 | 299.831 |
| ROLLERM | 379.328 | 353.801 |
| THWACK | 410.047 | 384.096 |
| FANBOUNC | 421.769 | 396.026 |

Both runs reached those rooms in the same order and used one launcher checkpoint respawn. Before that respawn the native run crossed back from SQUIRTUP into BSHALL and reentered the guard room once. The portable run landed in FANBOUNC with 30% health and 11,000 points. The native run had 40% health and 11,500 points.

## Reproduction

Use the private normal FLINGY conversion, native Circus normal-finish clock and first-room host invocation described in the [launcher evidence](../frictionless-surfaces/RESULT.md). Substitute `fixtures.aztec_n64_shaft` for the feedback module. Stage the recording at `t1/temple.bin` and build `n5_circus_shaft.z64`. The test asserts the three gate transitions, the guard's defeat, the elevator ride and the live arrival in FANBOUNC. Use `av_log.py --circus-shaft` and the profile completion string `ok normal Circus launcher and shaft`. Private host and cartridge receipts are in the circus-friction worktree under `build/ice/shaft.*` and `build/ice/shaft-cart`.
