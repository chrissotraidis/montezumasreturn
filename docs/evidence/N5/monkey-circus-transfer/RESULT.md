# Monkey Madness exit to Aztec Circus

Monkey Madness can open the sixth campaign location. Its results lead to Aztec Circus at FIVEJUMP. The title's load menu scrolls to later unlocked stages. Circus saves have a distinct Controller Pak note.

The full Monkey Madness route supplied 44,800 inputs from normal entry. The host produced a snapshot after the first 43,000, and the 8 MiB cartridge matched all remaining 1,800 steps through Taylor's defeat and GONER. Max finished with 18,600 points, 19 of 113 treasures and one hat.

The cartridge then selected Circus from the earned map, moved in FIVEJUMP, paused, saved and restored. After the Pak flushed, its existing 12,171-byte Monkey note compared byte for byte with the donor. The new Circus note occupied 52 pages and contained 13,298 bytes with CRC 106ed962. FIVEJUMP occupies all eight bytes of a room-name field. The transfer checker now compares that field at its stored width.

The accepted run used the sixth-stage cartridge from commit 437aa8f. Its audio audit counted 1,054,720 stereo frames, peak 20,106, zero underruns or clipping and zero mismatches in 153,600 cached samples. The four captures cover Monkey results, the Circus map, starting gameplay and the pause panel. Evidence remains private under the circus-map worktree in build/n64/campaign/sixth-earned-bounded-room. This run covers the transition from an earned Monkey note. The latest uninterrupted New Game run reaches Dragonfly.

### Historical Monkey saves on the current portable core

The host simulator reopened the 12,169-byte Monkey note (CRC `11a249b9`) that the Dragonfly transfer cartridge wrote in INAPE at 0.480000 seconds. Starting from that note, the ordinary controller fixture collected both teeth, opened the jaw, defeated Taylor and reached GONER after 45,191 inputs. Max finished with 18,600 points, 19 treasures, 40% health and one hat. The fixture shortened the wait before jumping to the second UPTRI lift to two 16 ms inputs and approached Taylor more closely. The fresh-start fixture retains its original timings.

The production snapshot writer fit all 45,192 states into 12,165–12,187 bytes per note. A second host process reopened the 12,173-byte UPTRI save at 234.916855 seconds (CRC `0b285207`) and reproduced all 30 recorded fields through the remaining 30,541 inputs. To reproduce the opening route, set `MR64_SNAPSHOT_IMPORT` to the private extracted Monkey note, use the staged platter assets, enable `MR64_START_FIRST=1`, `MR64_LEVEL_NAME=platter` and `MR64_TREASURE_ENTITIES=1`, and run `sim_feedback.py` with `fixtures.monkey_earned_opening`, a neutral recording, `--dt .016 --max-ticks 85000 --require-clear GONER`.

The historical 12,171-byte generation-43,001 note (CRC `1cb4043b`) also loaded in APE at 687.977295 seconds. Its original final 1,800 inputs reproduced all 28 historical fields, from the initial state through the exit. The 1,801 snapshots occupied 12,167–12,171 bytes each. A fresh process then reopened the mid-fight TAYCRIB note at 709.229614 seconds and reproduced all 30 current fields for the remaining 471 inputs. These two checks exercise the host simulator. The cartridge and retail-art measurements above belong to the earlier transfer build.
