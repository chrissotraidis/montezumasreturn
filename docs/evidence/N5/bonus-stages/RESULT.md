# Timed bonus stages

The converter reads the stage clock and two authored objective strings. All nine retail bonus archives now convert, boot into the first authored room and run on ares. The timer starts with one hat and pauses with gameplay. A perfect collection, a timeout with a remaining hat, and player death have separate terminal outcomes. Standalone playable cartridges use the same gameplay implementation as the controller probes.

| Stage | Clock | Ordinary entrance test | Compared host/cartridge states |
| --- | ---: | --- | ---: |
| 1, BOUNCE | 60 s | Neutral timeout and a separate chase collecting all 20 moving gems, 20,000 points | 1,085 on the perfect run |
| 2, WHIRL | 50 s | Neutral timeout | 3,127 |
| 3, TRAP | 40 s | Neutral timeout | 2,501 |
| 4, ANGLES | 65 s | Neutral timeout | 4,064 |
| 5, TOP | 60 s | Neutral input stomps the first block, then loses the last hat with 55.534 seconds remaining. A second route stomps every block and earns 29,000 points | 185 on death, 2,090 on perfect collection |
| 6 | 90 s | Native-timed neutral timeout | 3,750 |
| 7, FLIPPER | 50 s | Neutral timeout | 3,127 |
| 8, BA | 65 s | Neutral timeout | 4,064 |
| 9, GEMBOX | 60 s | Neutral timeout with 0/30 and one hat | 3,752 |

The Mac retail engine also collected 20/20 in Bonus 1 with 20,000 points, and recorded state 6 at 56.486 seconds. The portable chase earned the same result at 26.047 seconds. These are independent controller runs. The Bonus 5 neutral native run reached one treasure and zero hats at 4.472 seconds. The native Bonus 6 timer expired at 90 seconds with one hat. All reported host/cartridge comparisons used the same inputs on each side and checked every state.

The original engine played all 2,093 frames of the retail Bonus 5 attract recording. It stomped 29/29 blocks in TOP and BLROOM with one hat, 29,000 points and 3.025 seconds remaining. The unassisted portable replay drifted off the blocks. A controller fixture now follows the native path, keeping the recorded turns and correcting position with forward and strafe buttons. Ares reached 29/29 with 29,000 points, one hat and 3.120 seconds remaining. All 2,090 states agree with the host. The positional corrections are ordinary inputs. Reproducing the retail recording without corrections remains open. Its 200 ms startup step also exposed an unnecessary particle-step limit on levels containing zero emitters.

Bonus 5 ends quickly enough that the four two-second stereo capture windows overlap. The recorder now supplies the same incoming audio to each open window. All four captured their full 64,000 frames. Their three shared portions (21,504, 28,672 and 28,672 stereo frames) match byte for byte. The mixer reported zero clipped samples, underruns and audited mismatches.

Use `bash scripts/n64/bonus_clock.sh bonus9 build/<fresh-label>` for neutral timeout or append a native campaign.csv and `death` for the Bonus 5 death check. Use `perfect` for Bonus 1's chase or Bonus 5's block route. Private native traces, inputs, playable .n64 and .z64 files, AV and parity receipts are in the lair-cobra worktree under build/bonus-clock. Existing saves and the delivered Temple demo have separate directories.

The integrated source passed all 184 host tests. The Temple frontend probe exercised ten screens, one Pak save and two restores, with all 42 captured PNGs identical to the reviewed interface. This evidence covers direct level entry. Normal campaign unlock, entry, return, rewards, earned Pak continuation across levels and the assembled ending remain open.
