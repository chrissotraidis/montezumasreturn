# Dragonfly Dungeon opening and drain

The private six-room cartridge starts at the original WATER spawn. Max slides from WENTER into the HICHAIR pool, swims through DRAIN and ARCH, turns upward below BREATH, and reaches the first breathable surface in DOME. The live little-endian cartridge booted directly in ares with 8 MiB. With the controller idle its residency log advanced from WENTER to HICHAIR.

| At first full breath in DOME | Native retail | N64 host | ares MIPS |
| --- | ---: | ---: | ---: |
| Tick | 1,825 | 1,836 | 1,836 |
| Pearls / score | 5 / 2,500 | 2 / 1,000 | 2 / 1,000 |
| Health | 0.6091 | 0.5019 | 0.5019 |
| Lives | 3 | 3 | 3 |

The original native feedback fixture and its fresh rerun reached the same five-pearl result. Host and MIPS matched every compared field on all 1,836 rows with zero position error. The recording contains ordinary controller inputs and time steps. The shared swim fixture checks the underwater mode and restored air on the host. The MIPS trace independently verifies its six-room sequence, position, pickups, health and lives.

All 42 collidable WENTER faces use the authored slide texture. Its static and kinetic coefficients are 0.45 and 0.25. With the previous player defaults of 0.7 and 0.5, the neutral slide collected zero pearls. The probe reads the authored texture mapping and applies its coefficients to the strongest supporting contact. It collects the first two pearls. At the third pearl, the closest sampled player-to-pearl center distance is 1.142 units on the host and 0.618 on the original. The combined player and pearl radii are 1.10 units. The divergence precedes the pickup decision. Compare the last slide contact and launch velocity before changing pickup reach. The extra health loss also remains open.

The measured MIPS prefix presented 1,292 frames in 41.35 simulated seconds, 31.24 FPS, with a 3,893,248-byte peak footprint in the 8 MiB configuration. Four completed video and AI audio windows, room residency audits and audio counters passed. The mixer reported zero underruns and clipped samples.

## Reproduce

Generate the original reference using the [native dive fixture](../../M7/live-dragonfly-route/RESULT.md). With the local N64 SDK environment configured, run

```sh
bash scripts/n64/dragonfly_drain.sh build/n64/dragonfly-drain-private \
  build/native/dragonfly-drain-check/campaign.csv
```

The input archive stays read-only. The explicitly selected probe retains its six rooms in authored order, with their placements, geometry, RAT objects and internal links. It removes links to omitted rooms. The manifest marks the output as a diagnostic and reports nine light references to omitted rooms. At this checkpoint, ordinary full WATER conversion rejected the BMIKES light carrier and all five WRITE bubble factories. The [subsequent full-stage run](../dragonfly-water/RESULT.md) reached the WRITE bridge. The [factory evidence](../dragonfly-bubbles/RESULT.md) tracks those gates. The probe has no campaign exit or physical-console result.
