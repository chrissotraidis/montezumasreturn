# Campaign room pacing in ares

These measurements use the Android player renderer with flat room lighting on macOS. Each room used a Controller Pak note taken during an ordinary host replay. The cold fixed-tick cartridge matched the host endpoints and drawn-player poses. The catch-up cartridge used a copy of the same note and controller inputs. Both provided every expected room draw and a visible final frame.

Of the 329 catch-up samples, 320 reached 30 fps and nine fell below it. The shortest interval had nine measured frames and the longest had 512. Rates describe these specific visits. The fixed-tick and catch-up cartridges mounted identical filesystems in all 329 pairs. The [three menu-release spot checks](../../../N64_PROFILING.md#main-menu-release-gameplay-checks) have their own sample rates.

The input tick is the host state at the save. The frame count excludes warm-up. “Perfect” is the stage’s perfect host route. “Campaign” is its original full-campaign route. Named detours are listed in the [profiling guide](../../../N64_PROFILING.md#campaign-room-coverage). Each RGB hash prefix is from the fixed-tick cartridge.

## Temple

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| CANNY | Campaign | 9 | 186 | 31.26 | 31.26 | `ec838b59f48a` |
| ENTER | Perfect | 2201 | 512 | 31.25 | 31.25 | `9f5b0df21a56` |
| NGCAVE | Perfect | 779 | 512 | 29.98 | 31.27 | `49aeb07c932b` |
| FUNNEL | Campaign | 517 | 95 | 31.25 | 31.24 | `abc8cce1e0d1` |
| DROP | Perfect | 6111 | 75 | 31.07 | 31.15 | `46c3492d57b1` |
| NSHOOT | Perfect | 1988 | 75 | 31.07 | 31.24 | `bde42a2f8f9c` |
| JEFFER | Perfect | 64043 | 512 | 31.25 | 31.25 | `dbac91d3279c` |
| PLACE | Perfect | 72481 | 512 | 27.80 | 31.25 | `e2364c80b057` |
| TOJAMES | Perfect | 31813 | 198 | 31.24 | 31.25 | `340952b10432` |
| UPWEGO | Perfect | 23312 | 512 | 31.17 | 31.38 | `fafb7bece9e2` |
| AC | Perfect | 24856 | 512 | 27.68 | 31.39 | `690d29858ecd` |
| TREASURE | Perfect | 74835 | 288 | 31.23 | 31.23 | `4541f41cb4eb` |
| SEEYA | Perfect | 75551 | 70 | 31.28 | 31.28 | `2074e4930ae3` |
| SECROT | Perfect | 21498 | 512 | 29.13 | 31.24 | `4080ffafd00c` |
| EXIT | Perfect | 65876 | 512 | 31.25 | 31.25 | `99616469eb92` |
| FALL | Perfect | 12685 | 512 | 31.25 | 31.25 | `7a0bdafb7402` |
| BRIDGE | Perfect | 18885 | 512 | 31.24 | 31.25 | `cbe858b111ff` |
| HOLLY | Perfect | 12333 | 128 | 31.25 | 31.25 | `702e2bcc6558` |
| WATERWAY | Perfect | 14766 | 512 | 31.24 | 31.25 | `5a2d9351d216` |
| TOJAG | Perfect | 72102 | 138 | 31.22 | 31.23 | `41d10711ed47` |
| ENTERT | Perfect | 9011 | 512 | 31.03 | 31.25 | `3f2c098af860` |
| DRUM | Perfect | 67331 | 512 | 31.26 | 31.26 | `7ad6eac1b228` |
| FLEX | Perfect | 6323 | 512 | 25.15 | 29.94 | `dfaf1fbdf4ef` |
| CURVE | Perfect | 8675 | 122 | 31.27 | 31.26 | `fe534b180634` |
| SECTOUP | Perfect | 22848 | 170 | 31.17 | 31.17 | `057f328c1351` |
| JAMES | Perfect | 32350 | 512 | 31.25 | 31.25 | `0c8a40c08a45` |
| UPLEFT | Perfect | 17465 | 192 | 31.25 | 31.25 | `a9e3885d86f4` |
| UPRIGHT | Perfect | 18592 | 105 | 31.19 | 31.22 | `b0a9e542c396` |
| DLEFT | Perfect | 16981 | 177 | 31.26 | 31.26 | `edbb096cdcb8` |
| DRIGHT | Perfect | 18361 | 82 | 31.25 | 31.26 | `d9ab6c026022` |

## Cat Caves

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| SEEYA | Perfect | 9 | 70 | 31.25 | 31.25 | `151d0bacbbfa` |
| RPPUSHZ | Perfect | 9035 | 512 | 28.97 | 31.20 | `e732bda20efc` |
| PUSHZ | Perfect | 38841 | 512 | 30.78 | 31.24 | `779b9ea45d57` |
| BALLYUP | Campaign | 48015 | 275 | 30.99 | 31.21 | `27d8ef848df0` |
| BUNCHALZ | Perfect | 20539 | 512 | 31.24 | 31.24 | `408589bc769a` |
| CPPUSHZ | Perfect | 18151 | 497 | 30.58 | 31.25 | `12a2ad8f1781` |
| FTHALLZ | Perfect | 31143 | 137 | 31.26 | 31.26 | `487470e3c6de` |
| STALFALZ | Perfect | 2762 | 512 | 29.09 | 31.25 | `843bb4eefe00` |
| CCBHALLZ | Perfect | 5368 | 166 | 18.23 | 27.40 | `7522fd6aa004` |
| LTHALLZ | Perfect | 875 | 119 | 29.80 | 31.18 | `11e28e694dc0` |
| NEWJAG | Perfect | 63626 | 512 | 31.25 | 31.25 | `175cb9106953` |
| Z | Perfect | 63412 | 76 | 31.12 | 31.17 | `64b37d9fa8b5` |
| ENDIT | Perfect | 69237 | 74 | 31.28 | 31.28 | `57a55846332b` |
| BLOWHALZ | Perfect | 31520 | 512 | 31.26 | 31.26 | `dd22fd3e936d` |
| CFHALLZ | Perfect | 17951 | 71 | 31.25 | 31.24 | `99311f58d17a` |
| CKWHALLZ | Perfect | 8746 | 104 | 28.96 | 31.40 | `239dab1f45e2` |
| TURTLE | Perfect | 11033 | 512 | 31.30 | 31.42 | `7445d62e2912` |
| BLOW2Z | Campaign | 39144 | 496 | 24.32 | 31.26 | `75c5f2dc4dbc` |
| WTPNHALZ | Perfect | 48114 | 512 | 31.25 | 31.25 | `44fd525f2780` |
| CPPIPEZ | Perfect | 19286 | 512 | 31.23 | 31.24 | `8232e3dbf0fa` |
| CHURLZ | Perfect | 23449 | 512 | 31.24 | 31.24 | `410d6365e9ab` |
| CURVCAVZ | Perfect | 8389 | 129 | 31.19 | 31.20 | `635fc36f86a1` |
| DWAYZ | Perfect | 57070 | 512 | 31.25 | 31.25 | `312cc42238dc` |
| BALLY | Perfect | 59642 | 512 | 31.25 | 31.25 | `015e333c624a` |
| SNAKE | Perfect | 58846 | 36 | 31.27 | 31.27 | `812de018b399` |
| SCHNOZRZ | Perfect | 45491 | 512 | 31.25 | 31.25 | `44e39ff31968` |
| LEDHALLZ | Perfect | 354 | 191 | 31.15 | 31.20 | `5446a69b0a3f` |
| LOWCAVEZ | Perfect | 6143 | 512 | 31.26 | 31.26 | `34cfde4e0a16` |

## Lair

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| ASTARTT | Perfect | 1834 | 370 | 30.07 | 31.23 | `086d0d804066` |
| WAVE | Perfect | 55123 | 213 | 31.06 | 31.17 | `dc948e8240bb` |
| SURFACET | Campaign | 38268 | 56 | 27.46 | 30.74 | `918657725ad8` |
| HBOSS | Perfect | 62655 | 512 | 25.58 | 31.23 | `d213849e2445` |
| UNDONE | Perfect | 73167 | 113 | 31.27 | 31.27 | `0206efa4d860` |
| TICTACT | Perfect | 11792 | 512 | 27.17 | 31.23 | `705535028482` |
| UPPLATST | Perfect | 18837 | 468 | 31.25 | 31.24 | `ad4c0459c012` |
| BOUNCE | Perfect | 21868 | 512 | 29.53 | 31.25 | `375fa8d208c3` |
| BASKTETT | Perfect | 36303 | 512 | 31.02 | 31.25 | `c0d524ab62f9` |
| BEGINT | Perfect | 4672 | 512 | 31.05 | 31.24 | `f2cf7d5359d7` |
| ROBOINGT | Campaign | 31909 | 171 | 27.93 | 31.61 | `d7d6cb3d01bc` |
| SPIRBRIT | Perfect | 15155 | 512 | 30.23 | 31.24 | `b2a64b751bc7` |
| TBOUNCET | Perfect | 59460 | 121 | 31.24 | 31.26 | `016bfe409f8b` |
| ROPINTT | Perfect | 55689 | 512 | 31.39 | 31.45 | `0a88dcbc9367` |
| ROPPILT | Perfect | 6343 | 512 | 31.25 | 31.25 | `1e13199cde5b` |
| CONNIE | Perfect | 52383 | 512 | 25.66 | 31.27 | `3fd968fba360` |
| LOWHOPT | Perfect | 54049 | 117 | 31.24 | 31.24 | `7f64e2e94d40` |
| HOPHALLT | Perfect | 54371 | 306 | 31.24 | 31.24 | `3c616b20ce73` |
| SECBOXT | Perfect | 57802 | 128 | 31.08 | 31.13 | `a9b5f979aa70` |
| BINK | Perfect | 18482 | 129 | 31.23 | 31.22 | `6086d03371ae` |
| YYYHALLT | Perfect | 20290 | 127 | 25.91 | 31.89 | `d63f7d88e051` |
| STBHAL2T | Perfect | 2714 | 512 | 27.71 | 31.20 | `7d3a7612c0ad` |
| STBASK2T | Perfect | 1210 | 242 | 31.25 | 31.26 | `4cbf6d29f208` |
| EXBASKT | Perfect | 42429 | 110 | 27.46 | 32.10 | `eb6ed8fe2cd6` |
| BOHALLT | Perfect | 13371 | 512 | 30.70 | 31.31 | `56c0c17a1f9e` |
| THALLT | Perfect | 32927 | 88 | 31.24 | 31.24 | `01a5f091d34c` |
| FLATSLIT | Perfect | 31964 | 411 | 31.25 | 31.25 | `80ce60fa2930` |
| PIT | PIT | 32255 | 31 | 31.27 | 31.28 | `78781ae29406` |
| UPPLADOT | Perfect | 19913 | 137 | 31.20 | 31.21 | `8d42b5462bae` |
| CANHALLT | Perfect | 35956 | 126 | 31.23 | 31.23 | `f8d395a6bccf` |
| DONKEYT | Perfect | 34503 | 512 | 31.25 | 31.25 | `4a9b0088c348` |
| DONKSPIT | Perfect | 34119 | 140 | 31.26 | 31.25 | `179cb1078f06` |
| FHITT | Perfect | 49429 | 512 | 31.25 | 31.25 | `943693b013e0` |
| RETHALLT | Perfect | 48769 | 260 | 31.26 | 31.26 | `d136cafd2173` |
| PENDROPT | Perfect | 50781 | 512 | 31.24 | 31.24 | `cef5c46d4f0b` |

## Dragonfly

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| WENTER | Perfect | 9 | 63 | 30.87 | 31.08 | `c81a349ce5d6` |
| NJ | Perfect | 35728 | 512 | 31.25 | 31.25 | `413f5c78f156` |
| DROPIT | Perfect | 57216 | 41 | 31.52 | 31.49 | `5b6b466b534a` |
| WATEND | Perfect | 60642 | 63 | 31.26 | 31.26 | `1570d65a88a7` |
| BMIKES | Perfect | 57336 | 512 | 23.43 | 31.42 | `e7eb4dde4dbc` |
| HICHAIR | Perfect | 16126 | 512 | 28.94 | 31.25 | `e408afe475a0` |
| PL2DOWN | Perfect | 32479 | 121 | 31.26 | 31.26 | `860b8b968f72` |
| NICKPIT | Perfect | 26043 | 512 | 25.52 | 31.41 | `a22c781d33b1` |
| STATUES | Perfect | 41984 | 512 | 28.21 | 31.18 | `04b475fa3104` |
| GUN | Perfect | 33681 | 512 | 27.73 | 31.30 | `2b3972c03c3f` |
| SHSWING | Perfect | 24690 | 305 | 30.45 | 31.24 | `887dc18010d4` |
| DOME | Perfect | 4274 | 353 | 24.10 | 31.29 | `5169c9dbe0e1` |
| ZING | Perfect | 2956 | 512 | 29.95 | 31.25 | `7e008e627e5a` |
| BREATH | Perfect | 2177 | 40 | 31.27 | 31.27 | `3e0a269bc89b` |
| DRAIN | Perfect | 1084 | 283 | 31.25 | 31.25 | `123cf7d58337` |
| WRITE | Perfect | 5359 | 512 | 17.60 | 30.99 | `0fe400ed6cfb` |
| ARCH | Perfect | 13901 | 512 | 31.25 | 31.25 | `96cd3509c9c3` |
| TOWRITE | Perfect | 5120 | 34 | 26.79 | 32.84 | `4881d90b841c` |
| TOKEY2 | Perfect | 27988 | 312 | 30.67 | 31.20 | `f6b0a10f183c` |
| DIVE | Perfect | 54437 | 512 | 30.50 | 31.24 | `41f871477145` |
| JOINT | Perfect | 46084 | 240 | 31.24 | 31.24 | `d0b30d9d6be2` |
| TOKEY1 | Perfect | 43993 | 223 | 31.31 | 31.24 | `b0c421a46586` |
| CIRCA | Perfect | 46705 | 512 | 31.25 | 31.25 | `349f130423e8` |
| PLUNGE | Perfect | 53825 | 185 | 31.19 | 31.20 | `a25b964b7b7c` |
| PLUP | Perfect | 33121 | 210 | 28.86 | 31.14 | `4d24a70bb6ca` |
| PL2UP | Perfect | 32814 | 111 | 31.25 | 31.24 | `0dd93533b978` |
| PLDOWN | Perfect | 32071 | 149 | 31.25 | 31.25 | `4f40ab239170` |
| STREAMER | Perfect | 29707 | 512 | 31.03 | 31.25 | `ee30687b0cc6` |
| VENT | Perfect | 50367 | 512 | 27.83 | 31.43 | `c6e504067d31` |
| TSQUARE | Perfect | 30907 | 272 | 31.24 | 31.24 | `554d8fba9514` |
| L | Perfect | 23739 | 150 | 25.39 | 31.47 | `6c3fd98e3413` |
| DELUXE | Perfect | 52515 | 202 | 29.45 | 31.51 | `069def31da33` |
| DROPIN | Perfect | 56812 | 147 | 28.61 | 31.14 | `30ebeb09aee3` |
| BELLE | Perfect | 52058 | 167 | 31.26 | 31.26 | `71aad9197feb` |
| SNICK | Perfect | 49969 | 63 | 29.37 | 31.26 | `2e308c84808a` |

## Monkey

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| INAPE | Perfect | 9 | 29 | 31.25 | 31.26 | `1d1c1e37da91` |
| UPTRI | Perfect | 13740 | 512 | 31.26 | 31.26 | `022a3491e0f0` |
| TOAPE | Perfect | 72571 | 114 | 31.25 | 31.25 | `b10fe60ec6cc` |
| APEFACE | Perfect | 563 | 512 | 31.33 | 31.26 | `804726e683d1` |
| GONE2 | Campaign | 43515 | 79 | 31.26 | 31.27 | `6aff70cd22aa` |
| TAYCRIB | Perfect | 74149 | 512 | 31.25 | 31.25 | `644aba3a1da1` |
| GONER | Perfect | 75431 | 44 | 31.26 | 31.27 | `1c3d33b8557e` |
| APE | Campaign | 42473 | 451 | 31.25 | 31.25 | `e177d64a7b54` |
| GLASSES | Perfect | 10159 | 512 | 31.25 | 31.25 | `10d38f094687` |
| TOOTHBAR | Perfect | 21433 | 512 | 28.21 | 31.21 | `5699a7ca6516` |
| CIRCDRP | Perfect | 68665 | 512 | 31.26 | 31.26 | `c469dd0025f8` |
| WAXOFF | Perfect | 41015 | 512 | 31.24 | 31.24 | `0a315d6cd088` |
| HUBEAST | Perfect | 8027 | 476 | 26.27 | 31.26 | `b94d582d60b3` |
| OBHALL | Perfect | 15036 | 96 | 31.22 | 31.25 | `af11838a4707` |
| LEFTRITE | Perfect | 44412 | 393 | 31.26 | 31.26 | `b08649138a55` |
| FIRSTUP | Perfect | 60924 | 365 | 31.26 | 31.26 | `569547602881` |
| SANDLAND | Perfect | 71579 | 187 | 31.24 | 31.22 | `45a0c27be4f1` |
| HUBSOUTH | Perfect | 26877 | 299 | 31.24 | 31.24 | `907e057ce427` |
| FIRECATC | Perfect | 63254 | 512 | 31.03 | 31.25 | `f9e03d2518a2` |
| APECANON | Perfect | 62742 | 188 | 31.28 | 31.27 | `db7c9747ae23` |
| OBHALL2 | Perfect | 15302 | 441 | 31.25 | 31.25 | `b61317decf50` |
| HUBNORTH | Campaign | 17972 | 131 | 31.24 | 31.26 | `bdc85f5e2555` |
| SEMICIRC | Perfect | 38855 | 512 | 31.20 | 31.24 | `f531c737d9d5` |
| WAXON | Perfect | 42352 | 512 | 31.33 | 31.33 | `d10bd74095a4` |
| PLATRO | Perfect | 2583 | 512 | 31.25 | 31.25 | `828ecceb138b` |
| LONGPOKE | Perfect | 27616 | 512 | 28.32 | 31.31 | `ff783f594469` |
| HUB | Perfect | 25939 | 399 | 30.93 | 31.26 | `b6ee2e9b3e3c` |
| HUBWEST | Perfect | 38524 | 120 | 31.20 | 31.21 | `1ab8ae138474` |
| SEMIWAX | Perfect | 40566 | 95 | 31.26 | 31.26 | `40055c38b922` |
| OBHALL3 | Perfect | 16959 | 512 | 31.25 | 31.25 | `3e37ac807987` |
| CATCHALL | Perfect | 68417 | 89 | 31.20 | 31.21 | `c82bf8e51a80` |
| FIGHTSLD | Campaign | 41039 | 43 | 31.27 | 31.27 | `4b74e6d915af` |
| LOWUPTRI | Perfect | 13239 | 183 | 31.23 | 31.24 | `0bd2fe7f9ae3` |
| HUBBOT | Perfect | 9916 | 87 | 30.80 | 30.82 | `a99a094f923a` |
| HUBTOP | Campaign | 17422 | 59 | 31.77 | 32.64 | `b5acaff695ba` |
| UPHEAD | Perfect | 20187 | 512 | 31.24 | 31.24 | `4197f22dba2e` |

## Circus

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| FIVEJUMP | Perfect | 9 | 512 | 31.25 | 31.25 | `671b75eec3a0` |
| TOBOSS | Perfect | 55843 | 512 | 31.25 | 31.25 | `3ae7e3a9fda9` |
| KGROOM | Perfect | 58821 | 512 | 30.63 | 31.22 | `b053b06e48a8` |
| GONE2 | Perfect | 55593 | 90 | 31.25 | 31.25 | `cc9bd8f04cae` |
| SHORT | Perfect | 58467 | 129 | 29.96 | 31.11 | `c6cc0451b057` |
| ENDIT | Perfect | 61925 | 60 | 31.26 | 31.26 | `106a7e6a24ad` |
| BIGSWING | Perfect | 16221 | 512 | 31.25 | 31.25 | `eb01dce3523b` |
| PADKEYHA | Perfect | 38485 | 158 | 31.25 | 31.25 | `bba62b2de9e5` |
| THWACK | Perfect | 30326 | 512 | 31.29 | 31.26 | `be3cfd7bfb52` |
| ROLLERM | Perfect | 24669 | 512 | 31.24 | 31.24 | `235239df1fa5` |
| SWINGHAL | Perfect | 54081 | 191 | 31.26 | 31.25 | `71ad14f48a19` |
| TOCHICK | Campaign | 37040 | 108 | 31.24 | 31.24 | `94dd646b7208` |
| HELP | Perfect | 54901 | 276 | 31.26 | 31.26 | `a04e5cd791d6` |
| FLING | Perfect | 14309 | 512 | 31.24 | 31.24 | `04304ff1e903` |
| DROPHALL | Perfect | 15503 | 289 | 31.24 | 31.24 | `a8cfb6db99d9` |
| BUFTRICK | Campaign | 31261 | 111 | 31.23 | 31.24 | `c1818b133488` |
| BASHOOT2 | Perfect | 18834 | 512 | 30.07 | 31.28 | `aecd1e4c8571` |
| FANBOUNC | Perfect | 31664 | 512 | 31.03 | 31.25 | `b6821a6c4d85` |
| BSHALL | Perfect | 22325 | 124 | 31.19 | 31.21 | `713ff5f9d9d2` |
| HEADER | Perfect | 10527 | 512 | 31.26 | 31.25 | `1e89e91c8b5f` |
| LAVA | Perfect | 38918 | 512 | 31.25 | 31.25 | `548755714a48` |
| BLADHALL | Perfect | 28248 | 108 | 31.24 | 31.24 | `dba584eaf7b8` |
| SQUIRTUP | Perfect | 22667 | 512 | 31.33 | 31.27 | `2ce66e0e500f` |
| QSPIRE | Perfect | 45345 | 512 | 31.27 | 31.27 | `c955f92aebdf` |
| CIRFLIN2 | Perfect | 4233 | 512 | 31.25 | 31.25 | `8d9aef67f8e2` |
| BFLY | Perfect | 46691 | 512 | 31.24 | 31.25 | `6a94110ff287` |
| TURNCAN | Perfect | 2588 | 512 | 31.25 | 31.25 | `aff6b9e9fa77` |
| CFHOOK | Perfect | 6222 | 87 | 31.24 | 31.24 | `67fd8bdb88cf` |
| FINSLIDE | Perfect | 29126 | 57 | 31.27 | 31.27 | `c6350670196a` |
| PHALL3 | Perfect | 10353 | 61 | 31.22 | 31.23 | `d39950ec8977` |
| BOINGRM | Perfect | 6466 | 154 | 31.65 | 31.53 | `5bf54c806d0e` |
| SWHALLA | Perfect | 47911 | 66 | 31.21 | 31.21 | `0e3f88002935` |
| HALLA | Campaign | 9164 | 45 | 20.15 | 25.08 | `7374ece520ac` |

## Spikes

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| INCOME | Perfect | 9 | 24 | 31.27 | 31.26 | `badd1e821236` |
| SKBROOM | Campaign | 45600 | 512 | 25.44 | 30.14 | `7bba18103d87` |
| SWITCHD | Perfect | 62852 | 79 | 26.07 | 32.04 | `a9c849a0f577` |
| T2DOWN | Perfect | 65723 | 108 | 31.26 | 31.25 | `7fc01935d104` |
| MAZER | Campaign | 27026 | 512 | 30.58 | 31.24 | `dc8799e1d3bf` |
| FUNNEL | Campaign | 9915 | 209 | 31.25 | 31.25 | `9edf16c2e691` |
| MCEAST | Campaign | 7773 | 209 | 31.27 | 31.28 | `9e574c9247ad` |
| BEACH | Campaign | 4319 | 512 | 31.25 | 31.25 | `46fdf60cd567` |
| ENDOR | Campaign | 39498 | 512 | 30.80 | 31.25 | `3ee787d06406` |
| DUH | Campaign | 19233 | 309 | 31.25 | 31.25 | `25988fa6397a` |
| MZEXIT | Campaign | 28731 | 127 | 31.25 | 31.25 | `53d597cca1bd` |
| MZENTER | Perfect | 36991 | 274 | 31.24 | 31.24 | `62cd4eba3d30` |
| MZL1 | MZLEFT | 37802 | 34 | 31.28 | 31.28 | `dd0f7e877007` |
| MZL3 | MZLEFT | 38034 | 103 | 31.27 | 31.26 | `7ef799323b85` |
| MZL2 | MZLEFT | 37905 | 44 | 31.26 | 31.27 | `ab4c1e3ae887` |
| MZLEFT | MZLEFT | 37662 | 48 | 31.25 | 31.25 | `863926df8c55` |
| MZHOOK | MZHOOK | 38313 | 59 | 31.26 | 31.26 | `d9ccb4d2a1dd` |
| MZT | MZHOOK | 38025 | 104 | 31.24 | 31.24 | `70d0283f1ad1` |
| MZRIGHT | Perfect | 37679 | 126 | 31.24 | 31.24 | `c4c2baa3879d` |
| LILINK | Campaign | 23033 | 105 | 31.22 | 31.22 | `eed5680d7228` |
| FOYA | Perfect | 85 | 464 | 31.00 | 31.24 | `f769d83a6ba0` |
| WELL | Campaign | 12574 | 260 | 31.25 | 31.26 | `454983a9faa7` |
| ESCAPE | Campaign | 41385 | 512 | 31.25 | 31.25 | `cae5406a2fef` |
| BOOJUMP | Campaign | 15357 | 512 | 31.24 | 31.24 | `6bd8a8baa0aa` |
| HDKEE | Campaign | 21391 | 473 | 31.25 | 31.25 | `54b32b7512e1` |
| WORKS | Perfect | 1153 | 512 | 31.26 | 31.26 | `261cd5a1c72f` |
| ELBOW | Campaign | 34334 | 132 | 31.32 | 31.26 | `f2404f326ba8` |
| LEAVE | Campaign | 43406 | 210 | 31.23 | 31.23 | `fe4e3e004fc8` |
| HOWEST | Perfect | 45758 | 141 | 31.23 | 31.23 | `6469891cb8fa` |
| TANK | Perfect | 53401 | 451 | 31.25 | 31.25 | `383a547cbfa3` |
| BOPPER | Campaign | 23325 | 320 | 31.24 | 31.24 | `40e491c05869` |
| SLIDE | Perfect | 56274 | 120 | 31.23 | 31.23 | `553e8dea60ae` |
| MCWEST | Perfect | 47222 | 462 | 29.52 | 31.25 | `c65c25334e96` |
| BENDER | Campaign | 3811 | 180 | 31.27 | 31.27 | `63751768304d` |
| BALL | Campaign | 24105 | 112 | 31.23 | 31.23 | `99717a1bf00a` |
| UPTO | Perfect | 54444 | 96 | 31.29 | 31.32 | `279369de0dda` |
| GASP | Campaign | 37633 | 212 | 31.25 | 31.25 | `861c9c54b534` |
| HOEAST | Campaign | 8332 | 108 | 31.23 | 31.23 | `568387cdcd53` |
| DIVER | Campaign | 36461 | 349 | 31.25 | 31.25 | `e054063d1f13` |
| CROSS | Campaign | 12232 | 124 | 31.25 | 31.25 | `1823a0455a64` |
| UP | Perfect | 52501 | 123 | 31.25 | 31.25 | `e040fa83d0d9` |
| TRAP | Perfect | 33435 | 154 | 31.24 | 31.24 | `0be2d5d10fd9` |
| SKALLEY | Campaign | 19992 | 399 | 31.25 | 31.25 | `2d3b06046aac` |
| SKALLEY2 | Campaign | 14399 | 409 | 31.25 | 31.25 | `80405f6644dd` |
| CONVOY | Campaign | 43966 | 512 | 30.70 | 31.35 | `67d794147fab` |

## Rat Race

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| WELCOME | Perfect | 14100 | 140 | 24.55 | 26.96 | `e35a3d5cd417` |
| RBOSS | Perfect | 43847 | 512 | 18.61 | 26.88 | `5f056df84229` |
| RATEND | Campaign | 36036 | 31 | 31.26 | 31.26 | `ff981bc040e5` |
| LIL | Perfect | 43810 | 9 | 21.93 | 26.28 | `b7f24b8577ae` |
| FLOWER | Perfect | 35570 | 512 | 30.84 | 30.88 | `e16b81f8ff5c` |
| WASHER | Perfect | 8861 | 418 | 28.04 | 31.37 | `1c06b8a592df` |
| DROPS | Perfect | 1930 | 399 | 31.26 | 31.26 | `7def1fccf9a3` |
| F | Perfect | 33238 | 512 | 30.00 | 30.63 | `20b1e1294d55` |
| INTOIT | Perfect | 11759 | 97 | 31.44 | 31.54 | `984d53cbdbe3` |
| FRIGHT | Campaign | 28827 | 96 | 28.64 | 31.44 | `3030507748cd` |
| SPINDY | Perfect | 18255 | 512 | 31.26 | 31.26 | `01b15d595f5d` |
| SPIBOUND | Perfect | 16329 | 98 | 28.99 | 32.21 | `30b5d68fa895` |
| PURDIE | Perfect | 12508 | 15 | 30.49 | 33.66 | `b27ac1d92c59` |
| TOPVAT | Perfect | 8586 | 39 | 25.74 | 33.52 | `bbc1a2bd9d70` |
| SWEEP | Perfect | 9837 | 197 | 23.15 | 31.67 | `74a93a0c1300` |
| TOWELL | Perfect | 11436 | 90 | 26.13 | 32.09 | `53ff184a2f0d` |
| TOOWELL | Campaign | 10660 | 27 | 29.80 | 31.63 | `53aaa52ba77e` |
| SPIRAL | Perfect | 16602 | 512 | 31.25 | 31.25 | `5eeb492ead51` |
| MRBOT | Perfect | 23206 | 42 | 27.69 | 31.19 | `0ae9a0e4d876` |
| SHOOT | Perfect | 22667 | 199 | 31.23 | 31.24 | `085538bd9729` |
| LOCRICK | Campaign | 18860 | 189 | 31.19 | 31.56 | `4f03d4900024` |
| BUMHALL | Perfect | 26144 | 126 | 31.06 | 31.17 | `0faa4450a653` |
| CIRCK | Perfect | 25106 | 449 | 22.27 | 31.21 | `ba3128c1ed2b` |
| MRBUMP | Perfect | 23552 | 512 | 31.25 | 31.25 | `db2b63450227` |
| SLIDE | Perfect | 20209 | 20 | 31.27 | 31.27 | `bc0fbc074b23` |
| KEY1 | Perfect | 21531 | 498 | 30.77 | 31.21 | `deb494c42722` |
| TOSPIND | Perfect | 27265 | 110 | 31.18 | 31.19 | `d637f0279754` |
| MRTOP | Perfect | 24858 | 36 | 19.71 | 32.24 | `d9cbf0515ea1` |
| THEREST | Perfect | 553 | 53 | 21.61 | 21.53 | `f9bf55d4f385` |
| FLEFT | Perfect | 1679 | 90 | 31.17 | 31.17 | `c5691b785c75` |
| TOVAT | Perfect | 2868 | 24 | 29.28 | 29.74 | `4cc941c6fe72` |
| VATOR | Perfect | 2945 | 512 | 31.25 | 31.25 | `364939be2c49` |
| RESET | RESET | 2869 | 108 | 27.92 | 31.46 | `917bef19b946` |

## Halls

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| DROPIN | Perfect | 9 | 44 | 31.27 | 31.27 | `ecc6ebd8889e` |
| KILLER | Perfect | 30469 | 512 | 30.79 | 31.25 | `418d806b2fc0` |
| ROTATE | Perfect | 11107 | 291 | 31.24 | 31.24 | `b92307d9d14d` |
| SKIING | Perfect | 23334 | 457 | 31.25 | 31.25 | `88e7775c2822` |
| WSTART | Campaign | 31337 | 360 | 31.24 | 31.24 | `e070853c82aa` |
| TOBOSS | Perfect | 48989 | 159 | 31.25 | 31.25 | `e45540916b29` |
| MROOM | Perfect | 47798 | 512 | 29.79 | 31.29 | `4c77b2cd92af` |
| OUNDIE | Perfect | 5785 | 443 | 31.26 | 31.26 | `253e9a1b1b01` |
| CREPE | Perfect | 16667 | 512 | 31.06 | 31.26 | `3e87d3b11df1` |
| ARENA | Perfect | 26078 | 170 | 31.24 | 31.25 | `957b7a698e56` |
| JUMPER | Perfect | 23016 | 115 | 31.26 | 31.25 | `4cebc8bab530` |
| ROUND | Perfect | 21606 | 186 | 31.25 | 31.24 | `3f232697507f` |
| FASTLANE | Perfect | 4499 | 512 | 31.25 | 31.25 | `9a3f104b4d2c` |
| UNDIE | Perfect | 39601 | 512 | 31.04 | 31.25 | `51455972a9d9` |
| CONMAN | Perfect | 36076 | 512 | 31.25 | 31.26 | `8dc368d51086` |
| WHEELS | Perfect | 18028 | 512 | 31.25 | 31.25 | `adcc7319c89f` |
| RING | Campaign | 28965 | 288 | 31.24 | 31.26 | `ef4977680059` |
| SOLVE | Perfect | 354 | 51 | 31.26 | 31.26 | `1f73ca6d4330` |
| TSQ | Perfect | 29343 | 131 | 31.19 | 31.22 | `31d7ecec7fd9` |
| QSQ | Perfect | 29179 | 57 | 31.25 | 31.25 | `9eba2c9c645b` |
| UPJUMP | Perfect | 28717 | 169 | 31.24 | 31.24 | `bb340e385a7a` |
| TOUT | Perfect | 35110 | 69 | 31.26 | 31.26 | `58d02cd294fa` |
| TORING | Campaign | 29682 | 38 | 31.20 | 31.20 | `2e75bd33050c` |
| FLIP | Perfect | 14007 | 512 | 31.25 | 31.25 | `6deb49dfcfd2` |
| RAMPS | Perfect | 12569 | 165 | 31.27 | 31.25 | `e8aec98f1258` |
| RAMPOUT | Perfect | 13847 | 56 | 31.24 | 31.24 | `7e25502d130e` |
| CLOW | Perfect | 16565 | 34 | 31.23 | 31.25 | `04ffdeb51645` |
| L01 | Perfect | 17902 | 43 | 31.24 | 31.24 | `66ef8e1613ea` |
| T0 | Perfect | 502 | 57 | 31.26 | 31.26 | `a4c5f2cc71e6` |
| RAMPUP | Perfect | 13020 | 343 | 30.60 | 31.25 | `2c49a888f5a7` |
| L2 | Perfect | 667 | 51 | 31.27 | 31.27 | `98eb7fc8b10e` |
| L3 | Perfect | 45908 | 36 | 31.25 | 31.26 | `18c25ac98e09` |
| FALLING | Perfect | 31929 | 512 | 31.26 | 31.26 | `d74bb8e3c982` |
| TTOO | Perfect | 11830 | 169 | 31.24 | 31.24 | `85978e532364` |
| LLEEV | Perfect | 10964 | 49 | 31.17 | 31.15 | `92c2fcaed185` |
| ROOTER | Perfect | 2072 | 512 | 31.25 | 31.25 | `426f164e8adb` |
| LLEAV | Perfect | 4351 | 51 | 31.26 | 31.27 | `a103c98999cb` |
| TOCONMAN | Perfect | 35871 | 72 | 31.18 | 31.17 | `2a35a9b86b0e` |
| TOGEER | Perfect | 38039 | 66 | 28.84 | 31.28 | `232b86d02357` |
| GEER | Perfect | 38225 | 512 | 30.96 | 31.23 | `2c77871b47fc` |
| TOUND | Perfect | 40960 | 54 | 31.15 | 31.13 | `a2752b55be95` |
| OTOUND | Perfect | 6811 | 42 | 31.06 | 31.03 | `58e0211c76c0` |

## Bonus asset 1

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| BOUNCE | Perfect | 9 | 512 | 28.61 | 31.44 | `a19f04b3e1b9` |

## Bonus asset 2

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| WHIRL | Perfect | 9 | 512 | 31.02 | 31.25 | `01a07fb637f6` |

## Bonus asset 3

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| TRAP | Perfect | 9 | 512 | 31.26 | 31.26 | `864c8b058965` |

## Bonus asset 4

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| ANGLES | Perfect | 9 | 512 | 26.60 | 31.25 | `8dfe38d4b7e9` |

## Bonus asset 5

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| TOP | Perfect | 9 | 72 | 23.13 | 31.26 | `b45f795189e7` |
| BLROOM | Perfect | 1373 | 183 | 27.85 | 31.29 | `64f37231421e` |

## Bonus asset 6

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| BONUS8 | Perfect | 9 | 512 | 31.25 | 31.25 | `b41ffd1480ce` |
| BONUS5 | Perfect | 2251 | 512 | 31.25 | 31.25 | `eb55f515245d` |
| OBJECT01 | Perfect | 2158 | 30 | 31.34 | 31.31 | `6de12198b056` |

## Bonus asset 7

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| FLIPPER | Perfect | 9 | 512 | 31.25 | 31.25 | `092576e3107c` |

## Bonus asset 8

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| BA | Perfect | 9 | 512 | 31.25 | 31.25 | `26a0eca831f7` |

## Bonus asset 9

| Room | Route | Input tick | Frames | Fixed fps | Catch-up fps | Fixed RGB SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| GEMBOX | Perfect | 9 | 102 | 20.51 | 27.79 | `f62f983409d8` |

## Records outside the playable-room table

The level files contain 344 room records. The 329 rows above have a continuous ordinary-controller visit as the current room. The other 15 consist of eight PRELOAD records, six scenery records and the alternate Monkey finish volume DOWNDROP. The table gives actual rendering observations from the paired tests. Where the renderer submitted scenery, the rate belongs to the whole frame from the named playable room. See the [room graph and collision findings](../../../N64_PROFILING.md#room-records-without-a-host-timing-window).

| Stage | Record | Current-room sample | Scenery meshes drawn | Whole-frame catch-up fps |
| --- | --- | --- | ---: | ---: |
| Temple | BETTY | — | 0 | — |
| Temple | BOB | ENTER | 504 | 31.25 |
| Temple | SUE | PLACE | 405 | 31.25 |
| Temple | PRELOAD | — | 0 | — |
| Cat Caves | PRELOAD | — | 0 | — |
| Lair | PRELOAD | — | 0 | — |
| Dragonfly | PRELOAD | — | 0 | — |
| Monkey | DOWNDROP | — | 0 | — |
| Circus | SUE | — | 0 | — |
| Circus | PRELOAD | — | 0 | — |
| Spikes | SUE | BEACH | 104 | 31.25 |
| Spikes | PRELOAD | — | 0 | — |
| Halls | OUTSIDE | TOBOSS | 69 | 31.25 |
| Halls | PRELOAD | — | 0 | — |
| Bonus asset 9 | PRELOAD | — | 0 | — |

Each PRELOAD record has twelve collision triangles and no room links. The smallest gap between its bounding box and any timed room in the same stage ranges from 47.74 world units (Temple) to 512.88 (Cat Caves). Only TOAPE overlaps the DOWNDROP box. TOAPE retains the player on its corridor floor during the 267 host updates inside the overlapping volume.

## Catch-up samples below 30 fps

The instrumented replay reports section times during the measured interval. Scene and HUD submission are part of the overall draw time. The signal processor (RSP) and display processor (RDP) activity percentages use one-millisecond samples.

**t1/FLEX** (29.94 fps). RSP active 35.3%, RDP active 27.8%.
  player 5.08 ms/frame, events 0.77 ms/frame, actors 0.95 ms/frame, animation 1.62 ms/frame, scene 7.69 ms/frame, HUD 0.44 ms/frame, completion wait 9.12 ms/frame.
  The largest room submission cost was FLEX, with 4.46 ms/frame for objects and 0.22 for the room mesh.
  Object submission leads the work within FLEX. Time each visible object to identify the most expensive draw before changing the renderer.

**rec/CCBHALLZ** (27.40 fps). RSP active 33.7%, RDP active 31.3%.
  player 7.35 ms/frame, events 0.81 ms/frame, actors 1.07 ms/frame, animation 0.97 ms/frame, scene 9.58 ms/frame, HUD 0.44 ms/frame, completion wait 13.63 ms/frame.
  The largest room submission cost was BLOW2Z, with 1.19 ms/frame for objects and 4.80 for the room mesh.
  The neighboring BLOW2Z mesh costs four times as much to submit as its objects. Measure visible mesh batches and test whether any batches can be culled with identical pixels.

**flingy/HALLA** (25.08 fps). RSP active 40.7%, RDP active 38.2%.
  player 7.93 ms/frame, events 0.85 ms/frame, actors 1.97 ms/frame, animation 1.33 ms/frame, scene 16.57 ms/frame, HUD 0.46 ms/frame, completion wait 16.54 ms/frame.
  The largest room submission cost was HALLA, with 3.98 ms/frame for objects and 0.65 for the room mesh.
  Scene submission and the completion wait each exceed 16 ms in the instrumented build. Split scene time by visible room and object, and test the costliest draw against the fixed-tick image.

**christ/WELCOME** (26.96 fps). RSP active 48.0%, RDP active 42.9%.
  player 5.40 ms/frame, events 0.81 ms/frame, actors 2.15 ms/frame, animation 1.88 ms/frame, scene 9.99 ms/frame, HUD 0.44 ms/frame, completion wait 18.26 ms/frame.
  The largest room submission cost was WELCOME, with 4.80 ms/frame for objects and 0.21 for the room mesh.
  WELCOME objects lead submission while the completion wait exceeds the whole CPU scene interval. Compare per-object draw costs and GPU activity for the most expensive objects.

**christ/RBOSS** (26.88 fps). RSP active 43.3%, RDP active 39.5%.
  player 7.50 ms/frame, events 0.71 ms/frame, actors 1.96 ms/frame, animation 2.84 ms/frame, scene 15.08 ms/frame, HUD 0.44 ms/frame, completion wait 18.81 ms/frame.
  The largest room submission cost was RBOSS, with 7.29 ms/frame for objects and 1.65 for the room mesh.
  RBOSS objects dominate local submission. Profile shared rat poses and draw commands to reduce repeated work at full animation rate. The private half-rate experiment is documented in the profiling guide.

**christ/LIL** (26.28 fps). RSP active 42.6%, RDP active 41.5%.
  player 9.93 ms/frame, events 0.75 ms/frame, actors 1.25 ms/frame, animation 2.67 ms/frame, scene 16.30 ms/frame, HUD 0.42 ms/frame, completion wait 22.47 ms/frame.
  The largest room submission cost was RBOSS, with 12.28 ms/frame for objects and 1.65 for the room mesh.
  Drawing objects in neighboring RBOSS accounts for most of the scene time. Measure which rats contribute visible pixels from LIL and test visibility rejection against the exact image.

**christ/THEREST** (21.53 fps). RSP active 70.8%, RDP active 69.4%.
  player 5.34 ms/frame, events 0.73 ms/frame, actors 1.13 ms/frame, animation 1.41 ms/frame, scene 7.16 ms/frame, HUD 0.44 ms/frame, completion wait 39.33 ms/frame.
  The largest room submission cost was F, with 1.49 ms/frame for objects and 0.12 for the room mesh.
  The graphics completion wait dominates, and both graphics processors were busy in about seven of ten samples. Measure coverage and overdraw with a per-room draw breakdown on the same camera path.

**christ/TOVAT** (29.74 fps). RSP active 14.3%, RDP active 12.3%.
  player 9.79 ms/frame, events 1.39 ms/frame, actors 4.03 ms/frame, animation 1.68 ms/frame, scene 4.90 ms/frame, HUD 0.45 ms/frame, completion wait 3.87 ms/frame.
  The largest room submission cost was VATOR, with 0.34 ms/frame for objects and 0.36 for the room mesh.
  Player simulation exceeds scene submission while both graphics processors show low activity. Split player movement time into collision candidates and contact sweeps.

**bonus9/GEMBOX** (27.79 fps). RSP active 42.1%, RDP active 38.0%.
  player 2.56 ms/frame, events 0.09 ms/frame, actors 3.92 ms/frame, animation 2.50 ms/frame, scene 16.61 ms/frame, HUD 0.46 ms/frame, completion wait 17.67 ms/frame.
  The largest room submission cost was GEMBOX, with 11.48 ms/frame for objects and 2.10 for the room mesh.
  Local objects account for most scene submission. Separate per-object preparation from command submission and compare repeated mesh draws on this same input interval.
