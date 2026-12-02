# Timed bonus stages

The converter reads the stage clock and two authored objective strings. All nine retail bonus archives now convert, boot into the first authored room and run on ares. The timer starts with one hat and pauses with gameplay. A perfect collection, a timeout with a remaining hat, and player death have separate terminal outcomes. Standalone playable cartridges use the same gameplay implementation as the controller probes.

| Stage | Clock | Ordinary entrance test | Compared host/cartridge states |
| --- | ---: | --- | ---: |
| 1, BOUNCE | 60 s | Neutral timeout and a separate chase collecting all 20 moving gems, 20,000 points | 1,085 on the perfect run |
| 2, WHIRL | 50 s | Neutral timeout and a perfect 82-gem collection, 46,500 points | 3,127 on timeout, 2,145 on perfect collection |
| 3, TRAP | 40 s | Neutral timeout and a 58/58 collection for 33,500 points | 2,501 on timeout, 2,475 on perfect collection |
| 4, ANGLES | 65 s | Neutral timeout and perfect 107/107 collection, 60,000 points | 4,064 on timeout, 3,247 on perfect collection |
| 5, TOP | 60 s | Neutral input stomps the first block, then loses the last hat with 55.534 seconds remaining. A second route stomps every block and earns 29,000 points | 185 on death, 2,090 on perfect collection |
| 6 | 90 s | Native-timed neutral timeout and perfect 58/58 collection, 37,000 points | 3,750 on timeout, 5,279 on perfect collection |
| 7, FLIPPER | 50 s | Neutral timeout and perfect 32/32 collection, 22,000 points | 3,127 on timeout, 2,852 on perfect collection |
| 8, BA | 65 s | Native-clock neutral lava death and perfect 48/48 collection, 30,000 points | 238 on neutral death, 3,953 on perfect collection |
| 9, GEMBOX | 60 s | Neutral timeout, twelve-gem timeout and perfect 30/30 collection | 3,752 on timeout, 1,570 on perfect collection |

The Mac retail engine also collected 20/20 in Bonus 1 with 20,000 points, and recorded state 6 at 56.486 seconds. The portable chase earned the same result at 26.047 seconds. These are independent controller runs. The Bonus 5 neutral native run reached one treasure and zero hats at 4.472 seconds. The native Bonus 6 timer expired at 90 seconds with one hat. All reported host/cartridge comparisons used the same inputs on each side and checked every state.

The original engine played all 2,093 frames of the retail Bonus 5 attract recording. It stomped 29/29 blocks in TOP and BLROOM with one hat, 29,000 points and 3.025 seconds remaining. The unassisted portable replay drifted off the blocks. A controller fixture now follows the native path, keeping the recorded turns and correcting position with forward and strafe buttons. Ares reached 29/29 with 29,000 points, one hat and 3.120 seconds remaining. All 2,090 states agree with the host. The positional corrections are ordinary inputs. Reproducing the retail recording without corrections remains open. Its 200 ms startup step also exposed an unnecessary particle-step limit on levels containing zero emitters.

Bonus 5 ends quickly enough that the four two-second stereo capture windows overlap. The recorder now supplies the same incoming audio to each open window. All four captured their full 64,000 frames. Their three shared portions (21,504, 28,672 and 28,672 stereo frames) match byte for byte. The mixer reported zero clipped samples, underruns and audited mismatches.

Use `bash scripts/n64/bonus_clock.sh bonus9 build/<fresh-label>` for neutral timeout or append a native campaign.csv and `death` for the Bonus 5 death check. Use `perfect` for Bonus 1's chase or Bonus 5's block route. Private native traces, inputs, playable .n64 and .z64 files, AV and parity receipts are in the lair-cobra worktree under build/bonus-clock. Existing saves and the delivered Temple demo have separate directories.

The integrated source passed all 184 host tests. The Temple frontend probe exercised ten screens, one Pak save and two restores, with all 42 captured PNGs identical to the reviewed interface. This evidence covers direct level entry. Normal campaign unlock, entry, return, rewards, earned Pak continuation across levels and the assembled ending remain open.


## Bonus 2 perfect collection

From the ordinary WHIRL entrance, the route clears four floor rows, intercepts
the lower rotating spiral, rides the central lift, collects the upper spiral
from the narrow plank and jumps to the five-gem drop. Ares matched all 2,145
host states across 2,144 controller inputs, with zero position error. It finished
with 82/82 treasures, 46,500 points, one hat and 15.697 seconds remaining.
All 1,388,544 stereo frames passed the clipping and underrun checks.

On the native Mac reference the same steering routine followed the original
moving gems on its own clock. It reached state 6 at tick 1,533 with 82/82,
46,500 points, one hat and 12.528 seconds remaining. The original stopped
requesting gameplay input on completion. The verifier read its final campaign
row and checked the positive timer, full collection, health, lives and clean
close. This is direct bonus entry on both machines. Earning access from a
campaign level is a separate check.

To reproduce, create a fresh ignored output directory for each invocation.

```sh
bash scripts/n64/bonus_clock.sh bonus2 build/whirl-clock '' perfect
MONTE_ENTITY_ANONYMOUS_ROOM=WHIRL MR64_WHIRL_HOST_ENTITIES="$PWD/build/whirl-clock/host-entities.csv" \
  python3 scripts/verify_native_feedback.py build/native/whirl-reference \
  --route scripts/fixtures/bonus2_native.py --guest-args='-wbonus2.wpr bonus2' \
  --entity-ids PLAYER --clock-step 8 --seconds 12 --accept-perfect-bonus bonus2 --close-on-stop
```

### GEMBOX guard hits produce collectible gems

The five Bonus 9 guards each have a counter with six factory requests. The converter now retains their authored damage actions. A damaging melee blow dispatches the owning guard’s action when its health changes, including after a deferred reaction. The existing counter and factory create the gem, which Max collects by contact. An unchanged neutral route still times out. The previous ordinary melee probe dealt damage without producing any gems.

The portable fixed-clock route punched the lower guards, collected twelve of thirty gems for 12,000 points and kept its hat until timeout. Gopher64 v1.2.2 matched all 3,752 host states with zero position error. The cartridge submitted 2,281,472 stereo frames with zero clipping, underruns and audited cache mismatches. An independent headless native Mac run collected ten gems for 10,000 points at tick 1,090. It closed normally at that checkpoint with 29.85 seconds left. The upper guards and a full thirty-gem completion remain open.

The private receipts are under `build/gembox/cart-production` and `build/native/gembox-ten-repeat` in the bonus-damage-actions worktree. Run `bash scripts/n64/bonus_clock.sh bonus9 build/gembox-check '' gems` for the corresponding ares check. The new Bonus 9 event bindings change that stage’s asset signature. This slice was tested on a separately built cartridge.

### Perfect GEMBOX and the assembled campaign

The fixed-clock controller cleared all five guards and collected all thirty gems in 1,569 inputs. It used the central launch pad to reach the upper three guards, then collected the remaining drops. The Gopher64 cartridge finished with 30,000 points, one hat, no deaths, 0.30 health and 34.898 seconds remaining. All 1,570 reported states matched the host with zero position error. The audio audit covered 1,029,120 stereo frames with zero clipping, underruns or cache mismatches. Reproduce the controller and corresponding ares test with `bash scripts/n64/bonus_clock.sh bonus9 build/perfect-gembox '' perfect`. The separate original-engine named-gem run collected 12/30 within its timer.

The private production folder `build/n64/review/campaign-gembox-20261129` contains the improved nine-stage, nine-bonus campaign in both byte orders. Independent builds reproduced 53,526,528 bytes. SHA-256 is `dd46e345f83d7a41734b68c93aae57b93913512657e0a20e4f82e59e559cfa9d` for .n64 and `ff2f496366d2a7be4a7de0f9f2d3b09804a1e6879c1ad83e2f385ff930d3c9b2` for .z64. The exact cartridge saved through Pause and loaded from the title selector in a new Gopher64 process. Both reported 12,812 bytes, generation 1, CRC 9330c407 and Temple clock 1.728001. The GEMBOX parity run used the diagnostic cartridge. The unattended production save/restore used a fresh Pak.

## Bonus 8 roller contacts and lava

The normal ice ramp and both rotating drums now use the authored Bonus 8 contact materials and pickup centers. The old cartridge put the 48 centers on eight shared points along the axes. A full census of the nine defaults and nine bonuses found 48 collectible body offsets in this bonus and none in the other 17 datasets. The converter preserves the fixed path angle and compensates the pickup model scale so the native orbit radii remain 2.9 and 7. Rendering and contact use the same body frame. The lethal landing maps LAVA1 to DEADLY at 100 health units per second. The prior shared mapping let the player stand on it until timeout.

In the original native Mac build, a neutral entry slid down the ramp and lost its single hat on the lava at 5.728009 stage seconds. A cartridge replay using the original step durations also slid and lost its hat on the same landing after 237 inputs (5.730674 seconds on its clock). Horizontal landing positions differed by about 2.9 units. The 48 corresponding pickups matched at all 236 sampled playing ticks, giving 11,328 positions within 0.000452 world units. The final death update had a larger maximum difference of 0.03311. The checker associates the initial positions once and follows stable object identities.

A second Gopher64 cartridge used ordinary pad inputs to jump from the approach, collect eleven rotating pearls for 5,500 points and lose one hat on the lava with 19.257795 seconds remaining. All 2,860 states matched the host exactly. The mixer submitted 1,470,976 stereo frames with zero clipping, underruns or cache mismatches. This verifies an earned collection and a loss. A perfect 48/48 run and a matching native collection remain open.

Reproduce the collection with `bash scripts/n64/bonus_clock.sh bonus8 NEW_PRIVATE_DIRECTORY '' pearls`. For a native-clock neutral loss, supply the original campaign.csv as the third argument and death as the fourth. Use `n64/tools/check_roller_centers.py` with the native entity trace, portable entity trace and native campaign trace for the geometry comparison. The private receipts are under `build/rollers/` in the bonus-damage-actions worktree.

Two fresh complete campaign builds reproduced both byte orders. Across all 18 staged datasets only the Bonus 8 actors, objects, gameplay and save identifier changed. The previous review still opens old Bonus 8 notes. The new cartridge preserves all seventeen other stage identifiers. The cartridge audit opened all eighteen datasets and reached its successful guest completion marker.

The private production review is in `build/n64/review/campaign-rollers-20261129/`. Its .n64 SHA-256 is `9a4caeb5031b766039bd4bd4cc564104d06ffa7c2a128ec03f6b8119b01d5560`. A second Gopher64 process restored the exact production cartridge’s new 12,812-byte Temple Pak note (CRC 2bd0cb82).

### FLIPPER spiral and central shaft

From the ordinary Bonus 7 entrance, the controller dropped through the central pearls, rode the twelve flippers to collect the outer gems, then used the final launch to return for the last pearl. Gopher64 and ares each finished with 32/32 treasures, 22,000 points, one hat, zero deaths and 4.384706 seconds remaining. Both matched every one of the host’s 2,852 reported positions exactly. The stereo audits covered 1,466,880 frames on Gopher64 and 1,467,392 on ares with zero clipping, underruns or cache mismatches.

The separate native Mac reference collected five of the 32 treasures for 5,000 points. Its initial descent missed the central column. The perfect route is verified on the portable host and both emulators. Reproduce it with `bash scripts/n64/bonus_clock.sh bonus7 NEW_PRIVATE_DIRECTORY '' perfect`. The private emulator receipts are under `build/flipper/perfect-cart` in the bonus-damage-actions worktree.

## Angled shelves and lower pearl groups

In Bonus 4 the controller crossed the angled shelves and the narrow bridge, rode the center shaft, collected the roof rings and dropped back down for the final gems. It collected 107/107 for 60,000 points with 13.065681 seconds left. The separate native Mac retail run collected 95/107 for 50,000 points.

In Bonus 6 the controller crossed the upper lanes, steered through the chute and collected the five lower pearl groups in BONUS5. It collected 58/58 for 37,000 points with 5.555591 seconds left. The separate native Mac run entered BONUS5 and collected 39/58 for 24,500 points.

Both perfect runs finished with one hat and zero deaths. In each emulator every recorded position matched the portable host exactly. The stereo counters recorded zero underruns and clipping. Reproduce each route using `bash scripts/n64/bonus_clock.sh bonus4 NEW_PRIVATE_DIRECTORY '' perfect` or substitute `bonus6` and a separate output directory.

## Both trapezes and the TRAP finish

The original Mac retail engine and Gopher64 v1.2.2 both collected all 58 treasures in Bonus 3 for 33,500 points, one hat and zero deaths. From the normal entrance the route collected the first vertical column, caught the eastbound trapeze, swept the lower platform and jumped onto the returning bar. Two successive bouncers reached the roof slope. The controller then crossed the upper bridge and rode the angled bouncer back to the last three gems. Both implementations ran the same feedback controller on their own clocks.

Gopher64 matched every one of the portable host’s 2,475 states, finished at 39.584049 seconds and had 0.415982 seconds left. Its 1,273,856 stereo frames had zero clipping, underruns or audited cache mismatches. The original reached its perfect state at tick 2,576, with 1.032434 seconds left. A second native run reproduced the result using the checked-in adapter. Its initial pairing checks 58 distinct object identities before following the original live objects. WHIRL uses the same position matcher.

Run `bash scripts/n64/bonus_clock.sh bonus3 NEW_PRIVATE_DIRECTORY '' perfect` for the cartridge and host. For the original direct entry, set `MR64_TRAP_HOST_ENTITIES` to that directory’s host-entities.csv, `MONTE_ENTITY_ANONYMOUS_ROOM=TRAP` and `MONTE_ENTITY_OBJECT_AUDIT=1`. Run `scripts/verify_native_feedback.py NEW_PRIVATE_NATIVE_DIRECTORY --route scripts/fixtures/bonus3_native.py --guest-args='-wbonus3.wpr bonus3' --entity-ids PLAYER --clock-step 5 --seconds 70 --accept-perfect-bonus bonus3 --close-on-stop`. The private Gopher64 receipts are in the bonus-damage-actions worktree at `build/trap-shared/cart/`.

Gopher64 also replayed the earlier ares-perfect BOUNCE, WHIRL and TOP cartridges from ordinary entry. All 1,085, 2,145 and 2,090 positions matched their respective host traces. Each met its exact score, treasure count and stereo checks. Those receipts are under `build/trap-shared/other-emulator/`.

## Bonus 8 crossing of both drums

The ordinary controller now follows the rotating lower pearls across both drums. It measures the angular velocity of each active pearl, aims for the next reachable crossing and changes the jump cadence on the far drum. Gopher64 collected 31 of 48 for 15,500 points. The 65-second clock expired with one hat and zero deaths. All 4,064 host and cartridge states agreed with zero position error. The mixer submitted 2,087,424 stereo frames without clipping, underruns or a mismatch in the 30,720 audited samples. Perfect collection remains open.

The original Mac engine independently followed the same approach to the first three pearls and stopped at tick 689 with 1,500 points and one hat, 10.375032 seconds into BA. The native adapter associates all 48 starting positions with stable identities before running the controller. This original check covers the opening approach. The 31-pearl crossing was verified in Gopher64.

Run `bash scripts/n64/bonus_clock.sh bonus8 build/roller-crossing '' drums` for the cartridge workflow. For a native comparison, set `MR64_ROLLER_HOST_ENTITIES` to its host-entities.csv, `MONTE_ENTITY_ANONYMOUS_ROOM=BA` and `MONTE_ENTITY_OBJECT_AUDIT=1`. Run `scripts/verify_native_feedback.py NEW_PRIVATE_NATIVE_DIRECTORY --route scripts/fixtures/bonus8_native.py --guest-args='-wbonus8.wpr bonus8' --entity-ids PLAYER --clock-step 5 --seconds 55 --close-on-stop`. The Gopher64 and native receipts are under `build/angles/far-drum-route-cart/` and `build/native/roller-three-confirmed/` in the bonus-damage-actions worktree.

## Exterior gems on the rotating drums

Inside Bonus 8, the ordinary controls first intercept 28 pearls. Steering up the outside of the far drum then collects five 1,000-point gems. Gopher64 v1.2.2 reached the 65-second timeout with 33/48, 19,000 points, one hat and zero deaths. All 4,064 cartridge states matched the independent host trace with zero position error. The mixer produced 2,087,424 stereo frames with peak 9,805, zero clipped samples and zero underruns. The recording's SHA-256 is `54badba26e81dc3c5bac8b86f4af50cecfbcc40cc82718ccd1f59012b42e69d7`.

The original Mac engine independently demonstrated the outside ride on the first drum. After three interior pearls, ordinary controls carried Max to all six exterior gems. The original reported 9/48, 7,500 points and the starting hat at 25.780 seconds. The two drums rotate in opposite directions. Perfect Bonus 8 remains open.

Run `bash scripts/n64/bonus_clock.sh bonus8 NEW_PRIVATE_DIRECTORY '' rim` for the new cartridge route. For the Mac reference, use the environment and arguments from the two-drum section above with `--route scripts/fixtures/bonus8_native_outer.py`. The native reference and portable runs use separate writable directories.

## All twelve Bonus 8 exterior gems

Gopher64 earned nine interior pearls before climbing the near roller. It collected the six exterior gems there by 35.552 seconds, crossed to the other drum and collected its sixth exterior gem at 52.319 seconds. Max dropped back inside for six more pearls. At timeout he had 30/48 treasures, 21,000 points, one hat and zero deaths. The route earned 18 interior pearls at 500 points each and all twelve outside gems at 1,000 each. All 4,064 host and cartridge states matched with zero position error. The mixer delivered 2,087,424 stereo frames without clipping or underruns.

The headless original Mac engine independently collected the same two rings, starting with three interior pearls and picking up two more in the crossing. It had all six near gems by 25.780 seconds and all six far gems by 41.974 seconds in BA. Its score was 14,500 for 17/48 with the original hat. This direct entry leaves the owner's Mac playtest deferred.

Use `bash scripts/n64/bonus_clock.sh bonus8 NEW_PRIVATE_DIRECTORY '' perimeter` for the cartridge route. Use the native setup above with `--route scripts/fixtures/bonus8_native_both_rims.py` and a fresh output directory for the original-engine comparison. The bonus-outer-gems worktree holds the private cartridge run under `build/inside/both-cart` and native run under `build/native/both-rims-confirm`. The separate 33/48 route still has the highest verified collection count. A perfect Bonus 8 run remains open.

## Perfect collections in all nine bonuses

The last missing route started in BA, collected all 36 interior pearls and all twelve exterior gems, and finished with 48/48, 30,000 points, one hat and zero deaths. The controller predicts when each rotating pearl will enter jumping reach. It cleared the interiors by 32.305 seconds, ran the far rim and crossed back for the near rim. Gopher64 and ares both finished with 1.769794 seconds left. Each matched all 3,953 host states with zero position error. Independent builds reproduced the controller recording and host trace byte for byte.

| Stock emulator | Bonus 8 stereo frames | Clipped samples | Underruns | Audited mismatches |
| --- | ---: | ---: | ---: | ---: |
| Gopher64 | 2,030,592 | 0 | 0 | 0 |
| ares | 2,031,104 | 0 | 0 | 0 |

Run `bash scripts/n64/bonus_clock.sh bonus8 NEW_PRIVATE_DIRECTORY '' perfect`. Private receipts are in the bonus-outer-gems worktree under `build/inside/perfect-cart` and `build/inside/ares-perfect`. The original Mac engine independently collected 17/48 on the exterior route above. On its own clock the new controller collected one pearl before falling into lava.

Ares also completed TRAP with 58/58 and 0.416 seconds left and GEMBOX with 30/30 and 34.898 seconds left. It matched all 2,475 and 1,570 host states and passed audio checks on 1,273,856 and 1,054,208 stereo frames. These checks complete ordinary-entrance perfect routes for all nine bonus cartridges in both emulators. Normal campaign unlock and return have separate evidence for each stage.

### Bonus routes after the landing-damage update

All nine ordinary bonus entrance recordings reached perfect completion (state 6) on the updated GP02 assets in the host simulator. Every campaign field present in the earlier host trace matched at every row, including health, room, position, time, treasure and score. The checks ran against the assembled campaign’s bonus directories. The prior emulator receipts above use the earlier converted assets.

| Bonus | Treasures | Score | Host states matched |
| --- | ---: | ---: | ---: |
| 1 | 20 | 20,000 | 1,085 |
| 2 | 82 | 46,500 | 2,132 |
| 3 | 58 | 33,500 | 2,475 |
| 4 | 107 | 60,000 | 3,247 |
| 5 | 29 | 29,000 | 2,090 |
| 6 | 58 | 37,000 | 5,279 |
| 7 | 32 | 22,000 | 2,852 |
| 8 | 48 | 30,000 | 3,953 |
| 9 | 30 | 30,000 | 1,570 |

The nine perfect-result ares replays each started the expected retail music track once at the requested full volume. The assembled cartridge build also checked all 13 bonus rooms against their retail music commands. See [bonus music and alternate boss starts](../../../N64_AUDIO.md#bonus-music-and-alternate-boss-starts).

### Perfect-route audio and frame pacing

The retained direct-entry ares runs presented every submitted framebuffer. Six routes averaged at least 30 completed frames per second. WHIRL, ANGLES and GEMBOX missed that target. These measurements belong to the cartridge builds used for the original perfect routes. They establish baselines for checking later renderer changes.

| Bonus | Presented frames | Average fps | Peak memory footprint (bytes) |
| --- | ---: | ---: | ---: |
| 1 | 814 | 31.25 | 3,405,824 |
| 2 | 1,073 | 24.86 | 3,684,352 |
| 3 | 1,238 | 31.27 | 3,663,872 |
| 4 | 1,624 | 26.88 | 3,880,960 |
| 5 | 1,777 | 31.24 | 3,602,432 |
| 6 | 2,641 | 31.27 | 3,831,808 |
| 7 | 1,426 | 31.26 | 3,618,816 |
| 8 | 1,977 | 31.26 | 3,627,008 |
| 9 | 785 | 23.98 | 3,770,368 |

The mixer submitted 14,533,632 stereo frames across the nine runs, with zero reported clips or underruns. The cached PCM matched the audio interface buffer in all 30,720 channel samples audited per run. Re-extracting the four capture windows per stage yielded 36 non-silent stereo excerpts of 64,000 frames each. Comparing the mixed gameplay openings to isolated music renders did not pass the project's music-only waveform gate. The captured audio establishes delivery and level, while musical fidelity during gameplay remains a separate listening and comparison task.

For a current GEMBOX comparison, the rebuilt host replay matched all 1,570 reference states, including the 30/30 finish, with zero position error. Current cartridge timing still needs a fresh measurement.

### Slow windows within the perfect routes

The 1,000-input progress records expose a fourth stage with a local slowdown. TOP averaged 31.24 fps overall but submitted only 29.47 fps over the first 1,000 inputs. WHIRL fell below 30 in all three measured intervals (lowest 23.70 fps), ANGLES in all four (25.85), and GEMBOX in both (22.51). Every submitted frame finished by each route's final fence. These historical builds counted submissions at intermediate boundaries. Current perfect-route builds also record completed frames at those boundaries.

In the historical GEMBOX profile, room lighting missed its cache on all 785 draws. Shading the 146 packed vertex pairs took 6.20 seconds of the 32.73-second run. The draw section peaked at 59.18 ms at input 392. The pipeline completion fence peaked at 24.53 ms at input 412. Section durations can overlap. WHIRL and ANGLES likewise recorded zero full room-light cache hits.

A fresh perfect route from the bonus clock script writes its measurements to the private output directory as `pacing.json`. To require the 8 MiB peak-memory budget and at least 30 completed fps over the route and each measured interval, run `python3 n64/tools/bonus_route_pacing.py OUT/ares/log.txt OUT/rom.csv --require-budget`.

### Bonus clears and cold loads with first-person controls

The portable host replayed all nine bonus stages from the integrated campaign's staged level files with first-person controls enabled. Each reached the perfect-results screen with every treasure and at least one hat. A second host process restored a fresh save halfway through each of the first eight routes and reproduced every subsequent gameplay row through results.

In GEMBOX the old control script tried to kick while looking down. It died with six gems. The revised script raises the view with the ordinary look-up control before resuming the kick. Two independently recorded clears produced identical controller recordings and gameplay traces. Each collected all 30 gems in 1,581 inputs (25.296 seconds of stage time), with 30,000 points, 0.30 health and one hat. Four separate cold loads reproduced the remaining trace exactly, including a save on either side of a three-gem pickup. These checks exercise the host simulation and portable save format. Cartridge timing and physical controls require their own runs.

### First-person player assets in standalone bonus cartridges

On virtual Android the standalone GEMBOX diagnostic stopped on its first draw. The captured CPU assertion identified the missing file as `rom:/player/objects.bin`. The standalone bonus builder now stages the shared first-person model, clips, lighting, texture table and seven sprites when first-person controls are enabled. Both the interactive and replay ROMs built by the command below contained all eleven files at the paths used by the renderer. Each file extracted from each ROM matched the staged source byte for byte. The host collected 30/30 gems for 30,000 points in 1,581 inputs. A fresh cartridge gameplay check is pending.

```sh
MR64_PLAYER_OPENING=1 MR64_ROOM_LIGHTING=flat bash scripts/n64/bonus_clock.sh bonus9 build/first-person-bonus9 '' perfect
```
