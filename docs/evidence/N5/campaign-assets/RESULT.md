# Partial campaign asset cartridge

Six default stages (Temple, Cat Caves, Lair, Monkey Madness, Spikes ’n’ Skulls and Rat Race) and the nine bonus records now share one DragonFS. Each stage has its own directory and save identity. The diagnostic ROM cold-boots in ares v148 with 8 MiB. It opens every stage's level, checks the first room, reads every named texture and music/effect stream, checks the actor and event files, and rejects duplicate save identities. The test reads actual files on the MIPS target.

Two clean conversions and builds in separate output directories produced identical DragonFS and ROM bytes. The cartridge is **31,358,976 bytes** (29.91 MiB). The 1,524 source payloads occupy 31,129,647 bytes before filesystem and code overhead. The build does not deduplicate streams. This is a capacity measurement for these stages and the diagnostic program. The three remaining defaults, alternates, optional movies, game code and ending still need their own assembled-cartridge checks.

| Artifact | SHA-256 |
| --- | --- |
| DragonFS (31,229,858 bytes) | d67cadf3c52d8900d2c94c5fa1e44e94d5c8f7d525d3630c32ab30c577a15a3c |
| Diagnostic ROM | 90605b90cc4c4257a7911553084d0c359d51bf1dcb7085fb772fc0f2ceca59d0 |

From a checkout with the pinned N64 toolchain and audited disc extraction, run the commands below. Each build label must be fresh. The locally tested outputs are in the campaign-links worktree.

```sh
bash scripts/n64/campaign_assets.sh normalized-a
bash scripts/n64/campaign_assets.sh normalized-b
cmp build/n64/campaign-assets/normalized-{a,b}/n5_campaign_assets.z64
local/n64/venv/bin/python scripts/n64/run_ares.py \
  build/n64/campaign-assets/normalized-a/n5_campaign_assets.z64 \
  build/n64/campaign-assets/normalized-a/ares --timeout 100
```

All fifteen records passed. There are 229 rooms, including the two-room and three-room bonus stages. The Temple first room is CANNY, Cat starts in SEEYA, Lair in ASTARTT, Monkey in INAPE, Spikes in INCOME and Rat Race in WELCOME. The diagnostic performs file checks only. Ordinary in-ROM transitions between levels, campaign unlocks, stage-scoped save/load and the ending remain open.
