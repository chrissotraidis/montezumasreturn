# Lair results, Dragonfly entry and Controller Pak

The assembled cartridge opens Dragonfly Dungeon from the earned Lair results. It retires the previous stage before initializing WENTER. The fourth selection uses the original LVICON3 emblem, including the pause portrait. Load Game offers Dragonfly on a cold boot. Dragonfly writes its own DRAGONFLY.A and DRAGONFLY.B notes.

The reference fixture starts Lair in ASTARTT and reproduces the 38,092-input route on the host. It exports the earned pre-boss note after 37,000 inputs, then continues through UNDONE. The original snapshot at that point was 14,368 bytes, exceeding the 14,336-byte limit for one of the two generations. Packing the 143 pickup flags gives 14,243 bytes, or 56 Pak pages. Existing records that fit keep their previous bytes. The host restarts and restores before writing the private fixture. Padding checks reject a malformed bitmap even when its CRC is valid.

The first 8 MiB ares transfer loaded that note from the title, matched every one of the 1,092 remaining Lair states, earned the 5,000-point boss award and finished with 19,200 points, 17 treasures and three hats. The original Dragonfly emblem and portrait matched the converted reference art. Ordinary movement, pause and resume worked in WENTER. All 834,560 stereo frames were free of clipping and underruns, and the entire copied Pak matched the seed after the emulator flushed it.

Adding a real Dragonfly save to the same cartridge test exposed an oversized record at 0.48 stage seconds. With 542 event objects, the earlier host snapshot measured 15,850 bytes at the opening. Feature bit 4096 packs the enabled, inside and nonzero-counter flags and preserves the full 32-bit signed value of every nonzero counter. The writer uses this extension when earlier layouts exceed the note limit and the packed layout fits. A current-main Dragonfly host restore reproduced 13,608 bytes at two opening checkpoints. Host tests cover negative and maximum positive counters, reserved flags, rollback after failed validation, and legacy layouts.

To prepare and run the transfer on a fresh fixture, pass a staged campaign build and the full normal Lair recording to `scripts/n64/lair_dragonfly_transfer.sh`. The optional final argument selects `prepare` or `run`. Each run copies the seed to a new isolated save directory. The production campaign image contains the stage assets and movie. Diagnostic recordings stay in the separate gate ROM.

The integrated cartridge loaded LAVALORD.A generation 37001 (CRC f9b1c496), then wrote DRAGONFLY.A generation 1 (54 pages, CRC edbc712f). After movement and the Load confirmation, the guest restored that same generation and CRC. Extraction from the flushed 32 KiB Pak recovered the 13,608-byte Dragonfly note and the byte-identical 14,243-byte Lair note. The rebuilt cartridge matched all 1,092 Lair samples and four reference art checks. All 875,008 stereo frames passed with zero clips and underruns. The cache audit matched 153,600 samples.

### Cold upgrade of the earned Lavalord note

The current portable simulator loaded a copy of the earlier ares LAVALORD.A
note at 736.880615 seconds in HBOSS. Its 14,243 bytes had CRC `f9b1c496`.
The original 1,092 remaining controller inputs reached UNDONE with 19,200
points, 17 treasures, three hats and 0.9104 health. All 28 fields present
in the historical trace matched on all 1,093 rows, including the loaded
state.

At the 5,000-point boss award, the current writer exported a 14,312-byte
note with CRC `e8cad7dc`. A new simulator process loaded that note at
741.693970 seconds and reproduced all 30 current trace fields through the
791 remaining inputs. Measuring the production snapshot writer at each
of the 1,093 states gave 14,215–14,322 bytes, within the 14,336-byte
two-generation limit. This measures the rebuilt core using the production
Lair assets. Android title-menu restore of the historical note is queued.
