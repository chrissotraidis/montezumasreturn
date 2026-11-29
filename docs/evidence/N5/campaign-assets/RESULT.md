# Partial campaign asset cartridge

## Eight default stages and nine bonuses

The current production cartridge has 1,868 staged files and 300 rooms. Two independent conversions produced identical 40,951,090-byte DragonFS images and identical 41,517,056-byte production ROMs. The 8 MiB ares diagnostic opened all 17 stage directories, verified each first room, read every named texture and music/effect file, and checked all 17 save identities for collisions. Dragonfly Dungeon adds 36 rooms, 59 textures, seven music tracks and 60 effects. Its entrance is WENTER and its save identity is `22c69a95`.

| Artifact | SHA-256 |
| --- | --- |
| Production .n64 | a7eec0fb9ccb5f83ef830887558a6c38448e1f697d797cbf902b4e0529d50b67 |
| Production .z64 | e674c8b1dfcde4329e0063cfb2fdf831708575bcbd47985b02d62fb3be67d2b6 |
| DragonFS | e9fe5e4d1e38708af7489ebe01a7cf84f0af9b07dc95563e8265d8f185425a4f |
| Asset diagnostic | 56cb6d868a3f5c952593b7748eefdd9e756effc87218d4e92db466c13b18d59b |

Production opens at the Temple title. Cat Caves is accessible through the earned stage map. The remaining staged records are available for subsequent campaign integration. Halls still needs conversion. Private builds are in the campaign-hud-integration worktree under `build/n64/campaign-assets/map-label-{a,b}`. [Earned transfer](../temple-cat-transfer/RESULT.md)

## Earlier seven-default cartridge


Seven default stages (Temple, Cat Caves, Lair, Monkey Madness, Aztec Circus, Spikes ’n’ Skulls and Rat Race) and the nine bonus records now share one DragonFS. Each stage has its own directory and save identity. The diagnostic ROM cold-boots in ares v148 with 8 MiB. It opens every stage's level, checks the first room, reads every named texture and music/effect stream, checks the actor and event files, and rejects duplicate save identities. The test reads actual files on the MIPS target.

Two clean conversions and builds in separate output directories produced identical DragonFS and ROM bytes. The cartridge is **36,487,168 bytes** (34.80 MiB). The 1,716 source payloads occupy 36,236,479 bytes before filesystem and code overhead. The build does not deduplicate streams. This is a capacity measurement for these stages and the diagnostic program. The two remaining defaults (Dragonfly Dungeon and Halls of Montezuma), alternates, optional movies, game code and ending still need their own assembled-cartridge checks.

| Artifact | SHA-256 |
| --- | --- |
| DragonFS (36,349,602 bytes) | 1ed7559e866d3629248a12d47c50d921fe33a4f1c0d8f5cc2783893d7946b315 |
| Diagnostic ROM | a841d0e28ce660ecfabf2b02961962eb2e4ef07353b177bdcdd33ff3bc9b587e |

From a checkout with the pinned N64 toolchain and audited disc extraction, run the commands below. Each build label must be fresh. The locally tested outputs are in the campaign-links worktree.

```sh
bash scripts/n64/campaign_assets.sh circus-repeat-a
bash scripts/n64/campaign_assets.sh circus-repeat-b
cmp build/n64/campaign-assets/circus-repeat-{a,b}/n5_campaign_assets.z64
local/n64/venv/bin/python scripts/n64/run_ares.py \
  build/n64/campaign-assets/circus-repeat-a/n5_campaign_assets.z64 \
  build/n64/campaign-assets/circus-repeat-a/ares --timeout 100
```

All sixteen records passed. There are 264 rooms, including the two-room and three-room bonus stages. The Temple first room is CANNY, Cat starts in SEEYA, Lair in ASTARTT, Monkey in INAPE, Circus in FIVEJUMP, Spikes in INCOME and Rat Race in WELCOME. The diagnostic performs file checks only. Ordinary in-ROM transitions between levels, campaign unlocks, stage-scoped save/load and the ending remain open.

Aztec Circus contributes 35 rooms, 79 textures, 15 music tracks and 77 effects. The probe read its existing save identity, `4158e75a`. All 200 staged Temple files (4,719,665 bytes) match the reviewed standalone controls-preset build byte for byte.

## Playable Temple entry from the shared filesystem

The production cartridge starts through the ordinary Temple title, controls and cave. The same DragonFS contains seven default stages and nine bonuses. Each stage-local request uses its selected directory, including streamed sound, texture and model paths. The menu artwork stays under Temple. The boot diagnostic exercises the same directory selector across all sixteen stages and verifies the individual save identities.

The clean conversion staged 1,717 files (36,238,344 bytes). The filesystem is 36,351,534 bytes, SHA-256 `2e9dff88a0e7095bc7e206389f6dcef87c6472e0f553740200b0d11236023e27`. The interactive cartridge is 36,896,768 bytes in either byte order. Two fresh production labels, `campaign-entry-release-a` and `campaign-entry-release-b`, produced identical complete cartridges with LLVM-resolved inline symbols. The little-endian `Campaign-Entry.n64` has SHA-256 `10222d842da884946296f132be78f1b6cdd6007ac2007f00d287b85bd0f15196`. The big-endian production ROM has SHA-256 `f3732debab9a08c5aa3a504fb2c558c9cad177ae904564d45caa6ca877f75c10`. Both diagnostic ROMs also match, SHA-256 `992471f08c3b83556ac14864ce4bfd7684268d6a7987e36ec6898db45784487f`. The original tested production executable and DragonFS match the repeated build byte for byte.

Gopher64 accepted ordinary input through title, Controls, its second page, Back, Start Temple, Pause and Resume on the production .n64. Ares detected a 4 MiB guest and displayed the Expansion Pak requirement on the same file. With 8 MiB the frontend diagnostic exercised all ten screens, saved once and loaded twice. Its 48 captured frames match the reviewed standalone health build byte for byte.

Run `bash scripts/n64/campaign_assets.sh <fresh-label>` to build the private interactive ROM and the asset diagnostic. Reaching another level from Temple through normal play, campaign-wide Pak continuation, Dragonfly Dungeon, Halls of Montezuma and the ending remain open.

The profiled assembled cartridge ran the complete normal Temple controller recording from CANNY through SEEYA. A test-only copy of the filesystem added the recording under t1. All 26,526 processor states matched the portable host, and the native campaign/regeneration, music, pickup, residency and four audiovisual checks passed. The four captures match the standalone health build exactly. The route presented 13,484 frames at 30.34 fps with 7,751,680 bytes peak, 24,576 bytes above the 7,727,104-byte standalone baseline. The mixer submitted 14,233,088 stereo frames with zero underruns, clipping or audited mismatches. These measurements use the pre-palette-optimization engine and distinguish the ordinary Temple route from a subsequent campaign transfer.

### Concurrent production conversions

Two campaign conversions started in the same checkout while the shared audio cache was empty. Previously, an effect encoder could read a WAV while the other conversion was still writing it. One observed process stayed in the SDK WAV reader seeking at end of file. Music renderer compilation and each content-addressed soundtrack or effect conversion now hold a per-entry file lock. Interrupted compiler output is published only after a successful link.

With the fix, both concurrent builds completed all eighteen datasets and linked identical production and audit cartridges. Their 53,526,528-byte playable ROMs matched in both orders. The big-endian SHA-256 is `db21dcead658839a37abc8fe0dd5a4ac93553cd32a9a320d01de417a81d6f4cb`. The little-endian SHA-256 is `64eaf025697378ca9e87ab318160cb62172c98816c4f1000741d8fe2782ec63e`. An independent conversion in another checkout produced the same playable bytes. The builder extracted and compared both ending streams from the linked images. Private receipts are under `build/n64/campaign-assets/cold-a` and `cold-b` in the audio-cache-lock worktree.

The exact production little-endian ROM also opened in Gopher64 v1.2.2 built from unmodified upstream source. With Expansion Pak enabled and overclocking off, the first process started Temple, moved Max, paused and saved. After closing the emulator, a fresh process used the assembled title's stage selector to restore the Temple note. The two processes agreed on generation 1, 12,812 bytes, CRC `5275cd74` and 1.904001 stage seconds. This checks the assembled release's normal opening and persistent title-load flow. The private review directory is `build/n64/review/campaign-nine-stage-20261128/`.

### Independent ares cold map check

Two separate ares launches of the campaign map probe used a fresh private Controller Pak. The first completed the Temple map fixture and saved Cat. The second restored Cat through the title selector with stage index 1 unlocked, bonus mask 1 and map score 16,500, matching the Gopher64 check. This exercises the map fixture and cartridge save implementation. The production ROM cold-restore check is recorded separately above.

## Assembled preview with the indexed Temple renderer

Two clean runs of `bash scripts/n64/campaign_assets.sh` from source revision `86bc4b2` produced the same 53,542,912-byte interactive ROM in each byte order. Both builds staged 2,073 files totaling 52,735,162 bytes. Every staged file and the entire DragonFS image match the earlier padded-finale campaign. The build extracted both ending streams from the linked production ROM and compared them with staging.

| Image | SHA-256 |
| --- | --- |
| Campaign-Entry.n64 | `616ca97c52192a69869dab626d8402bbd035965de3883dc171fe61d5358791a1` |
| Production .z64 | `af5d917ebfda9ca8ab173d27e7200ff463796cd09bb28c48565330c21f93345e` |
| Asset diagnostic .z64 | `a05473ccc99bf3d3b7c31f2fc484aca2a44dd28177f78a54529ed142c6d666e4` |
| DragonFS | `d5e5cf43265ddf7547fb0d6bff220e3858b955c34e4365beb317faa8dc74a0a7` |

Gopher64 v1.2.2 with 8 MiB read all nine default stages and nine bonuses from the diagnostic. All 344 rooms and eighteen save identities agreed with the padded-finale build. On the exact production .n64, ordinary keyboard controls started Temple, moved Max and saved from pause to a fresh port-one Controller Pak. A second process restored the same 12,812-byte generation-one note, CRC `d4736c9a`, through the title's stage selector and resumed gameplay. The private review folder contains both byte orders, notices, a play guide and checksums. Physical console and Pak verification remain pending.

## Optional Boss Start layouts

Run `bash scripts/n64/campaign_assets.sh FRESH_LABEL boss-starts` to add the nine retail X layouts alongside the nine campaign and nine bonus layouts, maps, and ending. The stock 64 MiB size guard still applies. The assembled production cartridge is 62,242,816 bytes. Two staging passes matched all 2,725 files (61,405,583 bytes) and produced identical big-endian production and audit cartridges. The little-endian production image has SHA-256 `caff1f7bb2da2ac29987cde4853166a0bb6d5810dc7b490246e0545d58696dbf`. The big-endian production image has SHA-256 `5d056732376fa854da8b80c5e240ecd7ac464c94e242c7b29b91c49db988aa0b`.

The Gopher64 cartridge audit opened all 27 stage roots and verified the first rooms, room and texture inventories, audio banks and distinct save identities. The nine X layouts add 36 rooms to the existing 344. Each extracted ending stream matched its staged bytes. Physical playback and selecting the X layouts from the cartridge map are separate checks. The private assembly, emulator receipt and fresh reproduction are in the native-boss-start worktree under `build/boss-assets` and `build/n64/campaign-assets/boss-starts-fresh`.
