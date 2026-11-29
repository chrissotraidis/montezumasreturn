# Returning from an earned-map bonus

On the assembled N64 frontend, collecting every treasure in an ordinary stage makes its bonus available from the results and from that stage's map icon. A restricted stage cannot enter the round. The frontend keeps the owning stage and earned map score while the timed round is active. Retry starts a fresh bonus timer. Declining retry returns to the owner's map. Each bonus has a separate Controller Pak name.

An 8 MiB ares test supplied a synthetic perfect Temple result (84/84) to the ordinary results function. Controller input then opened the earned map, selected Temple's bonus, entered BOUNCE and let its real 60-second timer expire. Retry restored one hat and a full timer. The second timeout returned to Temple's map, where ordinary input selected Cat Caves and entered SEEYA with three hats. The run ended after 3,786 presented frames. It verifies bonus routing and two complete real timer runs. Earning that 84/84 through ordinary Temple collection is still open.

Separately, ordinary inputs on the native Mac reference and portable core collected CANNY's hidden opening gem and returned to the shaft. Both entered NGCAVE with 1/84 treasure, full health, three hats and 1,000 points. Private reference data and recordings are in the earned-bonus-map worktree under build/native/canyon-gem and build/bonus/canyon-return.

The earlier nine direct bonus runs and the three perfect cartridge routes (BOUNCE, WHIRL and TOP) are documented in [bonus stages](../bonus-stages/RESULT.md). Physical console checks remain pending.

## Dragonfly bonus earned from New Game

Gopher64 started with an empty private profile and followed the ordinary controller route from Temple through Cat Caves, Lair and Dragonfly. The 59,093 Dragonfly inputs collected 60/60, defeated the boss and reached WATEND with 54,500 points and one hat. Start selected the unlocked Bonus Round on the results screen. A fresh A press performed the opening jump. All 107 treasures in ANGLES were collected in 3,246 inputs, for 60,000 points and one hat. Returning to the map retained the Dragonfly clear and bonus availability.

The five independent host traces matched all 729 sampled states across 180,547 gameplay inputs. The cartridge emitted ten entry and exit captures. The assembled run finished at presented frame 90,323, with 100,212,736 stereo frames, zero mixer underruns or clipped samples, and zero mismatches in 173,056 audited samples. The earlier all-nine bonus entrance runs cover each round independently. Dragonfly is the first verified uninterrupted ordinary unlock and perfect bonus clear.

Ares independently completed the same 180,547-input New Game route at presentation 90,323, including both earned map transitions into and out of ANGLES. All 729 sampled states matched the independent host traces. All ten entry and exit images were pixel-identical to Gopher64. The ares mixer delivered 103,561,728 stereo frames, with zero clipped samples, underruns or mismatches in 174,080 audited samples. Private logs and frames are in the earned-dragonfly-bonus worktree under `build/earned-start/ares`. This establishes the uninterrupted Dragonfly unlock and perfect bonus on both emulators.

To repeat the cartridge diagnostic with private assets, use the `bonus4` mode of `scripts/n64/live_campaign_ending.sh` and supply the five ordered route directories. Gopher64 evidence is under the earned-dragonfly-bonus worktree at `build/earned-start/gopher`.


## Temple treasure chamber after Gog

The original native Mac game and the standalone N64 controller loop both carried seven treasures and 11,700 points into TREASURE after defeating Gog. Ordinary movement along both sides of the chamber collected all twelve pearls and all three gems. Both runs left through SEEYA with 22/84, 20,700 stage points and two hats. The Mac save recorded a best score of 28,700 with about 50% health. The N64 results screen awarded 28,200 with 40% health, including 2,500 health points and 5,000 for the spare hat. The earlier ordinary route through the middle collected just one of these fifteen items.

The native run started at the original menus and earned its checkpoint and Cat unlock. The host generated the controller recording from New Game, and independently regenerating it reproduced all 27,601 inputs. Gopher64 matched all 56 sampled host states, presented the earned result and accepted Play Again. Its mixer submitted 14,371,840 stereo frames, with zero underruns, clipped samples or mismatches in 30,720 audited samples. Private runs and the results capture are under `build/hunt/native-confirmed` and `build/integrated/treasure-room` in the temple-treasure-room worktree. The 62 other Temple treasures still need a single ordinary collection route.

Run `bash scripts/n64/temple_live_finish.sh DEMO_DIR FRESH_LABEL treasure-room` for the portable and cartridge route. Run `python3 scripts/verify_native_temple_treasure.py REFERENCE_DIR FRESH_OUTPUT --host NATIVE_HOST` with a completed native Temple reference containing its menu, controls and profile. Both commands write to a fresh play directory.

## Partial and perfect bonus records

From the original Lair submenu, ordinary controller inputs collected 11/58 in TRAP and let its 40-second clock expire. The native player profile stored an 18% best and kept the bonus available. A perfect 58/58 run stored 100% and changed the access byte from 1 to 2 with 1.032 seconds left. The same submenu opened TRAP again from that saved profile. A second 11/58 timeout retained the 100% record and state 2. Entry used a copy of an existing Lair profile with only bonus eligibility supplied for the test.

The assembled N64 frontend now keeps those records per stage and marks a completed bonus on its map. Gopher64 entered TRAP from a map with Lair eligibility supplied, then played the three rounds in sequence. It reported 11/58 and 18%, 58/58 and 100% with 0.416 seconds left, and 11/58 with the 100% record retained. The diagnostic finished at frame 3,753. Only the first map access was supplied. All pickups, elapsed time, retries and finishes ran through the regular cartridge loop.

Pak snapshots keep perfect results in a two-byte mask and store other nonzero percentages sparsely. Older map notes still load. Host checks cover mixed stage records, invalid percentages, and keeping a 100% best after a regular stage awards bonus access again. The native verifier is `scripts/verify_native_trap_history.py`. Supply an eligible private profile, the TRAP host treasure table, and a fresh output directory. Its `--stop-after 11` mode waits for timeout. The cartridge diagnostic is `n5_trap_bonus_history.z64` with the perfect TRAP controller recording staged as `bonus3/live-route.bin`. Private receipts are in the perfect-bonus-history worktree under `build/bonus/verified-*` and `build/trap/gopher`.


A second Gopher64 run saved the 18% result in ordinary Lair between the first timeout and the perfect round. It completed all three rounds at frame 3,765. A fresh process loaded a private copy of the 14,300-byte Lair note (generation 1, CRC `89aacaea`) from the title, returned through Pause to the stage map and used R to re-enter TRAP. It started with 0/58 and one hat. The production little-endian cartridge repeated the cold load under normal emulator controls, visibly displayed “Bonus 18%” on the Lair map, and accepted movement and pause in TRAP. The donor Pak was unchanged. A complete bonus instead displays “Bonus cleared”. The separate ordinary Dragonfly campaign test checks earning access from New Game.

Two clean builds of the 27-layout production cartridge produced identical 62,242,816-byte images. Big-endian SHA-256 is `b4c335ecb1faac7ebf1e65fe8f5234d260b6c96ae5be23e58dd09695e29541f5`; little-endian SHA-256 is `769f9253ac89fe963ce2b6ca0f242b2a656846fe8e3b03599951adfe6410a4ac`. The cold diagnostic is `n5_partial_bonus_cold.z64`. The private screenshots and independent saves are under `build/retail-window` and `build/trap-pak` in the perfect-bonus-history worktree.

## Eight opening treasures and the normal Temple finish

On the original native Mac reference, Max collected the hidden CANNY gem during the opening fall, returned to the shaft, and jumped from the upper NGCAVE ledge for its gem. He pressed both entrance buttons, descended both side staircases for six pearls, returned up the central ramp and passed the eye gate. The original reached FLEX at tick 6,315 with 8/84, 5,200 points, three hats and full health. The test used the normal menus and ordinary inputs in a fresh private profile.

The standalone N64 game completed the same detour, defeated both eagles and Gog, swept the fifteen-item treasure chamber and exited through SEEYA. Gopher64 matched all 62 sampled states across 30,981 inputs. It showed 25,700 stage points, 2,500 health points and 5,000 spare-hat points for a total of 33,200, then accepted Play Again. The mixer delivered 16,128,512 stereo frames with zero clipping, underruns or mismatches across 30,720 audited samples. This continuous route accounts for 30 of the 84 Temple treasures. The native comparison here covers the opening eight and both buttons through FLEX.

Reproduce the standalone run with `bash scripts/n64/temple_live_finish.sh DEMO_DIR FRESH_LABEL entrance-treasure`. For the original entrance run use `python3 scripts/verify_native_temple_entrance.py FRESH_OUTPUT --host NATIVE_HOST`. Regenerating the full input stream reproduced all 30,981 inputs byte for byte. The earlier 22-treasure recording also regenerated unchanged. Private evidence is in the temple-entrance-treasure worktree under `build/entrance/native-flex` and `build/entrance/gopher`.


The private review folder `build/n64/review/campaign-bonus-history-20261129/` contains the two reproducible bonus-history production images, notices, play guide and hashes. The same build also reopened copies of the earlier Temple saves from the ordinary stage and its Boss Start, accepted movement and paused after both cold loads. The regular note was 12,859 bytes (CRC `1d713705`), and the boss note was 2,925 bytes (CRC `6c434fed`).

## Taking the moving handle through the JAMES pearls

From the guard's secret chamber in Temple, take the east passage to the rising bar in UPWEGO. Ride it to the upper ledge and take the rail through AC. Step up at the far end into TOJAMES. From the end platform, run toward the gap and jump for the moving handle. Stay attached through the line of eleven pearls, then release at the bottom and return to SECROT.

The original Mac game entered this jump with 6/84 and 7,700 points after following its recorded ordinary controls from the title. The first pearl registered at tick 18,908 and the eleventh at 19,325. Each increased the treasure count by one and the score by 750 while Max was attached in JAMES. He finished the descent with 17/84, 15,950 points and three hats. To repeat with the original executable, run `python3 scripts/verify_native_james_handle.py SIDE_LOOP_REFERENCE FRESH_OUTPUT --host NATIVE_HOST` using the private native side-loop recording that includes `keys.csv` and `menu.keys`.

The portable controller route combines the eight opening treasures, the secret guard and moving handles, and the chamber beyond Gog. Its 37,800 recorded inputs reproduced byte for byte. The host simulation exited through SEEYA with 48/84, 39,950 stage points and one hat.

The standalone cartridge then completed the same 37,800 inputs in Gopher64, matched all 76 sampled states and collected each of the eleven JAMES pearls while attached. The results screen showed 39,950 stage points and 4,000 health points for a total of 43,950. Play Again restarted Temple. The mixer submitted 19,883,008 stereo frames with zero clipping or underruns and zero mismatches across 30,720 audited samples. Repeat with `bash scripts/n64/temple_live_finish.sh DEMO_DIR FRESH_LABEL james-handle`.

## Both Waterway pearls and the rising lift

The original Mac game reached UPWEGO by ordinary play. Staying on the moving bar and sliding toward the gems raised the count from two to five. The pickups occurred at ticks 15,983, 16,247 and 16,559. Each added 1,000 points with Max still attached. The original finished this check at 8,700 points and three hats. Repeat the native handle verifier with `--rising-lift` and the private side-loop recording.

The portable host route combines those three gems with both Waterway pearls and the JAMES descent. It regenerated all 37,589 inputs exactly and finished at SEEYA with 52/84 treasures, 43,450 stage points, one hat and 0.7 health. To run the cartridge check, use `bash scripts/n64/temple_live_finish.sh DEMO_DIR FRESH_LABEL lift-gems`. It checks the input, room, score, treasure and movement mode at every change in the treasure counter, including two pickups obtained on the same input.

The standalone cartridge completed the 52/84 route in ares. All 76 sampled states and all 51 pickup inputs matched the host over 37,589 inputs. One input collected two treasures. The results showed 43,450 stage points and 4,000 health points for 47,450 total, and Play Again restarted gameplay. The mixer submitted 19,872,256 stereo frames with zero clipping, underruns or mismatches across 30,720 audited samples. The private receipt is in the temple-lift-gems worktree under `build/lift/ares`.

Ares independently completed the earlier 22/84 chamber route, matched all 56 host samples over 27,601 inputs, displayed the 28,200-point result and restarted. Its 320×240 results screen matched Gopher64 pixel for pixel. The mixer submitted 14,527,488 stereo frames with zero clipping, underruns or mismatches across 30,720 audited samples.

## All 84 Temple treasures from New Game

The fixed-clock portable host reached SEEYA with 84/84 treasures, 61,450 stage points, one hat and 0.7 health after two deaths. Rebuilding the route from the controller fixture reproduced all 82,166 inputs byte for byte. In the original Mac game, an independent ordinary-control run picked up both lower gems and six raised pearls in ENTERT. Two fresh runs matched all eight original pickup ticks and scores. The lower gems registered at 5,606 and 6,227 for 1,000 points each. The six upper pearls added 500 apiece, ending at tick 6,863 with 6,200 points and three hats. Reproduce the original-engine check with `python3 scripts/verify_native_temple_banks.py SIDE_LOOP_REFERENCE FRESH_OUTPUT --host NATIVE_HOST`.

The original Mac game independently collected all four BRIDGE pearls. From the central rail Max stepped down to each end of the two crossbeams and jumped back up. Two fresh runs matched the four 500-point pickups at ticks 12,157, 12,247, 12,616 and 12,706. The treasure count rose from one to five, and the score reached 5,200. Use the same native verifier with `--bridge` and a fresh output directory.

In JEFFER the original game reached the Whiz deck from below, moved in toward its pivot and jumped. The 500-point gem registered at tick 15,460. In DRUM the original route bounced off all three drums, landed on the western rim, walked north along the pearls and doubled back south. It collected twelve 500-point pearls and one 1,000-point gem between ticks 18,048 and 18,252, raising the stage counter from one to fourteen and the score from 3,200 to 10,200. Two fresh runs of each room matched all pickup ticks, counts and scores. Reproduce either with `python3 scripts/verify_native_temple_platforms.py whiz REFERENCE FRESH_OUTPUT --host NATIVE_HOST` or use `drum` in place of `whiz`. The reference is an ordinary native Temple finish containing the recorded inputs and menu choices.

The perfect route collects 15 in AC, 15 beyond Gog, 13 in DRUM, 11 on the JAMES handle, eight in ENTERT, six in ENTER, four on BRIDGE, three in UPWEGO, two in WATERWAY, two in SECROT, and one each in CANNY, NGCAVE, SECTOUP, JEFFER and EXIT. On the return through SECROT, circle back to the AC rail until the counter has advanced by 15 there. All 15 registered while attached. On the rotating Whiz deck, move in toward its pivot before jumping for the single raised gem.

Run the standalone cartridge comparison with `bash scripts/n64/temple_live_finish.sh DEMO_DIR FRESH_LABEL perfect`. The probe expects the input and movement mode of every pickup, the sampled gameplay states, the 65,450-point results tally and Play Again. The assembled probe starts a new campaign, takes the earned Bonus Round, chases the 20 moving gems in BOUNCE, returns to the map and saves in Cat Caves. Its fixed-clock bonus host route took 1,981 ordinary inputs and earned 20,000 points. Both perfect-route cartridge comparisons are pending.

Ares also completed the shorter 30/84 route. It matched all 62 host samples across 30,981 inputs, displayed 33,200 total points and restarted. The 320×240 results image matched Gopher64 pixel for pixel. The mixer submitted 16,286,208 stereo frames with zero clipping, underruns or mismatches across 30,720 audited samples.

For the assembled comparison, supply the standalone perfect-route output and the 16 ms BOUNCE output as the two route directories to `bash scripts/n64/live_campaign_ending.sh bonus1 CAMPAIGN_ASSETS FRESH_LABEL PERFECT_TEMPLE_ROUTE BOUNCE_ROUTE`. Generate the fixed-clock BOUNCE route with `bash scripts/n64/bonus_clock.sh bonus1 build/FRESH_BOUNCE '' perfect`. The separate `n5_temple_bonus_cold` probe uses a copy of the resulting Cat Caves note. It must restore Temple bonus access and 100% history, reopen BOUNCE through the map, and start its clock with one hat and 0/20. This fresh-process check awaits the earned note.

The bonus1 and bonus4 campaign scripts also run the cold cartridge in a fresh ares process. They copy the earned Pak to a separate directory, check that its bytes survive replay, and match the loaded note’s size and CRC to the original save. The combined report includes the room reached by selecting the earned bonus on the restored stage map.
