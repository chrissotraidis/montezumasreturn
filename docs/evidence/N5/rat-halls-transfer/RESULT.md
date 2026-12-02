# Rat Race exit to normal-entry Halls

A 27,131-input host route reached RATEND through normal Rat Race gameplay. A disposable Pak note from RBOSS preserved progress after input 24,832 with 11,800 points, thirteen treasures and two hats. The assembled 8 MiB ares cartridge loaded that note, consumed the remaining 2,299 ordinary inputs and matched each host state. It reached RATEND with 16,800 points and retained the thirteen treasures and two hats.

The ordinary results menu opened the ninth map location. Selecting Halls entered DROPIN with three hats. Turning changed Max’s heading, Pause opened, and the cartridge saved and restored the new Halls note. After shutdown the disposable Pak held the intact 13,316-byte Rat note (CRC `375a0bc0`) and the 13,858-byte Halls note (CRC `e34dc51f`). During the transfer 2,383,872 stereo frames had zero underruns, clipped samples or audited cache mismatches.

A Rat guard turning out of view now updates its root orientation without advancing its hidden animation. The save writer can also pack body flags and ternary control directions into two bytes per body when the older encodings would exceed the two-generation budget. An uncompressed boss note had required 17,672 bytes. Existing encodings retain their readers. Real pre-save and post-restore states were checked on the host before the cartridge test.

Two separate full conversions and links produced identical nine-stage production images in both byte orders. The big-endian playable SHA-256 is `f554aff958c42e669526ef279554ed9a379fcfff75fe3b005b62d5596be86961`. Both images contained the byte-identical ending video and audio. This transfer starts from earned Rat progress and ends at the Halls opening. The complete normal Halls exit, integrated finale and physical playtests have separate milestones.

Private receipts and the four captured screens are under `build/n64/campaign/ninth-scoped-04/run.iUgfY5` in the halls-campaign-entry worktree. Reproduce by passing the assembled campaign directory, the ordinary Rat recording, a fresh label, `all` and `rat` to `scripts/n64/lair_dragonfly_transfer.sh`.

## Late-stage entries and cartridge contents

Circus reached ENDIT with 18,500 points after the cartridge replayed 3,548 ordinary inputs from the earned KGROOM save. Selecting Spikes on the map entered INCOME. The cartridge accepted movement, pause, save and restore. The Circus note contained 13,306 bytes (CRC `21a145a9`) and the new Spikes note contained 14,011 bytes (CRC `23aa5aa3`). The stereo audit counted 2,155,520 frames with zero underruns, clipped samples or cached-sample mismatches.

Spikes reached T2DOWN with 16,500 points after 2,000 inputs from its earned note. The earlier cartridge could enter Rat Race but failed to save there. With packed body flags the same route reached WELCOME, saved and restored the 13,000-byte Rat note (CRC `92c44016`). The original 14,125-byte Spikes note remained intact (CRC `a8a933aa`). The stereo audit counted 1,556,992 frames with zero underruns, clipped samples or cached-sample mismatches. Each transfer captured the source results, next map selection, destination gameplay and Pause.

The assembled 8 MiB asset-test cartridge opened the nine default datasets and nine bonuses from its linked filesystem. Their manifests report 344 rooms, 731 textures, 90 music entries and 859 effect entries in total. All eighteen save fingerprints are distinct. The audit runs independently of the playable cartridge transitions.

Raw logs, screenshots and disposable notes remain in the late-campaign-maps worktree at `build/n64/campaign/circus-spikes-01/run.7hzrtm` and the halls-campaign-entry worktree at `build/n64/campaign/spikes-rat-packed/run.RMuW1f`. The latter worktree also holds `build/n64/campaign-assets/nine-stage-packed-b/asset-audit`.

### Cold campaign map progress

An assembled save now carries the furthest unlocked map stage, the bonus-access bits and the map score when there is progress to record. The extension adds seven bytes and uses a snapshot feature bit. Earlier notes still load, and a standalone Temple save or an empty campaign map keeps its original layout. A malformed later-stage bonus mask is rejected before applying the snapshot. All 205 host tests passed.

A two-process Gopher64 v1.2.2 test started with a disposable blank Pak. A synthetic 84/84 Temple result supplied initial eligibility. Ordinary results and map controls entered Cat Caves, and Pause saved the Cat note. The next process chose Cat from the ordinary title Load Game selector. It restored 0.112000 stage seconds, Cat unlocked, Temple bonus access and the exact 16,500-point map score. Both processes reported 13,007 bytes, generation 1 and CRC `d087381d`. The synthetic setup tests persistence independently of collecting all 84 treasures in live Temple.

For the cartridge regression, build `n5_campaign_map_pak.z64` against assembled campaign staging and run it twice with a fresh shared Pak. The first run must report saving Cat with Temple progress, and the second must report cold restoration. Private Gopher64 logs are under `build/check/gopher` in the campaign-map-pak worktree.

### Map progress in the private campaign preview

The private review at `build/n64/review/campaign-nine-stage-20261129` includes both production byte orders and a revised play guide. Two independent builds reproduced the 53,526,528-byte cartridges. SHA-256 is `b9ce5b5cd5e7e0152684e074e6ff075a25fcdbf88c9607de4bfa1332b67a16a0` for .n64 and `49252b08d13c04a3b173a3db7ab844d6302bc7b0a4c4fc29e4dce1a26aeb7396` for .z64. Gopher64 v1.2.2 cold-loaded the exact production cartridge's 12,812-byte Temple note, generation 1, CRC e0e0d562, in a separate process after the Pak had flushed to disk. The stage selector and ordinary Pause save supplied the note. The separate cold-map diagnostic verifies retained Cat access, the Temple bonus and a score of 16,500.

### Historical saves on the current portable core

The Circus opening note earned on the Monkey Madness map loaded in FIVEJUMP at 0.480000 seconds. Max had already turned while the cartridge was running. The fresh-start input sequence missed the north pads. The earned-opening fixture turns left for twelve inputs and lets Max settle before starting the retail pad sequence. It then plays the normal launcher gates, defeats King George and reaches ENDIT. The game clock runs throughout.

From the 13,298-byte note (CRC `106ed962`), 43,050 ordinary inputs earned 21,500 points, 21 treasures and one hat with 80% health. All 43,051 states fit the Pak budget. The snapshot writer produced 13,298–13,394 bytes per state. A fresh process reopened the 13,308-byte launcher-room note in BASHOOT2 at 300.005188 seconds (CRC `f35aaa4d`) and reproduced all 30 recorded fields through the remaining 24,331 inputs. To repeat the run, use the extracted Circus opening note in `MR64_SNAPSHOT_IMPORT`, stage `flingy`, and the `fixtures.aztec_earned_opening` feedback fixture with a neutral recording, a 0.016-second step and `--max-ticks 85000 --require-clear ENDIT`.

Three late-stage Controller Pak notes from the earlier cartridge transfers also reached their original exits on the current host simulator. Each unmodified recording matched all 28 historical fields on the initial row and every following row.

| Stage | Generation | Note CRC | Remaining inputs | Exit | Score |
| --- | ---: | --- | ---: | --- | ---: |
| Aztec Circus | 36,671 | `21a145a9` | 3,548 | ENDIT | 18,500 |
| Spikes ’n’ Skulls | 32,836 | `a8a933aa` | 2,000 | T2DOWN | 16,500 |
| Rat Race | 24,833 | `375a0bc0` | 2,299 | RATEND | 16,800 |

Run `n64/tools/check_legacy_campaign_tail.py` with the current host simulator, staged level directory, extracted note, complete original controller recording, historical host CSV, generation and expected exit room. It verifies the loaded note generation and size, compares every historical field and requires the final state to be a stage clear. The same check reproduced the Monkey boss finish and detected the known divergence in the earlier Dragonfly recording at tick 43,025. These are host results. The cartridge and capture results above describe the earlier builds.

### Opening saves for Spikes, Rat Race and Halls

Three generation-one notes from the cartridge transfer runs reopened 0.480000 seconds into the next level. In each note the player had turned right while the fresh-start recording had remained neutral. Twelve left-turn inputs and seven neutral inputs brought the two headings back together. From input 19 to the exit all 29 gameplay fields matched the current fresh-start route on every row. The first 19 rows differed only in heading. The checker also verified the 30-tick offset between the saved generation counter and the fresh-start trace.

| Saved opening | Inputs to clear | Exit and score | Snapshot size across the entire route | Fresh-process continuation |
| --- | ---: | --- | --- | --- |
| Spikes, CRC `23aa5aa3` | 47,540 | T2DOWN, 19,500 | 14,011–14,191 bytes | SKBROOM at 727.434265 seconds, 2,092 remaining inputs |
| Rat Race, CRC `92c44016` | 35,387 | RATEND, 17,300 | 12,996–13,622 bytes | RBOSS at 520.731873 seconds, 2,865 remaining inputs |
| Halls, CRC `e34dc51f` | 34,812 | WSTART, 32,000 | 13,846–14,054 bytes | RING at 331.379944 seconds, 14,131 remaining inputs |

All 117,742 states fit the 14,336-byte budget. The fresh processes reproduced all 30 trace fields to each exit from new notes of 14,125 bytes (Spikes), 13,312 bytes (Rat Race) and 13,942 bytes (Halls). Repeat with the host checker above, the assembled build’s full normal-stage recording and fresh-start CSV, generation 1 and `--opening-turn`. The checker requires a neutral opening in the supplied recording and verifies the expected saved heading before comparing the routes.

### Spikes save generations in HOWEST and ENDOR

The current host build with player animation enabled earned two 14,125-byte Spikes notes on the ordinary 47,570-input route. The production Pak and snapshot code ran against file-backed test media. The first save was in HOWEST at 523.898132 seconds and the second in ENDOR at 527.895935 seconds. The source notes and an unrelated note were preserved while the checks operated on copies.

A new process selected the ENDOR generation and reproduced all 30 gameplay fields across the remaining 14,571 states. With one byte changed in a copy of the newer note, another new process selected HOWEST and matched all 14,821 remaining states. Both matched the uninterrupted player pose sequence and finished in T2DOWN with 19,500 points, 23 treasures and two hats. The route reference for this build is the recovery-enabled Spikes trace. The earlier cartridge route earns 17,500 points and 21 treasures on the same controller inputs.

Each note occupied 56 of the Pak's 123 data pages. Two separately constructed 32 KiB Pak images passed the SDK filesystem integrity check, including the image with a damaged game payload and an intact directory. Loading these images through the assembled cartridge on virtual Android is queued separately from the host checks.
