# U.S. retail level entry smoke test

**PARTIAL for M7.** Native ARM64 renders and advances the opening gameplay
of all nine main and all nine bonus levels listed in the original campaign.
The test also opens nine additional level variants. It does not finish
any level or test normal unlock order, campaign persistence, boss completion,
all FMV, or end credits.

- Machine: Apple M2, ARM64; macOS 27.2 (26B123).
- Original U.S. V1.29W `wmonte.exe` SHA-256:
  `14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b`.
- ISO SHA-256:
  `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- Retail archives and executable were unchanged. The probe disables FMV in
  a copy of the game configuration and runs one isolated profile per case.
- Every successful case opened its requested WPR and displayed original
  gameplay at 320×200. For each main and bonus case, two or three recorded
  gameplay frames had different hashes. The combined screenshot
  `build/native/smoke-retail/contact.png` was visually checked; every
  thumbnail has distinct authentic level content and HUD.
- The first campaign run hit a Watcom shutdown unwind fault after each
  intentional cap. The unified map-v2 retest completed rendering for 27 of
  28 definitions and had no such unwind fault. The runtime can still
  return nonzero when it closes at an imposed capture limit; the
  individual native exit codes and first diagnostics are retained.
- Final-run headless executable SHA-256:
  `90a7072dc97d1da8e178293f8eedeb19694ce8cb7ca38c2a6989e8fc42a40d1a`.
- Complete logs, verified guest arguments, PPM captures and per-file
  hashes are local at `build/native/smoke-retail-v2`.

```sh
scripts/smoke_native_levels.py build/native/smoke-retail-v2 --include-alternates
```

| Campaign main | Bonus | Opening gameplay |
|---|---|---|
| Temple | Bonus 1 | Both rendered |
| Cat Caves | Bonus 2 | Both rendered |
| Lair of the Lavalord | Bonus 3 | Both rendered |
| Dragonfly Dungeon | Bonus 4 | Both rendered |
| Monkey Madness | Bonus 5 | Both rendered |
| Aztec Circus | Bonus 6 | Both rendered |
| Spikes N Skulls | Bonus 7 | Both rendered |
| Rat Race | Bonus 9 | Both rendered |
| Halls of Montezuma | Bonus 8 | Both rendered |

The archive also includes additional LEV definitions. T1X, RECX, WATERX,
PLATTERX, FLINGYX, T2X, CHRISTX and WOODX rendered on first probe. UNX
initially stopped on the indirect callback at 0x0046bcf0. The old map
incorrectly included its prologue in a region decoded from preceding
alignment bytes. With that callback lifted from its actual entry, the
retest rendered three distinct UNX gameplay frames and reached the cap
without an unsupported call.

WATERB is not named by the campaign. Its WATERB.IDX activates a navigation
entry named ENDSL; the ordinary WATER.IDX comments out the same row.
No retail WPR contains ENDSL.HDR or ENDSL.MAP. The original translated
game reports the missing map and rejects the empty generated area. The
stock WATER and WATERX content both render. This variant is the one
non-rendering case returned by `--include-alternates`; the default probe
only checks the 18 ordinary campaign entries.
