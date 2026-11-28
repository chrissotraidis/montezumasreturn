# Dragonfly Dungeon factory admission and normal play

The complete 36-room WATER cartridge starts at the authored WENTER spawn. Its ordinary-input route passed HICHAIR, DRAIN, ARCH, BREATH and DOME, climbed the ZING rebound shaft to the first disc platter, returned to DOME and crossed TOWRITE to the WRITE bridge. It retained three lives and 1,000 points. The full-stage port collected the same two opening pearls as the [six-room diagnostic](../dragonfly-drain/RESULT.md). The native original collected five.

Host and ares MIPS matched every compared campaign field on all 4,068 rows with zero position error. All 1,484 sampled emitter and particle rows matched exactly, including 809 live-product records spanning all five emitters. The route presented 2,717 frames at 31.00 FPS with a 6,174,720-byte peak footprint in the 8 MiB configuration. Four completed framebuffer and AI audio captures, residency checks and audio counters passed. The normal little-endian cartridge also booted directly in ares, slid into HICHAIR and continued reporting live frames while idle in its pool. All binary tables in a separately rebuilt Temple control matched the previously verified canonical Temple assets.

## WRITE bubbles

A fresh native route reached the lower disc, disabled the current and returned to TOWRITE at tick 4,898. Five periodic factories gave 26 observed births and up to 16 simultaneous products. They started at velocity (0, 2, 0). Twenty-four products received 14.9–15.1 seconds of active updates. The shared pool uses the established 1,024-slot storage budget and reports exhaustion explicitly. Sixteen is an observed population. See the [native measurements](../dragonfly-bubbles/RESULT.md).

Read-only telemetry identified the bubble callback at guest address 0x465694. Running that original callback against controlled inputs verified two outputs. Below the authored upward speed it adds upward force equal to five times the body mass. A draw below 0.1 adds an independent signed impulse per authored warble axis, also scaled by mass. The WRITE actors have upward speed 1 and lateral warble (1, 0, 1). At mass 2, an isolated callback case produced upward force 10 and lateral impulse (−2, 0, 2). With upward speed 2, the same callback produced zero lift. The first neutral native product slowed from 2 to 1.70698249 on its first 24 ms update. Ten ordinary drag substeps predict 1.70698272.

The port uses the original 15-bit generator for the warble decision, draws all three axis values and retains each emitter's random state with its clock. Native gameplay also consumes randomness elsewhere, so individual native bubble paths can differ. Host/MIPS trajectory parity compares the cartridge's own stream.

## WATERX death light

The alternate three-room boss-entry cartridge uses the original DROPITX spawn and ordinary attacks against BIGMIKE. Two medium offspring and the generated light have separate event lineages. Their child factory definitions supply the six small swarm members and two additional medium-boss light lineages. Each boss variant compiles 11 production records; the three stationary dummy carriers own point-light children. An explicit model-part attachment is required before the converter accepts a generated enemy's animated bumper.

BIGMIKE died after combat. The diagnostic sampled BMLIGHT active at a fixed position throughout its observed fade, with interior fractions 0.736 and 0.016 before it reached zero. Host and MIPS matched all 2,340 campaign rows. The boss route presented 1,388 frames at 31.23 FPS with a 3,737,600-byte peak footprint. The observation period included one player death, and ended in BMIKESX at 2,500 points and two lives. This alternate route exercises the first boss split. It does not finish the swarm. The native original’s [boss-exit evidence](../dragonfly-bubbles/RESULT.md) includes the long-lived light and full fight.

## Reproduction and remaining work

Using an ignored output directory, the configured N64 SDK and the matching private native trace, run

```sh
bash scripts/n64/dragonfly_water.sh normal build/n64/dragonfly-water-test \
  build/native/dragonfly-write-reference/campaign.csv
bash scripts/n64/dragonfly_water.sh boss build/n64/dragonfly-waterx-test \
  build/native/dragonfly-bmlighter/campaign.csv
```

Generate the normal reference with the documented WRITE fixture and the alternate reference with the WATERX boss fixture on the [native evidence page](../dragonfly-bubbles/RESULT.md). Each command builds a live .n64 and an ordinary-input MIPS diagnostic, then checks its ending state, sampled data, framebuffers, audio and memory. WATERB also converts with its 36 authored rooms. Its alternate start has no playthrough result here.

The current normal route ends on the WRITE bridge. A further host attempt entered the water and stalled near y=3.58 at the top of the upward acceleration zone. The original passed the switch near y=0, then descended to the disc. The placement has a spherical falloff center and radius 21; the current directional-field export only stores the box, direction and magnitude. Verify the native force evaluation near that upper boundary before changing it. Full-stage exit, opening pearl fidelity, the boss swarm exit on MIPS and physical-console play remain open.
