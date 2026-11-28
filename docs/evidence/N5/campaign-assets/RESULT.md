# Partial campaign asset cartridge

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
