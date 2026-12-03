# Three consecutive earned stages on one cartridge boot

An 8 MiB ares run opened the assembled title and started a new game. Ordinary Controller 1 inputs completed Temple, Cat Caves and Lair in sequence. Each results screen led through its earned map to the next entrance. The run continued in Dragonfly Dungeon's WENTER. All three recordings use the playable 16 ms controller clock. There were no intermediate saves, loads or diagnostic stage jumps.

| Stage | Inputs | Compared states | Authored exit | Stage points | Results points | Treasure | Hats |
| --- | ---: | ---: | --- | ---: | ---: | --- | ---: |
| Temple | 27,246 | 110 | SEEYA | 12,700 | 20,200 | 8/84 | 2 |
| Cat Caves | 43,099 | 174 | ENDIT | 38,400 | 53,400 | 22/88 | 3 |
| Lair | 47,863 | 193 | UNDONE | 20,700 | 36,200 | 20/129 | 3 |

The host comparison matched the first, last and every 250th input for each stage on room, position, yaw, stage clock, health, score, hats and treasure. Six completed framebuffer captures show each entrance and its results. The game presented 59,155 frames and submitted 69,881,856 stereo frames with zero clipping and underruns. The cache audit matched 122,880 samples. See the [full per-input Lair comparison](../live-lair/RESULT.md) for continuous state coverage within Lair. The run did not measure hardware pacing.

Use the current assembled staging, the output from temple_live_finish.sh and the output from live_lair.sh. Generate the fixed-clock Cat recording with scripts/n64/live_cat_route.sh using the converted rec stage and its retail reference recording. Pass the assembled, Temple, Cat and Lair directories in that order to scripts/n64/live_campaign_chain.sh with a fresh label. Its prepare and run modes can be used separately. The evidence is under build/n64/campaign/chain-main/run.0TaeYu in the live-campaign-chain worktree. Recordings belong only in the diagnostic cartridge.

## Fixed-clock Dragonfly route

The ordinary 16 ms host loop now completes Dragonfly from WENTER. It collects three opening pearls, takes both discs, installs them, rides the lifts, seats the two octopus keys and defeats all nine swarm members. The approach to the ZING launcher uses seven west strafe samples and the arena fight closes to a gap of 0.85 units. After 48,439 inputs Max entered WATEND with 33,500 points, 25 treasures and one hat. The earlier variable-timestep Dragonfly recording remains the reference for its separate cartridge comparison.

Generate the new route with `fixtures.dragonfly_live_finish`, normal first-room mode, the WATER assets, a neutral recording header and `--dt .016 --max-ticks 60000`. Supply its directory (input.bin and host.csv) as the seventh argument to `scripts/n64/live_campaign_chain.sh` to extend the diagnostic from three clears to four. That diagnostic starts at the title, demands each earned results/map transition, compares the first, last and every 250th state, and enters playable Monkey Madness. The host result above is independent of that cartridge check.

### Earned Circus save through normal Spikes and Rat

The assembled Gopher64 v1.2.2 cartridge cold-loaded a copy of the earned Circus KGROOM note from the title. It played the final 3,548 Circus inputs, all 47,570 Spikes inputs from INCOME and all 32,283 Rat inputs from WELCOME. Ordinary results and stage-map selections led to playable Halls at DROPIN. All 339 sampled states across 83,401 inputs matched their independent host traces. Circus reached ENDIT with 18,500 points and one hat. Spikes reached T2DOWN with 17,500 and two hats. Rat finished RATEND with 17,300 and two hats.

The cartridge presented 41,770 pictures. The reported mixer counters cover 48,422,912 stereo frames with zero clipping, underruns and audited cache mismatches. The source note came from an existing validated route and was copied to a fresh emulator Pak. The final pictures and log are private in the four-stage-live worktree under `build/fixed-late/cartridge/gopher`. The emulator finished the guest test before its UI close helper encountered an error with multiple Gopher64 windows. The guest completion marker, state comparisons and mixer audit were independently read from its log.

Use `scripts/n64/late_campaign_chain.sh CAMPAIGN CIRCUS_TRANSFER SPIKES RAT LABEL` for the ares equivalent. The two full stages each supply input.bin and host.csv. The sixth-stage save and full Circus host trace come from the normal Circus-to-Spikes transfer.

### Rat clear through the full Halls stage and ending

A second assembled Gopher64 cartridge opened the earned Rat Race slot, played its last 2,299 controls, selected Halls from the map and played all 34,842 ordinary fixed-clock inputs from DROPIN. The Rat exit scored 16,800. Halls ended at WSTART with 32,000 stage points, 18 treasures, one hat and two deaths. The fixed-clock path took one extra treasure compared with the separately verified native-timed Halls controller replay. The final ordinary input launched the movie. All 1,530 pictures were presented in order, the soundtrack stopped on the last picture, Halls results restored the score and inventory, and the ninth map opened. The full Halls fixture reproduced the same controller file in two independent host runs.

Private receipts are under `build/fixed-late/halls-ending/gopher` in the four-stage-live worktree. Reproduce with `scripts/n64/live_campaign_ending.sh rat CAMPAIGN RAT_TRANSFER LABEL HALLS`. HALLS supplies the recording and host.csv from `fixtures.halls_live_finish` at the ordinary 16 ms clock. The two stage traces are compared against every reported sample, including the final input in WSTART.

### Monkey Madness at the ordinary controller clock

From INAPE the host opened the timed door, recovered the spearhead from the moving LONGPOKE floater, boarded the first FIRECATC deck, seated both teeth and defeated Taylor. The normal exit at GONER took 45,117 inputs at 16 ms. Max had 18,600 stage points and 0.40 health. Two host runs produced identical recordings and complete state traces. Together with the fixed-clock Circus route (42,568 inputs, 22,000 stage points), this supplies ordinary controls for all nine normal entries.

Generate Monkey inputs with fixtures.monkey_live_finish and the same normal-entry settings as Dragonfly, using the platter assets. The New Game diagnostic takes the assembled campaign and one route directory per stage in map order. Invoke scripts/n64/live_campaign_ending.sh new CAMPAIGN LABEL TEMPLE CAT LAIR DRAGONFLY MONKEY CIRCUS SPIKES RAT HALLS. It starts with a fresh private Pak directory. The checker requires each normal stage load and result, the full 1,530-frame movie, reconstructed Halls results and the final map.

### New Game through four consecutive clears

Gopher64 v1.2.2 started at the cover and completed Temple, Cat Caves, Lair of the Lavalord and Dragonfly Dungeon in one session. The four recordings supplied 166,647 ordinary fixed-clock inputs through the normal frontend. All 672 samples matched their host traces across every checked field. Scores at the exits were 12,700 at SEEYA, 38,400 at ENDIT, 20,700 at UNDONE and 33,500 at WATEND. The fourth map entered playable Monkey Madness at INAPE. The guest presented 83,384 pictures and mixed 95,562,240 stereo frames with zero clipping, underruns and audited mismatches. The complete guest log and comparison receipts are private under build/fixed-water/gopher in the four-stage-live worktree.

### Independent four-stage run and earned Monkey-to-ending run

Ares v148 independently completed the same four-stage New Game route with 166,647 inputs, matching all 672 samples and entering playable Monkey Madness. It also presented 83,384 pictures. The stereo mixer submitted 98,534,912 frames with zero underruns, clipping and cache mismatches. Receipts are in `build/n64/campaign/four-live/run.9YiN0v/` in the four-stage-live worktree.

A separate Gopher64 session cold-loaded the earned Monkey Pak, finished the last 1,800 inputs at GONER, then completed four entire stages from their ordinary map entries. The route took 42,568 inputs through Circus, 47,570 through Spikes, 32,283 through Rat Race and 34,842 through Halls. All 645 sampled states across 159,063 inputs matched the independent host traces. Halls finished with 32,000 stage points, 18 treasures and one hat. The cartridge presented all 1,530 ending pictures, logged the last picture at 101.933 seconds and the audio at 102.002 seconds, restored those exact Halls results and opened the map with location nine selected. The guest completed at frame 79,600. The diagnostic and receipts are private under `build/fixed-late/second-half/`.

Reproduce the second run with `scripts/n64/live_campaign_ending.sh monkey CAMPAIGN MONKEY_TRANSFER LABEL CIRCUS SPIKES RAT HALLS`. Use the earned Monkey note from the Circus transfer. The checker now verifies the logged movie frame and sound timing checkpoints as well as the restored results and final map.


## New Game through the ending in Gopher64

Gopher64 v1.2.2 ran the assembled controller diagnostic from the title in one process with 8 MiB and a fresh private Controller Pak. New Game started at zero. Each ordinary clear opened the map and selected the next authored stage. The log contains no Pak loads. In 369,027 inputs the nine routes matched all 1,490 required samples for room, position, yaw, stage time, health, score, hats and treasure. The checker requires every 250th input, the first input and the final input of each stage.

| Stage | Inputs | Samples | Exit | Stage points | Hats |
| --- | ---: | ---: | --- | ---: | ---: |
| Temple | 27,246 | 110 | SEEYA | 12,700 | 2 |
| Cat Caves | 43,099 | 174 | ENDIT | 38,400 | 3 |
| Lair of the Lavalord | 47,863 | 193 | UNDONE | 20,700 | 3 |
| Dragonfly Dungeon | 48,439 | 195 | WATEND | 33,500 | 1 |
| Monkey Madness | 45,117 | 182 | GONER | 18,600 | 1 |
| Aztec Circus | 42,568 | 172 | ENDIT | 22,000 | 1 |
| Spikes ’n’ Skulls | 47,570 | 192 | T2DOWN | 17,500 | 2 |
| Rat Race | 32,283 | 131 | RATEND | 17,300 | 2 |
| Halls of Montezuma | 34,842 | 141 | WSTART | 32,000 | 1 |

The Halls exit played all 1,530 pictures and ended with the last frame at 101.933 seconds and the stopped stereo cursor at 102.002 seconds. The restored Halls results recorded 32,000 stage points, 18 treasures and one hat. The final 320×240 results capture matched the separate earned Monkey-to-ending run byte for byte. The next input opened the map at slot nine. The complete session presented 184,602 frames. The diagnostic records the ending audio cursor. Whole-route mixer counters are available separately for the four-stage runs.

The 55,754,752-byte input-instrumented cartridge has SHA-256 `42a01ce3e272d38566bcf027197f686725580edf2c4e5e13e705c21fe1a7a58c`. It uses the persistent-map campaign staging, predating the production ending decoder padding. Both independently reproduced production ROMs and the later earned Halls ending check are described in [the production ending receipt](../ending/RESULT.md#coherent-ending-playback-from-the-earned-halls-exit).

The four-stage-live worktree holds the emulator log, 18 captured frames and per-stage JSON in `build/fixed-late/full-new/gopher/`. Reproduce with `scripts/n64/live_campaign_ending.sh new` and the nine route directories described above. Run `n64/tools/check_live_chain.py --ending-start new` against the single emulator log and the nine independent host traces in map order.

## Independent New Game through the ending in ares

Ares v148 at 8 MiB started one fresh New Game and completed all nine default stages continuously using the same 369,027 ordinary controller inputs as the Gopher64 run. No Pak was loaded. All 1,490 sampled states matched the independent host traces, including each exit. The 18 actual 320 × 240 entry and exit images matched the Gopher64 images pixel for pixel.

Lair exited UNDONE with 20,700 points and three hats. Rat Race exited RATEND at 17,300 with two hats. Halls exited WSTART with 32,000 points, 18 treasures and one hat. The normal exit started the full 1,530-picture ending. The last picture was presented at 101.933 seconds with the stereo cursor at 102.002 seconds. Ares restored the earned Halls results and returned to map selection eight (the ninth location), finishing at frame 184,602. There were two host graphics pipeline compile stalls logged. No RSP cache-coherence warning appeared in the run.

The private diagnostic is 55,754,752 bytes, big-endian SHA-256 `5464bc642133d879e10f0c8e6faf4166deb90cb575a4dc95cd9e80fe224a4736`. Its staging includes the private controller recordings and decoder padding. The room-vertex-shading worktree holds the session, 18 PNGs, nine-stage host comparison and ares stderr under `build/full-ares/`. Use the New Game reproduction command above. Full-campaign mixer counter measurements on the later instrumented build are tracked separately.

## Continuous mixer coverage from New Game to the ending

The stock 8 MiB Gopher64 run sampled cumulative stereo frame counts at the first and final controller input of every default stage. Counts increased across all 18 boundaries. The gameplay mixer submitted 201,326,592 stereo frames. Its peak was 19,959 with zero clipped samples and zero underruns. All 307,200 audited samples matched across 393,216 buffers. The separate movie player showed all 1,530 ending pictures and the campaign returned to the ninth map. Counters measure mixer continuity and integrity. Physical speaker output remains pending.

| Stage | Stereo frames between its two gameplay samples |
| --- | ---: |
| Temple | 14,322,176 |
| Cat Caves | 23,419,392 |
| Lair | 28,182,528 |
| Dragonfly Dungeon | 26,433,024 |
| Monkey Madness | 23,349,248 |
| Aztec Circus | 22,348,800 |
| Spikes | 24,862,208 |
| Rat Race | 19,951,616 |
| Halls | 18,237,440 |

All 1,490 state samples across 369,027 ordinary inputs again matched the host, including the normal Lair clear and the earned Halls exit. The 18 gameplay framebuffers, mixer and chain receipts are private in the campaign-mixer-proof worktree under `build/full/gopher`. The standard New Game verification script now checks these boundaries. The integrated host suite passed 217 tests.

## All nine flooded pipe pearls during a normal Cat Caves clear

Two fresh fixed-clock host runs started in SEEYA, collected all nine CPPIPEZ pearls, defeated all three Jaguars and finished at ENDIT. Each run used 43,173 ordinary inputs. The input streams and all 43,174 host state rows matched byte for byte. Input SHA-256 was `65eda1943bafdbe810760786b9551246f9448e952df2711cbffd32178730ad3f`. The existing 43,099-input ordinary route also regenerated its original controller bytes.

Max entered the pipe with 11,200 points and left with 15,700. The full run collected 4 treasures in TURTLE, 6 in BLOW2Z, 9 in CPPIPEZ, 3 in BUNCHALZ and 8 in CHURLZ, finishing with 30/88, 42,400 points, three hats and 0.80 health. The earlier route finished with 22/88 and 38,400 points. The changed rope and cart approach picked up two fewer treasures in BUNCHALZ and one more in CHURLZ.

To reproduce, pass `pipe-pearls` as the fourth argument of `scripts/n64/live_cat_route.sh` with the converted normal Cat assets, retail recording and a fresh label. The N64 input fixture steers toward active pearls using ordinary swim controls. Its host trace uses the same 16 ms clock as the playable cartridge. The assembled Temple → Cat → Lair cartridge carrying the new recording has been built. Its independent emulator comparison remains pending.

The `key-shelf` route builds on the pipe collection. It jumps to both ends of the wind-key shelf and centers Max before the final exit doorway after the third Jaguar. Two fixed-clock runs reproduced all 44,392 controller inputs and all 44,393 state rows. The finish had 32/88 treasures (six in BUNCHALZ and seven in CHURLZ), 43,900 points, three hats and 0.70 health. Input SHA-256 was `6331bc4b02b5cca958e3525209adf5c664e382efb78c9e982604d6fb8eac8b79`. Pass `key-shelf` as the fourth argument to run this host route. The normal Cat perfect collection still needs 56 more treasures.

### The 24 turtle pearls from normal entry

The ordinary controller route now rides each of the three circling turtle shells through its ring of eight pearls. Jump as the turtle approaches each suspended pearl and steer back over the moving shell. After finishing a ring, ride until the next shell comes alongside and jump across. This lifted the TURTLE collection from 4/24 to 24/24. The next nine pearls were collected in the flooded pipe on both routes below.

| Fourth argument to live_cat_route.sh | Inputs | ENDIT treasures | Stage score | Hats | Deaths |
| --- | ---: | ---: | ---: | ---: | ---: |
| `turtle-rings` | 46,423 | 52/88 | 53,900 | 3 | 0 |
| `turtle-recovery` | 49,447 | 53/88 | 54,900 | 2 | 1 |

The first route steers slightly beyond each pipe pearl. The second takes a slower underwater approach, exhausts its air and regains control at the earned CPPUSHZ checkpoint. The nine pipe pickups stayed collected across the respawn. It also picked up a 1,000-point CPPUSHZ treasure. Both defeated all three Jaguars and cleared ENDIT. Two host runs of each route matched every controller input and every state row. The original 43,099-input route still reproduces byte for byte. These results use the portable host at 16 ms per input.

### Taking both CHURLZ cart launches

The `cart-pearls` route crosses the east rail, walks to the opposite launch and rides the west cart back. Two return trips collect 15 of the 18 CHURLZ treasures. The complete normal route took 49,832 inputs and cleared ENDIT with 60/88, 57,900 points, three hats, 0.80 health and zero deaths. Both host runs matched every input and state row (input SHA-256 `611fec41c72d178cffd351e3ea3a8ece0919661041dabecb226b0ee61696b7d1`). The integrated three-stage cartridge containing this route is built for comparison through the next ordinary Lair clear.

At revision `3145426`, the `wind-pearls` route continues from the cart launches and collects all eight treasures in BLOWHALZ. Ride the low south platform toward the west, move to its edge and jump for the 1,000-point gem. Ride back and climb the middle decks. On the west platform, jump as each suspended pearl draws alongside, then land back on the moving deck. Its seven pearls are worth 500 points each. The route cleared ENDIT with 68/88 treasures, 62,400 points, three hats, zero deaths and 0.9253 health. Two host runs matched all 50,667 inputs and all 50,668 state rows.

The revised `wind-pearls` hatch approach holds Max over the opening as he falls, collecting the 1,000-point CPPUSHZ treasure and the first pipe pearl before leveling off underwater. It retained all nine CPPIPEZ pearls and all eight BLOWHALZ items, collected fourteen in CHURLZ, and finished with 68/88, 62,900 points, three hats and zero deaths. Both runs reproduced all 51,050 inputs and 51,051 state rows.

The `statue-room` route opens the rotating side door in the weapon hall, jumps across three statue-room pedestals for 3,000 points and returns along the ledge beside the pit. Two fresh fixed-step host runs matched all 53,253 ordinary inputs and all 53,254 state rows. Both cleared ENDIT with 71/88 treasures, 65,900 points, three hats, 0.60 health and zero deaths. Cartridge verification of this route is pending.

The Cat route checker now requires the completed campaign state in ENDIT. An early-ending recording reached the right room fourteen inputs before completion and failed this check. The original 43,099-input route still regenerates byte for byte.


### Three lower-cave coins and the return bumper

The `lower-cave` ordinary route drops through CURVCAVZ, collects all three 1,000-point coins, boards each of the three rising platforms and uses the bumper to return to the curved corridor. Two independent fixed-step host runs matched all 55,849 inputs and 55,850 state rows. ENDIT reached state 4 with 74/88 treasures, 68,400 points, three hats, 0.40 health and zero deaths. The original 43,099-input baseline retained identical inputs and state rows. The assembled cartridge completed this route and entered normal Lair. [Cartridge results](#lower-cat-caves-route-into-normal-lair-on-ares)

The original Mac engine independently reached all three coins from the regular Cat entrance using a fresh private direct-stage session. The run stopped in LOWCAVEZ with 7,000 points, 3/88 treasures and three hats at original tick 6,443. On the descent to the first coin the original reduced health from 0.532000 to 0.392812 at floor contact (tick 6,068). The portable route showed no health change there. The original also rode all three lifts and took the same bumper back to CURVCAVZ with 7,000 points, three hats and 0.392812 health. Two return runs finished at original tick 8,198. Reproduce with `fixtures/cat_caves_native_lower.py` in the native feedback driver, Cat direct-stage arguments, the 8 ms presentation clock and anonymous telemetry for BLOWHALZ and LOWCAVEZ. Private reference runs are under `build/n64/cat-original-lower-01` and `build/n64/cat-original-lower-return-01` in the main checkout, and `build/cat/native-return-check` in the integration worktree.

### Interactive hard-landing campaign cartridges

Both production cartridges use the ordinary controller entry from `n4_play.c`. The standard and RDP compatibility renderers were each linked with the 27 GP02 layouts and the original ending. Each was rebuilt independently from the private retail extraction. Each fresh conversion reproduced its corresponding big-endian and word-reversed cartridge byte for byte.

| Renderer | Bytes | SHA-256 of the little-endian .n64 |
| --- | ---: | --- |
| Standard | 62,259,200 | `18295a13919b2e3877c648beb0b3f03dd00e45ef668b24f4232f52dd91b192f1` |
| RDP compatibility | 62,259,200 | `84ff34dd3ae4f8a0b2b26e0547700725fcad748b1d27985baa911c42315625c2` |

The release check compared the embedded filesystem's lookup names, hashes, offsets and payloads against all 2,725 staged files (61,405,583 data bytes). Independent directory traversal and extraction using the pinned libdragon host reader returned the same 2,725 files and bytes on each ROM. This includes the finale picture and audio streams. A changed payload and an incorrect path hash both failed validation.

Use `bash scripts/n64/campaign_assets.sh LABEL boss-starts standard` or `bash scripts/n64/campaign_assets.sh LABEL boss-starts rdp-compat` from a configured checkout. A fresh label gets its own directory and writable save location for the compatibility launcher. The private copies here are under `build/n64/campaign-assets/recovery-campaign-standard-01/` and `build/n64/campaign-assets/recovery-campaign-compat-01/`. Their `Campaign-Entry.n64` files are interactive. The recovery branch has separately verified all nine host routes and nine perfect bonuses. On-cartridge startup, the full updated run and physical-device acceptance are still pending for these particular builds. The full campaign's immediate Android M64Plus crash remains unresolved.

### Recovery-era cartridge checks

The GP02 Temple route on ares finished through ordinary controller input. All 133 checkpoints in 66,210 inputs and all 84 pickups matched the host route. The exit awarded 4,000 health points for a total of 65,450. Play Again started a new game. The mixer delivered 35,610,112 frames with zero underruns or clipped samples. All 30,720 audited cache samples matched. This route build predates the latest camera-settling change.

The production GP02 campaign with the RDP compatibility renderer passed New Game, entered NGCAVE and opened Pause on desktop ParaLLEl-N64. An earlier GP01 production campaign also passed the same entry check. The revised campaign's continuous cartridge run through the ending remains pending.

The earned GP02 results framebuffer showed 84/84, a 61,450 stage score, a 4,000 health bonus, zero spare-hat points, a 65,450 final score and Play Again selected. Against the earlier earned GP01 perfect finish, exactly 207 pixels changed on the 276×196 tablet. All were in the elapsed time, which fell from 21:54 to 17:38 on the revised route. The normal standalone perfect-route check now verifies the RGB pixels of the tablet outside the clock digits against the reviewed capture. The scene behind the tablet varies with the exit position.

### Earned Lair and Dragonfly map artwork

The full normal-entry Lair check now reads the nine captured cartridge framebuffers from Cat results through the Dragonfly entrance and associates the three gameplay captures with inputs 12,000, 30,000 and 45,000. On the completed GP01 route, all 47,863 controller states matched the host. The earned Lair and Dragonfly map emblems matched their respective 32×32 regions in the retail-derived campaign artwork within the existing RGBA16 tolerance. The largest mean error over any RGB channel was 2.76 levels out of 255 for Lair and 2.69 for Dragonfly. Substituting the earlier map for the unlocked Dragonfly map failed the check.

The GP02 run uses a different controller route. Its Cat results, earned Lair map and Lair entrance matched all pixels of the earlier cartridge captures. At input 12,000 GP02 reached UPPLATST while GP01 was in BOUNCE, so that pair shows different locations.

### Hard-landing Lair from an earned Cat save

The revised cartridge on ares opened a copy of the earned Cat save, advanced through the results and map, and played from Lair’s ordinary entrance to UNDONE. All 48,960 controller inputs matched the host trace. Max finished with 21,700 stage points, 18 treasures and three hats, then entered Dragonfly at WENTER. The copied Controller Pak matched its starting file byte for byte after the run.

The verifier checked nine framebuffer captures, including UPPLATST, FHITT and HBOSS. On the Lair and Dragonfly map emblems the largest mean per-channel difference from the retail artwork was 2.76 levels out of 255. The mixer produced 29,522,432 stereo frames with zero clipping and underruns. All 143,360 audited samples matched. The private evidence is in `build/n64/campaign/impact-lair-01/run.phEaBo`. To repeat the picture checks, pass the matching converted campaign directory to `check_live_lair.py` with `--art`.

### From New Game through Cat Caves into Lair on ares

The hard-landing full-campaign replay cleared Temple and Cat Caves in one
session. All 266 Temple and 225 Cat Caves samples matched the independent
host traces across the ten checked fields, including the room, position,
stage clock, health and treasure. Temple ended on input 66,210 with 84/84
treasures. Cat Caves ended on input 55,849 in ENDIT with 74/88 treasures,
68,400 stage points and three hats. Lair opened at ASTARTT. Its first captured
frame matched all 320 by 240 pixels from the separate earned-Cat-save run.
The mixer advanced by 35,867,136 stereo frames across the sampled Temple
boundaries and 30,716,928 across Cat Caves.

The standalone and assembled Temple replays also agreed on the complete
ordered stream of 17,240 input-change records, 61 room-residency changes,
1,998 sound events and 26 music events from New Game through the final
input. The sound records include tick, owner, cue, sample, stereo gains and
pitch. The results screens displayed the same 65,450 total. Every changed
pixel lay within the bottom menu choices, where the assembled game offers
Bonus Round and Stage Map. A private copy with one sound cue removed and
another with a single score-panel pixel altered each failed the comparison.

Run `python3 n64/tools/check_temple_campaign_parity.py DEMO_ARES CAMPAIGN_ARES`
on the matching private captures. This verifies the recorded cue sequence
and results screen. A final audio-buffer audit and ending check require
the completed campaign log.

### Uninterrupted hard-landing route from Temple through Lair

The ares New Game session continued directly from Cat Caves through Lair
without loading a Pak note. All 199 sampled Lair states matched the ten
host fields on the recorded 49,262-input route (`lair-brake1.csv`). Max
exited in UNDONE with full health, 21,700 stage points, 18/129 treasures
and three hats. The 37,200-point results screen included 5,500 for health
and 10,000 for spare hats. The mixer advanced by 29,493,760 stereo frames
between Lair input one and the exit.

The independently earned-Cat-save run took a different route. Both its
Lair entrance and its Dragonfly entrance matched the uninterrupted run
pixel for pixel at 320 by 240. Its Lair results showed the same score and
bonuses with a 13:03 stage time, versus 13:07 on the uninterrupted route.
The current replay continues from WENTER in Dragonfly.

### Uninterrupted hard-landing route through Dragonfly

The same New Game cleared Dragonfly with 60/60 treasures and entered
Monkey in INAPE through map selection 4. All 245 Dragonfly samples
matched the ten host fields, including the final WATEND state on input
60,934 at 974.594421 stage seconds, 54,500 stage points, 20% health and
one hat. The mixer advanced by 35,341,312 stereo frames between the
first and final input receipts. The emulator captured the Dragonfly
results at frame 116,165 and Monkey entry at 116,173.

The four completed stages account for 935 matching states (266 Temple,
225 Cat Caves, 199 Lair and 245 Dragonfly). Each stage's input count comes
from its own host trace in the running cartridge's ordered trace list.
This replay uses the hard-landing campaign build. The separate interactive
Android shuffle build has its own Temple checks.

### Uninterrupted hard-landing route through Monkey

The same ares New Game cleared Monkey in GONER after 45,117 recorded
inputs and entered Circus through the map. All 182 sampled Monkey states
matched the host across room, position, yaw, stage time, health, points,
hats and treasure. The final state had 18,600 stage points, 19 treasures,
one hat, 40% health and 721.661438 stage seconds. The mixer advanced by
23,327,744 stereo frames between input one and the exit. Ares captured
Monkey results at frame 138,732 and Circus entry at 138,741.

The checker compared the complete ordered sample sets in all five host
traces again. All 1,117 states matched, with one New Game and no Pak
restore before Circus.

## Uninterrupted hard-landing route through Circus

The same ares New Game run reached ENDIT after 42,568 Circus inputs and entered Spikes at INCOME. All 172 Circus samples matched the host, bringing the verified total across six completed stages to 1,289. Max finished Circus at 680.899841 stage seconds with 80% health, 22 treasures, 22,000 stage points and one hat. The mixer advanced by 22,554,624 stereo frames between input one and the exit. Ares captured Circus results at frame 160,025 and Spikes entry at frame 160,032.

## Uninterrupted hard-landing route through Spikes

The same ares New Game run cleared Spikes at T2DOWN after 47,570 inputs
and entered Rat Race. The final sample recorded 760.887878 stage seconds,
19,500 stage points, 23 treasures, two hats and 45.31% health. The mixer
advanced by 24,989,696 stereo frames during Spikes. Ares captured the
results at frame 183,817 and Rat Race entry at 183,824.

All 192 ordered Spikes samples matched the host. Rechecking the traces
from Temple onward matched all 1,481 samples across the seven completed
stages, with one New Game and no intervening Pak load.

## Uninterrupted hard-landing route through Rat Race

The same ares New Game run cleared Rat Race through RATEND and entered
Halls at DROPIN. It finished 35,417 Rat inputs at stage time 566.546692
with 70% health, 17,300 stage points, 13 treasures and one hat. The
mixer advanced by 22,031,872 stereo frames from Rat input one to the exit.
Ares captured Rat results at frame 201,533 and Halls entry at frame 201,542.

All 143 Rat samples matched the independent host trace. Rechecking all
eight completed stages matched 1,624 ordered samples, with one New Game
and no intervening Pak load.

## Uninterrupted hard-landing route through the ending

The assembled hard-landing diagnostic cartridge finished all nine regular
stages from one New Game in ares. Across 437,769 recorded controller
inputs, all 1,765 sampled states matched the independent host traces.
The run captured readable 320 × 240 framebuffers at all 18 stage entry
and exit markers. Halls reached WSTART after 34,842 inputs with 90%
health, 32,000 points, 18 treasures and one hat.

The cartridge displayed all 1,530 ending pictures. At the final picture
the video clock read 101.933 seconds and the audio clock read 102.002.
The game restored the earned Halls results and selected the ninth map
slot. The mixer advanced through all nine stages and reported
242,760,704 stereo frames, zero clipped samples and zero underruns.
All 329,728 audited samples matched. The route used the desktop ares
diagnostic build. Android interactive cartridge checks are recorded
[separately](../../N64_DEMO/android-mupen/RESULT.md).

### Perfect Temple handoff on the 66,210-input cartridge

The independent ares run of the earlier assembled cartridge completed
Temple with all 84 treasures, 61,450 stage points and one hat. All 266
sampled Temple states matched the host. The earned map opened Cat Caves
and the next 3,250 inputs matched at all 14 scheduled samples. The
mixer advanced 35,268,608 stereo frames between the Temple boundaries.

Temple opening, earned results and Cat Caves opening were pixel-identical
to the corresponding 320 × 240 frames from the previous full campaign run.
Against the standalone demo, all 17,240 input changes, 61 room changes,
1,998 sound cues and 26 music events matched. The results images differed
only in the lower menu choices. The scorecard checker also matched the
reviewed standalone scorecard.

The parity checker reads the final perfect exit input and the standalone
capture filename from the run so it can also check the updated slide route.
It compares both cartridges' exit position and stage clock. The 84,012-input
slide route has its own queued cartridge runs.

### Perfect Temple through normal Lair into Dragonfly

The 66,210-input Temple cartridge continued from New Game through Cat Caves and Lair without loading a Pak. The host comparison matched every scheduled state for Temple (266), Cat Caves (225 over 55,849 inputs) and Lair (197 over 48,960 inputs). Cat scored 68,400 with 74 treasures and three hats. Lair reached UNDONE with 21,700 points, 18 treasures, full health and three hats. The earned map opened Dragonfly in WENTER. By input 250 Max was in HICHAIR with four treasures.

The 320 × 240 Cat results, Lair entrance and Dragonfly entrance matched their earlier assembled-cartridge captures pixel for pixel. The Lair results image differed from the earlier 49,262-input route. It matched every pixel of the independent 48,960-input Lair run that started from an earned Cat save. The audio counters advanced by 30,016,512 stereo frames between Cat’s entry and exit samples and 28,675,584 during Lair. Final campaign audio counters and ending playback are pending for this run.

### Dragonfly results and Monkey entry after perfect Temple

The same fresh New Game completed Dragonfly at input 60,934 in WATEND with all 60 treasures, 54,500 points and one hat. Every one of the 245 scheduled states matched the independent host trace. The mixer advanced by 34,718,208 stereo frames between its Dragonfly boundary samples. The earned map opened Monkey in INAPE, and the first 500 inputs matched all three scheduled host samples through TOAPE. The 320 × 240 Dragonfly entrance, Dragonfly results and Monkey entrance matched the previous assembled-cartridge captures pixel for pixel.

Dragonfly still misses the 30 fps target in sections. Matching the cartridge timing windows to host stage times and retaining only windows spent entirely in WRITE yielded 35 samples with a median of 21.15 fps. The previous full run had 37 such windows with a median of 19.94 fps. These measurements cover the fixed-input ares runs.

### Monkey results and normal Circus entry after perfect Temple

The same uninterrupted New Game completed Monkey Madness at input 45,117 in GONER with 18,600 points, 19 treasures and one hat. All 182 scheduled states matched the host. The mixer advanced by 23,268,864 stereo frames between the Monkey boundary samples. The map opened Circus in FIVEJUMP, where the first 250 inputs gave Max two treasures and 1,000 points. The Monkey entrance, Monkey results and Circus entrance all matched the previous assembled-cartridge captures pixel for pixel.

Across 144 complete gameplay timing windows in Monkey, nine fell below 30 fps. The median was 31.155 fps. The slowest window measured 26.34 fps over inputs 8,418 through 8,681 in HUBEAST.

### Circus results and normal Spikes entry after perfect Temple

The same New Game completed Circus at input 42,568 in ENDIT with 22,000 points, 22 treasures and one hat. All 172 scheduled states matched the host. The mixer advanced by 22,382,080 stereo frames during the stage. The Circus entrance, Circus results and Spikes entrance each matched the previous assembled-cartridge capture pixel for pixel. The map opened Spikes in INCOME and the next 250 inputs took Max to FOYA. The 26 Circus music requests matched the route's 23 track starts and three stops. All 1,297 sound-effect entries matched the earlier cartridge run. [Campaign audio evidence](../../../N64_AUDIO.md#room-music-across-the-normal-campaign)

### Spikes results and normal Rat Race entry after perfect Temple

The uninterrupted New Game completed Spikes at input 47,570 with 17,500 points, 21 treasures and two hats in T2DOWN. All 192 scheduled samples matched the host. The earned map opened Rat Race in WELCOME. Its entrance matched all 320 × 240 pixels of the earlier assembled run. The two Spikes results screens differed in 216 pixels; the earlier recovery-enabled build earned 19,500 points and 23 treasures.

Spikes issued all 25 expected music requests (22 starts and three stops). The stereo mixer advanced 24,881,664 frames from entry to exit. Across 154 gameplay timing windows, the median was 31.16 fps and 17 windows fell below 30. The slowest was 19.33 fps over inputs 46,824–47,017 in SKBROOM.

### Rat Race results and normal Halls entry after perfect Temple

The uninterrupted New Game cleared Rat Race at input 35,417 in RATEND with 17,300 points, 13 treasures, 70% health and one hat. All 143 scheduled samples matched the host. The earned map opened Halls. Its first 250 inputs advanced from DROPIN to WSTART. The Rat Race entrance, results and Halls entrance matched all 320 × 240 pixels of the earlier assembled run.

The mixer advanced 21,533,184 stereo frames between the Rat Race entry and exit samples. The cartridge issued all 13 expected room music starts, and all 1,522 sound-effect requests matched the previous cartridge run, including the 25 pickups. Frame pacing remains below target. Across 133 measured intervals, 89 fell below 30 fps. All 15 intervals wholly within RBOSS fell below target, with a median of 17.93 fps and a minimum of 11.93 over inputs 35,093–35,213.

### Perfect Temple through the ending and final map

A single ares New Game earned all 84 Temple treasures, followed the ordinary map through all nine stages, played all 1,530 ending pictures and returned to Halls results and the ninth map slot. The replay used 437,467 controller inputs and matched the host at all 1,763 scheduled checkpoints. Halls finished in WSTART at input 34,842 with 32,000 stage points, 18 treasures, 90% health and one hat. The last ending picture was presented at 101.933 seconds and the stereo cursor reached 102.002. The restored results retained the same points, treasure and hat count.

All nine entrance framebuffers and seven of the nine results captures matched the earlier recovery-enabled New Game pixel for pixel. The two Lair routes use different controller tails, and the Spikes runs earned different treasure totals. The 167 room music requests matched all nine route references. The gameplay mixer submitted 239,094,784 stereo frames, reporting zero clipped samples, underruns and mismatches among 329,728 audited samples. The effects system also reported 226 voice replacements and nine rejected requests. Halls alone matched all 966 sound-effect requests from the earlier cartridge. Its 112 measured gameplay windows had a median of 31.15 fps, with 20 below 30 and a minimum of 25.29 in MROOM.

The replay cartridge SHA-256 was `6aa84697a659d3ebf75bd5d704c4a20df14ec2b1e7e760c69fced5eadbaf865d`. This build predates the new ending-audio queue drain. The revised production cartridge shares its exact movie and soundtrack. Its earned-exit transition check remains separate. [Ending playback change](../ending/RESULT.md#playing-the-soundtrack-through-the-final-black-picture)

### Lower Cat Caves route into normal Lair on ares

The assembled lower-cave cartridge completed Temple in 27,246 inputs and Cat
Caves in 55,849. All 110 scheduled Temple states and 225 Cat states agreed
with their respective host routes. Cat collected the three lower-cave coins,
used the rising platforms and returned through CURVCAVZ. At ENDIT the run
had 74/88 treasures, 68,400 stage points, 0.40 health and three hats.
The cartridge then loaded Lair through its normal entrance, ASTARTT. Its
first 320 × 240 gameplay picture matched every RGB pixel of the independent
full-campaign cartridge's Lair entrance. The first five scheduled Lair
states through input 1,000 also matched. This check covers the lower-cave
integration cartridge. The falling damage difference from the Mac on this
route remains visible in the earlier lower-cave comparison.

The same uninterrupted ares run subsequently finished Lair in UNDONE and entered Dragonfly in WENTER. All 193 scheduled Lair states matched the independent host trace across 47,863 inputs. Lair ended with 20/129 treasures, 20,700 points, full health and three hats. Across Temple, Cat and Lair the checker matched all 528 scheduled states. The mixer delivered 72,470,016 stereo frames with zero underruns or clipped samples. All 145,408 audited cached samples matched.

### Normal Lair and Dragonfly with first-person strikes enabled

The host built from the integrated cartridge source cleared both stages using ordinary controller input from their normal entrances. Lair reached UNDONE after 49,220 inputs with 21,700 points, 18 treasures, full health and three hats. Max raised his view before striking the fuse guard and released the first horizontal rope on its rising swing before catching the vertical rope. Dragonfly reached WATEND after 60,238 inputs with all 60 treasures, 54,500 points, 0.60 health and one hat. Max fought the GUN guard at a distance, waited for SPIKE5 to rise and centered himself on SPIKE4 before the exit jump.

The published fixtures `fixtures.lair_opening_landings` and `fixtures.dragonfly_opening_perfect` each reproduced their complete input stream and gameplay CSV on a second host run. These routes are included in a separate assembled Android replay from New Game. The earlier nine-stage desktop replay remains the completed cartridge reference.

### Android entrance pictures through Rat Race on the corrected ending build

The uninterrupted Android New Game reached normal Rat Race entry after seven clears. Through Spikes, the cartridge matched all 1,471 scheduled host gameplay samples, 142 room music requests and 320 pickup sounds across 365,251 inputs.

At the first input of each stage, the Android cartridge and the earlier desktop ares campaign capture differed at the following numbers of RGB pixels out of 76,800. Temple differed at 8,361, Cat Caves at 45,176, Lair at 52,780, Dragonfly at zero, Monkey at zero, Circus at zero, Spikes at 67,404 and Rat Race at 11,095. The Spikes captures show the same skull-lined passage and initial HUD values. Max’s legs appear in the Android foreground, and the ceiling-to-wall boundary sits higher in the picture. These figures compare different builds on different emulators. The same-ROM desktop comparison is pending.

For Dragonfly, the independent native Mac entrance comparison located the ceiling edge within 0.125 cartridge rows, with a maximum difference of 2.14 levels in the sampled ceiling and wall RGB channel means.

### Spikes entrance against the original Mac view

An automated native run entered INCOME directly with neutral controls and captured every presentation through the first ten gameplay ticks. Frame 67 was the first gameplay picture. After cropping the native 204 × 128 gameplay viewport and scaling it to 320 × 240, the gold opening at the far end of the shaft started on row 101 in all 17 center columns. The corrected campaign's Android entrance matched row 101 in all 17. The earlier desktop campaign capture put the same edge on row 110. This measures one architectural feature. The native picture also shows an asymmetric leg pose, with one boot extended farther into view. Both Android boots appear at similar heights.

Run `python3 n64/tools/check_spikes_opening_view.py NATIVE_FIRST_GAMEPLAY.ppm CARTRIDGE_ENTRANCE.png` on private captures. The measurement allows two cartridge rows, equivalent to about one native viewport row. The corrected Android capture passed and the earlier desktop capture failed by nine rows.

A second native INCOME run recorded the cached player joints. Across eleven sampled states Max’s legs used MNTFALL at 24 animation frames per second. His arms used ARMSROPE. The portable sampler reproduced all 352 local joint samples, including 99 leg joints, with maximum component error 0.000000566. The first-person renderer now selects the falling leg animation during the authored downward Spikes entrance. Before and after diagnostic ROMs built with identical level data and controller inputs. The rendered pose comparison is pending.

### Native leg poses at all eighteen ordinary and bonus entrances

Headless Mac direct-entry runs captured the first eleven neutral gameplay states in all nine regular stages and all nine bonuses. The assembled ROM's player animation bundle reproduced all 6,336 sampled native joint transforms, including transition blends. The maximum component error was 0.000000626. For each private run, use `check_animation_reference.py NATIVE_CAPTURE STAGED_T1/player --probe ANIMATION_PROBE --stride 1 --blended` to compare the cached joints at their observed clip frames.

All seven regular stages with a downward-facing entrance selected MNTFALL at 24 fps. The downward openings in bonus stages 5, 7 and 9 did too. In Halls the first native gameplay picture shows one boot extended over the shaft. The previous Android entrance shows the shaft without the legs. Across the three center samples at columns 156, 160 and 164, the bright square at the bottom occupied rows 113–130 in the scaled native viewport and 114–131 on Android.

The renderer now selects the falling leg clip while Max descends during an authored downward entrance. The existing player state ends this behavior on support, a jump, swimming or a rope. The rebuilt assembled diagnostic passed the 2,745-file cartridge audit. Joint sampling verifies the animation data. A rendered comparison on the rebuilt cartridge is still needed to verify the visible pose.

On virtual Android the ten-input before-and-after Spikes diagnostics produced identical first-draw pictures, including the two level boots. The foreground still differs from the native first gameplay picture. Both short diagnostics stopped before the full factory-exit gate. This experiment provides a frame comparison only.

The paired Spikes pictures exposed a pose-selection error. On input 1 the host moved downward at 0.159992 units per second. Its single collision normal pointed down (Y = −1), so the authored entrance fall was still active. The general contact flag also read as grounded. This caused the standing pose to take precedence over the falling animation on that draw.

The renderer now suppresses standing and walking legs during the active downward entrance fall. Private host replays of ten neutral 16 ms inputs at all eighteen entrances found this state on all 100 updates across the ten downward-facing entrances. The original Mac used MNTFALL throughout the sampled openings in each case. Five stages had contact during the fall: Lair, Spikes, Rat Race and bonuses 5 and 9. The corrected Spikes diagnostic and its predecessor contain byte-identical game assets and input data. Rendered confirmation is pending.

The virtual Android framebuffer confirms the change on the first Spikes draw.
Both earlier diagnostics showed level boots. After correcting the ceiling
contact case the right boot extends over the gold opening as it does in the
native Mac picture. Its tip reaches row 101, compared with row 103 on Mac
and row 124 in both earlier diagnostics. The gold lintel remains at row 101
in all 17 checked columns. Of the 76,800 pixels, 7,123 changed from the
previous Android diagnostic, all within columns 88–238 and rows 101–219.
Run the same opening-view checker with `--require-fall-pose` to also check
the boot within two rows. The earlier pictures fail this pose check.

### Cat Caves hallway frame rate on virtual Android

On the screenshot-free campaign replay, three consecutive timing windows in CCBHALLZ measured 9.93, 9.88 and 9.30 fps (inputs 5,366–5,659). A host visibility probe replayed the recorded player positions, yaw and pitch with zero camera roll. On every input in those windows it selected CCBHALLZ, CURVCAVZ and BLOW2Z. The converted meshes contain 43, 50 and 260 draw triangles respectively. At inputs 5,932–6,244 in CURVCAVZ, the Android run measured 31.35 fps and the host probe selected an average of 55 room triangles per input. The visibility counts precede the cartridge's mesh bounds check and exclude actors and particles. [Earlier native fireball observations in this hallway](../continuous-particles/RESULT.md#stationary-native-holds-reproduce-growing-hidden-products)

To distinguish room shading, simulation and graphics completion costs, two private profiling cartridges start Cat Caves with the same ordinary input recording as the campaign. Their recordings end at inputs 5,365 and 5,659. The filesystem checks verified all 197 files in each cartridge against staging, including the first-person player assets. Cartridge gameplay parity and section timings are pending.

### Cat Caves and Rat Race entrance landmarks against the native Mac

The corrected-ending Android replay supplied the first gameplay pictures from SEEYA and WELCOME (frames 37,889 and 182,693). The comparison crops the original Mac viewport to 204 × 128 and scales it to the cartridge's 320 × 240. The Android captures predate the first-person falling-leg fix.

| Landmark | Native Mac | Virtual Android | Difference |
| --- | --- | --- | --- |
| Cat Caves gold square at the bottom of the shaft, inclusive bounds | (158, 114) to (168, 125) | (159, 115) to (168, 125) | At most one pixel on each edge |
| Cat Caves gold square, mean RGB of detected pixels | (125.45, 84.41, 30.00) | (81.85, 55.64, 20.00) | The cartridge square is darker on all channels |
| Rat Race lower edge of the lit end wall, nine center columns | Rows 138–142 with one 16 ms look-up input | Rows 138–140 | Zero to two rows per column |

The Cat Caves recording starts with neutral controls. Rat Race starts with look-up held (input mask 0x0080). Comparing Rat Race against the neutral native entrance initially placed the cartridge edge seven to ten rows too low. A separate original-game direct entry held Page Up for one 16 ms simulation update after two neutral startup updates. Native pitch reached −1.520531 radians, compared with −1.519735 on the cartridge's first input. The native pictures at presentations 57 and 58 both matched the cartridge edge within two rows at every sampled column. Releasing look-up returned the edge to its earlier position. The native and cartridge foreground legs still differ.

Run `python3 n64/tools/check_shaft_openings.py STAGE NATIVE.ppm CARTRIDGE.png` with `rec` or `christ`. It reports the signed offsets in cartridge pixels; for Cat Caves it also reports the mean color. The two-pixel exit threshold applies to geometry. The images and original-derived measurements used as inputs stay in ignored build directories.

### Cat Caves hallway particle timing

Two Android Cat Caves input-prefix cartridges reproduced all 5,366 and 5,660
respective host gameplay states with zero measured position error. Subtracting
their cumulative section timers over inputs 5,366–5,659 gives 15.424 seconds
of elapsed guest time for 294 inputs and 147 draws. Particle simulation
accounted for 4.534 seconds. Scene drawing accounted for 6.045 seconds of the
6.970 seconds spent inside the full draw routine. The graphics busy counter
reported no valid readings.

A separate host replay counted 48,210 passive particle substeps across that
interval. None enabled environment or body collision. A private implementation
that bypasses contact-plane storage and velocity projection when there are no
contacts reproduced the gameplay and entity trace through input 5,659 byte
for byte. Its particle trace matched all 24,231 active-particle records in the
prefix, as well as emitter clocks and population counts. The paired cartridge
timing test is queued before changing the production physics path.

The same private particle change also passed the complete standalone Temple
route, all nine regular routes (435,510 inputs) and all nine bonuses (24,686
inputs) with the rebuilt sprite assets. Each regular-stage gameplay trace
matched the uninterrupted per-stage reference at every tick. The SHA-256 of
each full bonus gameplay trace matched the baseline simulator, and twelve
earlier bonus saves reproduced their reference tails. These are host gameplay
checks. Particle-by-particle comparisons cover the Cat Caves prefix above.
The emulator timing comparison remains pending.

### Earned Lair entrance on desktop and Android

The ares New Game replay reached ASTARTT through the normal Temple and Cat
Caves exits. Temple cleared after 75,739 inputs with 84 treasures and 61,450
points. Cat Caves cleared after 44,777 inputs with 29 treasures and 41,900
points. All 485 scheduled states across those two stages, all 50 room music
requests and 128 pickup sounds matched the host checks. Lair's first input
matched its fresh-stage host state, with full health, three hats and zero
stage score. The five 320×240 RGB images at the Temple entrance and exit,
Cat Caves entrance and exit, and Lair entrance matched the earlier virtual
Android campaign pixel for pixel. The two replay cartridges have different
hashes and both predate the latest entrance-pose update.

On the first native Lair gameplay picture (presentation 56), the two sloping
wall-to-floor boundaries agreed with the cartridge within two rows in all
eleven sampled columns outside Max's legs. A five-row shifted image failed
in every column. The foreground pose differed on both emulators. The first
solid red fabric on the left and right legs appeared at rows 191 and 122 on
the Mac, versus 161 on both cartridge legs. Run
`check_shaft_openings.py un NATIVE.ppm CARTRIDGE.png --require-fall-pose`
to include these two landmarks. The native same-image control passed all
thirteen measurements. A fresh ten-input Lair diagnostic using the current
renderer and rebuilt assets passed its 183-file cartridge audit. Its Android
image check is queued.

### Lair exit and Dragonfly entrance across emulators

The assembled ares replay from New Game continued through all 49,242 Lair
inputs. All 198 scheduled Lair checkpoints matched the host. The boss exit
awarded 22,700 points with 20 treasures, three hats and full health. Both the
exit picture and the first Dragonfly WENTER picture matched the earlier
virtual Android campaign pixel for pixel. These bring the cross-emulator
entrance and exit comparison to seven pictures. The mixer advanced
29,142,016 stereo frames across Lair, with 14 room-music events and 32 pickup
events matching the reference.

Lavalord's room missed the 30 completed-fps target in every interval that
began and ended inside HBOSS. The 45 ares intervals had a median of 22.13 fps
and a minimum of 19.57. The earlier Android replay with screenshot capture
disabled measured 50 intervals, a median of 20.04 fps and a minimum of 17.55.
The minimum Android interval covered inputs 39,141 to 39,316. These intervals
have different endpoints on each emulator.

### Dragonfly exit and Monkey Madness entrance across emulators

After the normal Lair exit, ares played all 60,238 recorded Dragonfly inputs
and entered Monkey Madness. All 242 scheduled checkpoints matched the host
through WATEND. Max left with all 60 treasures, 54,500 points, one hat and
60% health. Eight room-music events and 72 pickup-sound events matched the
stage reference. The mixer advanced from 94,866,432 to 129,056,768 stereo
frames. Both 320 × 240 pictures, at the Dragonfly exit and Monkey entrance,
matched the earlier virtual Android campaign pixel for pixel. Nine entrance
and exit pictures have now matched since New Game.

Ares recorded 212 complete pacing intervals in Dragonfly, with 101 below
30 fps. Within WRITE, 30 of 32 intervals fell below 30 fps and the median
was 22.35. The minimum of 16.34 fps spanned inputs 5,897–6,060. On virtual
Android with screenshots disabled, 36 of 38 WRITE intervals fell below
30 fps. The median was 18.445 and the minimum was 13.17 over inputs
5,953–6,085.

To repeat all nine picture comparisons while the campaign is still running,
use `python3 n64/tools/check_campaign_entrance_frames.py REFERENCE_LOG
REFERENCE_FRAMES CANDIDATE_LOG CANDIDATE_FRAMES --through-entrance platter`.
The checker pairs the images by stage, entrance or exit, and input number.
Each log supplies its own frame numbers. A control image with one altered
pixel reported the exact pixel and bounds.

For a completed run, use `--all-transitions` to include the last Halls exit
picture. This mode requires all 18 ordered receipts and reads to the end of
each log, rejecting a missing exit or a second run appended to the first.
The normalized and raw virtual Android logs mapped to the same 18 captures.

### Normal Monkey exit and Circus entrance on the desktop replay

Ares completed all 45,117 Monkey Madness inputs from the earned INAPE entry.
All 182 checkpoints matched the host through GONER. Max had 18,600 points,
19 treasures, one hat and 40% health at the exit. The 19 room-music events
and 26 pickup-sound events matched the host reference. The mixer advanced
23,546,368 stereo frames across the stage. Of 145 complete timing windows,
25 fell below 30 fps. The slowest measured 23.11 fps at inputs 8,361–8,593
in HUBEAST.

The Monkey exit and normal Aztec Circus entrance brought the cross-emulator
comparison to eleven complete pictures with zero changed pixels. The older
assembled Circus picture also reproduced the missing bright pearls found on
virtual Android. The camera-facing diagnostic improved those centers and
their visible area. See the [Mac and Android pearl measurements](../aztec-circus/RESULT.md#area-and-color-of-the-four-bright-pearl-centers).

The current Lair entrance diagnostic on virtual Android placed the left
and right trouser landmarks at rows 193 and 125, versus 191 and 122 on Mac.
The previous cartridge had both at 161. The three-row right-leg offset
still exceeds the two-row comparison tolerance.

The desktop replay subsequently cleared Halls at input 34,842. It reached
ending frame 1,529 and soundtrack position 102.002 s, then failed the
audio-drain check with one buffer remaining. Its log recorded the final
Halls picture number but did not produce that PNG. This older revision
therefore cannot confirm all eighteen pictures or the return to the map.

All 1,755 reference checkpoints across the 435,510 ordinary controller
inputs passed, together with 170 music requests and 373 pickup sound
events. The seventeen available pictures, from Temple entry through Halls
entry, matched the virtual Android campaign pixel for pixel.

### Matching the native falling animation clock at two entrances

The first native Lair and Monkey Madness physics updates each lasted
33.333 ms. Native joint telemetry placed the Lair leg animation MNTFALL
at frame 0.80 of its 24 fps clip. The earlier cartridge pose diagnostic
took a 16 ms opening step, equivalent to frame 0.384. Comparing these two
pictures therefore includes a difference in the animation clock.

Two additional diagnostics use the first ten measured native step durations
and neutral controller input. In both stages the freshly built portable host
matched the native room at every step; the maximum absolute difference in
any reported position coordinate, yaw or pitch was 0.0000005. Both private
ROMs include the playable renderer and passed their cartridge asset audits.
These traces establish matching camera inputs for the pending Android image
checks. The first Lair comparison's three-row right-leg discrepancy remains
open until that image is measured.

### Controller changes between campaign checkpoints

The revised desktop ares cartridge cleared Rat Race and entered Halls from
New Game. Across the first eight stages, all 1,614 scheduled checkpoints,
155 music requests and 345 pickup sounds matched over 400,668 inputs.
All 17 transition pictures through Halls entry matched the same cartridge
on virtual Android at every pixel.

Between those checkpoints, the engine logs each change to the held buttons
with Max's position, heading and stage clock. Run
`python3 n64/tools/check_chain_input_changes.py TRACE_FOLDER LOG` to compare
those lines, in order, against the staged controller recording and host
simulation. The check uses interior inputs. The stage checkpoints cover the
entrance and exit, where the menu can change the last held buttons.

Virtual Android matched all 137,416 interior changes across the nine stages,
including 21,200 in Temple. Desktop ares matched all 122,275 changes through
Rat Race (`--through christ`). Altering a Temple button in a copy of the log
failed at the first changed input. These replays exercise ordinary controller
actions at a fixed simulation step. Physical input latency remains unmeasured.

### Revised full replay through Halls and the last movie frame

The paired desktop ares run cleared all nine stages from New Game. Across
435,510 inputs, all 1,755 checkpoints, 137,416 interior controller changes,
170 music requests and 373 pickup sounds matched the reference. It presented
the last movie picture (frame 1,529) and reached soundtrack position 102.002 s.
The software audio queue fell from eight buffers to one and stayed there
through the deadline. The diagnostic stopped before restoring the results.
The eighteenth transition picture is captured after that restore. The first
seventeen matched virtual Android. Virtual Android independently drained the
same cartridge to zero and returned to the map.

The next candidate submits one silent buffer behind the last soundtrack
buffer. FIFO order makes retirement of the soundtrack observable even when
the SDK still counts the last buffer. The diagnostic reports total buffers,
whether silence was submitted and remaining soundtrack buffers separately.
A host queue model covered an empty queue, ordinary completion, a retained
final queue entry and two genuine stalls. The focused movie and full campaign
cartridges built. Focused desktop and virtual Android playback are queued.

The focused return test cold-loads a private copy of the earned Halls Pak
and plays the final 50 inputs before the movie. The latest build passed its
2,746-file asset audit and is queued on both emulators. For a full campaign
run, `check_chain_audio.py --require-tail` verifies final FIFO occupancy,
the silence submission and the soundtrack remainder. A retained soundtrack
buffer, a missing observation or a duplicate observation fails the check.

With the first native step duration, the Lair shaft floor stayed within two
pixels on all eleven columns, and the two trouser boundaries differed by +2
and −1 rows on virtual Android. The previous three-row discrepancy is within
the two-row tolerance in this capture. In Monkey Madness the tile edges
differed by 0, +1 and 0 pixels. Its interior still had mean absolute RGB
errors of 86.98, 59.14 and 19.53 levels.

### Revised full replay from New Game into Cat Caves

Desktop ares cleared the 75,739-input Temple route and entered Cat Caves.
All 304 scheduled Temple states, 31 music requests and 91 pickup sounds matched
the reference. Temple's entry and exit pictures matched the earlier Android
campaign pixel for pixel. The Cat Caves entrance differed at 7,547 of 76,800
pixels. The earlier Android and desktop captures had the same empty foreground.
The revised desktop capture shows Max's legs as he looks down the shaft.

In the original Mac reference, presentations 44–48 were black and presentation
49 showed the legs. Against that first visible view, the revised desktop ROM
showed 7,078 colored fabric pixels and the native frame showed 7,007. Their
intersection was 6,275 pixels and their union 7,810 (80.35% overlap). The same
test detected zero foreground fabric pixels in the earlier Android picture.
Pass `--measure-cat-legs` to the `rec` shaft checker for this measurement. It
uses red excess over green and blue within the foreground, excludes the gold
floor tile and applies a 5×5 median filter. The fabric measure excludes the
dark boot. The tile's mean absolute RGB error remained 47.14, 29.89 and 9.57
levels across its 56 interior pixels. Same-revision Android parity is pending.

### Revised New Game replay through Cat Caves into Lair

The same desktop replay finished Cat Caves at ENDIT after 44,777 inputs
with 41,900 points, 29 treasures, three hats and 70% health. It entered
playable Lair at ASTARTT through the map. Across Temple and Cat, all 485
scheduled states, 26,896 interior controller changes, 50 music requests
and 128 pickup sounds matched the host reference. All 1,957 Cat sound
requests matched the previous desktop campaign, including gain and pitch.
The Cat result screen also matched the previous desktop image pixel for pixel.

Cat's median was 31.12 fps and 36 of its 148 timing windows fell below 30.
The slowest was 13.96 fps in CCBHALLZ at inputs 5,553–5,693. In the first
Lair picture, all eleven shaft-floor landmarks were within two pixels of
native presentation 56. The two trouser landmarks were two and three pixels
lower. This ordinary campaign uses a 16 ms first input; the separate
native-timed entrance test uses the original first update duration.

### Revised New Game replay through Lair into Dragonfly

Desktop ares completed normal Lair in 49,242 inputs with 22,700 points,
20 treasures, three hats and full health at UNDONE. The earned map entered
WENTER and accepted movement in Dragonfly. Across the first three stages,
all 683 scheduled states, 41,394 interior controller changes, 64 music
requests and 160 pickup sounds matched the host reference. The Lair exit
and Dragonfly entrance images matched the preceding desktop campaign at
all 76,800 pixels each.

The revised Lair run logged 2,193 effect requests. The earlier run's 2,192
requests all matched in order, including gains and pitch. At tick 6,114 the
new run also started the looping LAVAPOOL sound for object 228. The log
records four animation sounds on the preceding tick; it does not identify
the cause of the additional start. The complete Lair median was 29.35 fps.
The boss room had 41 consecutive windows below 30 fps, covering inputs
38,543–48,597. Its median across 42 whole-room windows was 23.95 fps.

### Dragonfly clear and the first Monkey Madness picture on the revised replay

The continuous ares New Game reached WATEND after 60,238 Dragonfly inputs,
with 60 treasures, 54,500 points and one hat. The map opened Monkey Madness
in INAPE. Through four stages, 229,996 inputs produced 925 matching scheduled
checkpoints and 61,198 matching controller changes. The music and pickup
checks passed for all four stages. Within Dragonfly, all 2,918 sound requests
matched the preceding desktop replay, including order, gain and pitch.

The Dragonfly exit pictures matched at all 76,800 pixels. At the Monkey
entrance, 7,878 pixels differed. The revised picture shows Max's extended
boot and bent leg above the shaft, both visible in the native Mac reference.
On those changed pixels, mean absolute red, green and blue differences from
the Mac fell from 8.63, 9.31 and 8.77 to 6.13, 4.89 and 3.50. The far tile
still has the earlier brightness discrepancy in this replay. All 160 packed
Monkey stage files matched the preceding replay. The separate development
mesh has a [focused comparison](../monkey-madness/RESULT.md#lighting-at-the-monkey-madness-entrance).

Dragonfly's median was 30.15 fps across 214 complete timing windows. Of
those, 105 fell below 30 fps. WRITE had a 20.51 fps median over 35
single-room windows and a 14.58 fps minimum over inputs 5,961–6,106.

### Normal Circus entry on the revised ending-audio replay

Desktop ares cleared Monkey Madness in 45,117 inputs with 19 treasures,
18,600 points and one hat. The map opened Circus in FIVEJUMP. Through five
stages, all 1,107 scheduled checkpoints and 72,454 logged controller changes
matched across 275,113 inputs. All 1,254 Monkey sound requests matched the
preceding desktop run. The Monkey exit and Circus entry pictures were
pixel-identical to that run. Monkey's median was 31.16 fps across 144
timing windows, with 12 below 30 fps.

At the earned entrance the older replay cartridge still showed zero of the
four bright pearl centers visible on the Mac. Reading the packed files from
the private Android download at `230a198` showed that all 192 Circus stage
files matched the focused production cartridge that drew all four within one
pixel per axis of the Mac. The same 192 files matched the clean `a25d2a3`
campaign. The ending-audio replay used an earlier objects.bin and a separate
controller recording. A direct screenshot of the download at this earned
entrance remains open. [Circus image measurements](../aztec-circus/RESULT.md#area-and-color-of-the-four-bright-pearl-centers)

### Revised New Game through the ending on ares and Android

The same fixed-input cartridge cleared all nine regular stages from New Game
on desktop ares and virtual Android 15 with the ParaLLEl RSP. Each run passed
435,510 ordinary inputs, 1,755 sampled states, 137,416 controller changes,
170 music requests and 373 pickup sounds. All 18 stage entrance and exit
pictures matched across emulators at every RGB pixel. Each run presented all
1,530 ending pictures, drained the soundtrack, restored the 32,000-point
Halls result and returned to the map. The final FIFO observation distinguished
one submitted silent buffer from zero remaining soundtrack buffers.

The ares mixer reported 236,973,056 stereo frames, zero underruns and zero
clipped samples. The Android capture run reported 232,306,176 frames, 18
underruns and zero clipped samples. Its clean-audio gate failed. A paired
Android run disables the 18 serial picture dumps while retaining the forced
draws, game data and RSP selection. The comparison build with dumps enabled
reproduced the original linked ELF byte for byte. The packed ROM symbol
table differed in size. The no-dump result is pending.

In the capture log, every one of the 18 starvation reports immediately
followed the end of a serial framebuffer dump. In the no-dump comparison,
the first stage cleared and entered Cat Caves with zero starvation reports
through the transition. All 304 sampled Temple states, 31 music requests
and 91 pickup sound events matched the route over 75,739 inputs. Between
its first and last input, Temple mixed 39,872,000 stereo frames without
the dumps and 39,882,752 with them. The full nine-stage no-dump mixer
result is still pending.

The no-dump run subsequently finished all nine stages on virtual Android.
All 435,510 inputs, 1,755 sampled states and 137,416 input changes passed.
The mixer produced 232,155,648 stereo frames with zero underruns, zero
clipped samples and zero mismatches in 319,488 audited samples. The ending
presented all 1,530 frames and drained all eight outstanding soundtrack
buffers before the final map. The last queued buffer contained silence.
These results use the ParaLLEl RSP in the full-route diagnostic. The
download's CXD4 comparison uses the playtest data described below.

### Campaign data in the Android playtest download

The earlier ending replay and the 230a198 interactive campaign share 2,719
identical game files. The download has 17 revised object tables across
regular stages, alternate entrances and bonuses. The earlier replay also
carries nine controller recordings. This difference matters at the Circus
entrance, where the newer object table supplies camera-facing pearls.

A new fixed-input cartridge built from the clean 230a198 source uses all
2,736 game files from the campaign ROM in Downloads. Comparing their
DragonFS entries gave identical bytes for every path. Its nine additional
files are the ordinary controller recordings. All 38 shared object files
matched the interactive clean build byte for byte after stripping debug
information. The test links the campaign replay entry point.

On the host, the 230a198 simulator ran the nine regular stages separately
from their ordinary entrances with these assets. Every recorded gameplay
state matched across 435,510 inputs, including Temple's 84-treasure finish.
The nine bonus routes collected all treasures and finished with their
expected scores over 24,686 inputs. The continuous Android replay of this
cartridge is queued with the private playtest's CXD4, Angrylion and cached
interpreter settings. Its Circus entrance capture and ending remain pending.


## December 2, 2026: Cat Caves route restored on current main, and the remaining 14 treasures

**Route restored.** On current `main` every Cat Caves treasure route except
the release `shaft-camera` route had stopped working. `git bisect` (each step
converting Cat with that commit's tools) found the first bad commit:
`ad94519` *Keep the authored shaft entrance view until Max lands*. That is an
intentional native-matching camera change; the routes were tuned to the earlier
view. Two route changes in `46781ea` restore `lower-cave`:

- RPPUSHZ: routes that collect the first key further east reached the blade
  doorway against its edge at x 62.03. Step back to x 61.70 when that happens.
- BALLY: the treasure routes now launch for the first balloon handle from
  x 170.60 (`CatCavesPipePearls.balloon_launch_x`). From 170.48 they fell about
  0.08 units short. The balloon was at the same place on both runs.

`lower-cave` again clears ENDIT with **74/88**, 68,900 points and zero deaths
(55,480 inputs). `shaft-camera` inputs are byte-identical to before.

**The 14 missing treasures** (`sim_feedback.py` now lists them when a route ends):

| Room | Count | Positions (sim) | What is needed |
| --- | --- | --- | --- |
| SCHNOZRZ | 4 | x 129.71, y 41.44, z 268.73–274.73 | Behind John's Wall (`ID bhstat`). See below |
| BUNCHALZ | 5 | (85.85–89.33, 26.37–33.37, 345.77–351.09) | Not yet investigated |
| CHURLZ | 4 | (93.66, 38.19–41.09, 346.60–354.34), (102.73, 41.09, 312.34) | Cart room; the cart route takes 14 of 18 |
| STALFALZ | 1 | (88.56, 35.39, 255.19) | Not yet investigated |

**SCHNOZRZ mechanism** (from `SCHNOZRZ.RAT`, `SHNZONE.OAT`, `SHTAZONE.OAT`,
`JOHND.OAT`, `WALL.OAT`): jumping on the third pedestal's pillar enters
`szone`, which enables the four `GEMS`, topples the pillar (`DSINK`) and
knocks the head (`STATHEAD`, a movable sphere of radius 0.348) off the north
statue. The headless statue "John" (`bhstat`, a 2.5 × 2.4 × 0.7 slab whose
top is at y ≈ 42.2) carries `stazone`, whose only activator is `stathead`:
when the head's centre reaches x 126.78–127.18, y 42.15–42.87,
z 272.55–273.17, John and John's Wall rise 0.9 units on their paths and open the
gem corridor at x 129.7. In the portable host the head lands at
(124.80, 41.04, 285.61) on the north walkway. The room is a ring of walkways
around a pit (north z 282.4–286, west strip x 115.5–118.5, south z 272.9–276), so
the head must travel about 27 units around the pit and end up on top of John,
1.5 units above the walkway. A first push controller fell into the pit. Next:
watch the original game in this room with the native feedback driver to see
where the head lands and how it reaches John, then reproduce that.



### December 2, 2026 (later): 81/88 with the `bunch-coins` route

`bash scripts/n64/live_cat_route.sh CONVERTED/rec RECORDING LABEL bunch-coins`
clears ENDIT with **81/88**, 73,900 points and zero deaths on current `main`
(host, fixed 16 ms clock). Changes on top of `lower-cave`:

| Room | Treasure | How |
| --- | --- | --- |
| BUNCHALZ | two mid-shaft coins (y 26.37) | Climb the lower rope to y 27.4, face the coin, let go, then steer back and catch the same rope before the floor. Landing costs about 0.12 health and the floor's Tony (`ID DWT`) hits once a second; fighting it costs about 0.3 |
| BUNCHALZ | key-shelf coin, last orbiting pearl | Jump at x 85.85 beside the key; wait at (85.97, 347.85) on the shelf edge and jump as pearl 11 swings over |
| CHURLZ | pearls 72 and 81 | One extra ride per rail, holding forward 2.55 s (northbound) or 1.5 s (southbound) after the cart trips. The usual 2.8 s ride passes 1.3–2.4 units under them; 1.0–2.3 s northbound flies over |

`lower-cave` and `shaft-camera` inputs are unchanged by the shared edits.

Still missing (7):

- **STALFALZ coin** (88.56, 35.39, 255.19), 3.2 above the floor. Max's jump rises
  1.05. From stalactite 1 (4.3 away) both the host and the original Mac engine
  peak at 34.58 and miss (`cat_caves_native_stal_coin.py`, native run
  `build/native/cat-stal-coin-02` in the merge worktree); from stalactite 3 the
  host falls 1.93 short. The stalactites only fall. No route found yet.
- **CHURLZ end coins** 74 and 83 (y 41.09 at the far end of each rail, local
  `mcoin` at y 4.75, z ±21). The fastest cart arc passes z 312.2 at 38.4. Jumping
  at the ramp lip overshoots to 43–44, hits something at the peak and falls
  into the pit at y 28.5.
- **SCHNOZRZ wall gems** (4): the statue-head puzzle described above.

The two "high coin" cases may need a mechanic not yet modelled. Next step:
drive the original game through the CHURLZ cart ride and compare Max's peak
height with the host.



**Cart speed check.** `cart-log` (`cat_caves_cart_log.py`) traces the
southbound flingy cart (`CHURLERS`) beside Max. They move together from
z 351.77 until the cart reverses at z 339.08 after 1.31 s, with Max at 19.2
units/s. That matches the `bounce` path in `CHURLR.OAT` (amplitude 13.17
covered in pi/2.35 = 1.34 s, arriving at about 2 × 12.7 / 1.34 ≈ 19 units/s).
Max then leaves the cart, rises on the rail ramp from z 337.8 and peaks at 40.13 near z
327. The host cart behaves as scripted; the end coins remain unexplained.
The native Cat route (`cat_caves_wind_return.py`, run `build/native/cat-cart-01`)
no longer reaches CHURLZ on the current native build: Max is at 0.30 health by
the turtle pool and loses a life in CPPUSHZ. Repairing that route is the way to
watch the original solve the high coins and the statue head.



**Original-game check of the statue head** (`cat_caves_native_statue_head.py`,
native runs `build/native/cat-statue-head-0{1,2}` in the merge worktree, direct
Cat start, 8 ms clock). The ordinary route reaches the weapon hall at 38 s and
the statue room through its side door without any key.

- Jumping onto the third pedestal enters `szone` in the original too: the four
  gems enable about 1 s later and the head drops to **(125.12, 41.04, 285.48)** on
  the north walkway. The host puts it at (124.80, 41.04, 285.61), so the port
  reproduces this step.
- The third pedestal then sinks. A bumper throws Max to y 51 and he falls into
  the pit (y 34.1) and dies. Leave that pedestal for the north walkway within
  about 1 s.
- From beside the head, one punch moved it 0.34 units west (to 124.70). The kick
  and second punch did not reach it. The head is heavy (`movable` mass 100), so
  it is moved by walking into it, not by strikes.
- The trigger tests the head's centre point. It must rest on the headless
  statue's top (41.29, 0.6 above the walkway) inside x 126.78–127.18,
  z 272.55–273.17. How the original lifts it there is the remaining question.


- **The gems cannot be reached over the wall.** Staying on the third pedestal,
  the original's bumper throws Max to y 51.3. Steering for the gem corridor, he
  stayed at x 128.014 for the whole flight, 5 units above the top of John's
  wall, and landed on the south walkway at (128.01, 41.20, 273.55) with full
  health (`build/native/cat-statue-bump-01`). The corridor is sealed to full
  height by the room. Only John's Wall rising opens it: its path lifts it
  2 × 0.898 = 1.80, leaving a 1.84-unit gap above the walkway. So the statue-head
  puzzle must be solvable in the original.
- The invisible `shnstop` plate stands at x 127.35 on John's top, spanning
  John's depth (z 272.45–273.09). A head rolling *east* along John's top
  comes to rest at x ≈ 127.0, inside the trigger. So the head is meant to arrive on John's top
  from the west, at John's height. Next: push the head around the ring in the
  original and watch what happens at John's west end.


- **Walking into the head does not move it** in the original
  (`build/native/cat-statue-push-01`): holding forward from its east side for
  6 s moved it 0.02 units while Max slid past along the walkway. Only strikes
  move it, about 0.34 units per punch. Bringing it around the ring would take
  roughly 80 well-placed punches, and the 0.6 step onto John is still
  unexplained. This puzzle needs either that long punch sequence tested in the
  original, or a hint from someone who has solved it. Until then Cat Caves
  stays at 81/88.

**December 2, 2026 (later): punches, pushes and the pillar bumper.**

- The room script settles the bumper idea. `szone` (`SHNZONE.OAT`) enables
  the hidden bumper `Dbump` 1.8 s after Max lands on the third pillar and
  disables it at 2.5 s. It sits at the old pillar top (world y about 42.5, at
  126.67, 280.71). It is the brief launcher that throws Max, not a way to move
  the head. The headless statue's `stazone` is a sub-object of John's body
  (`JOHND.OAT`) and only the head activates it.
- In the original, walking into the head does push it
  (`cat_caves_native_statue_punch.py`, run `build/native/cat-statue-punch-04`
  in the merge worktree). The probe replays `cat-statue-push-01/keys.csv` up
  to the head drop, then takes over. Walking west past the head shoved it from
  x 125.12 to 122.78, and a second approach to 120.40. Four punches from 0.97
  units west, facing south-east, did not move it. The port agrees: `movable`
  has no `SPHERE_PUNCHABLE`, so strikes do not move it, and `push_movable`
  shoves it. The earlier 0.02-unit "push" came from Max sliding past at an angle.
- The head rests against the north wall (z 285.6). Max's radius keeps him at
  z ≤ 285.5, so he can push it only east or west along that wall. A host probe
  (`statue-bump` route, `cat_caves_statue_bump.py`) confirms this and that
  Max survives leaving the third pillar straight for the walkway.
- So the head must reach John's top (0.6 above the walkway) from the west, at
  that height. The likely path is the raised south ledge Max uses at z 275.3,
  but at the walkway corners Max cannot get behind the head. This still needs
  the room's floor heights mapped, or a hint. Cat Caves stays at 81/88.
- **Floor heights.** SCHNOZRZ's 103 collision triangles were read from
  `level.bin`, and the highest upward-facing surface was sampled every 0.75
  units. The whole walkway ring, south ledge included, is flat at **y 40.70**.
  The pit floor is 33.61. The two fixed pedestals are 41.66 (x 121.5–123.9) and
  42.19 (x 126.2–127.6), both at z 276.9–278.3 over the pit. The third pillar is
  a body (DSINK/DANCE). Its path swings its top sideways in x, not toward John.
- John's Wall (`WALL.VRX`) is a thin slab at x 128.55, spanning z about
  272.6–276.1 and 2.54 high. All four gems are east of it, including the one at
  (129.71, 274.73). The corridor floor joins the walkway, but only behind the slab.
- The trigger needs the head's centre at y 42.15–42.87, about 1.1 above the
  walkway. Nothing west of John is that high, so no push path from the
  walkway reaches it. The remaining options are a way to drop the head from
  height (for example from a pedestal at speed) or a mechanism not yet seen.
  The four gems may also be unreachable in the original.



## December 2, 2026: per-stage treasure runner; Rat Race route restored

`bash scripts/n64/live_stage_route.sh CONVERTED/LEVEL LEVEL FIXTURE LABEL [END_ROOM]`
runs any stage's host route at the playable 16 ms clock and lists the treasure
it leaves (`sim_feedback.py` prints `remaining treasure` rows).

**Rat Race.** On current `main` `rat_n64_landings` missed the third fork ramp
in room F. `git bisect` (converting `christ` with each commit's tools) gave the
same first bad commit as Cat Caves, `ad94519`. The camera angle during the
entrance drop changes which rooms count as visible, and the moving blocks over
the third fork ramp (a 98-tick cycle between y 3.42 and 6.42 at x 95.01,
z −26.21) and the VATOR lift start when their rooms are seen. So their phase
shifted, and Max met the descending block mid-jump. The route now waits 1.20 s in
THEREST (`RatPortableOpening.corridor_wait`). 1.04 s misses the ramp; 1.12 s and
1.28 s clear the forks but miss the lift ascent. With 1.20 s the route clears
RATEND with **14/84**, 17,800 points and one death.

Treasure left: VATOR 18, FLOWER 18, RBOSS 12, PURDIE 7, INTOIT 6, SWEEP 6,
F 5, WELCOME 4, SPINDY 3, SHOOT 2, SPIRAL 1.


## December 2, 2026: all 18 VATOR pearls on the Rat Race route

`scripts/fixtures/rat_vator_pearls.py` adds VATOR's pearl column to the
restored Rat Race route. The pearls hang in a vertical line 2 units west of the
ledge the lift reaches. From the ledge Max drops through all 18 (9,000 points,
0.17 health from the fall) and then has to get the lift back.

The room script explains why that was hard. The floor button (zone
`pdbuttz`) counts Max and both weights. The cage zone (`pdvatez`) counts
only the weights. The lift lowers while either zone holds something and rises
when both are empty. The original route clears the first weight off the button
by rolling it west against the wall. Max is 0.5 units wide and the weight 0.4,
and pushes act along the line between their centres. Pinned like that, the
weight can never be pushed again, and one weight alone cannot both lower the
lift and hold it down.

The new route rolls the first weight north instead. A push to z −21.75 parks
it near z −20.45, because it rolls on about 1.4 units. After the drop:

1. With the lift up, the shaft floor is open. Max taps the second weight west
   to the cage centre line (121.4, −21.98). Once the cage is down, the east side
   of the room can only be reached through it.
2. He taps the first weight back over the raised button plate. A closed-loop
   tap routine walks round the weight and pushes harder when it doesn't move.
   The lift lowers.
3. He leaves the button along the south wall and rolls the second weight east
   into the cage, as in the original route. Then he clears the first weight,
   boards the cage, rolls the second weight out and rides up to TOPVAT.

The detour moves the rest of the stage about 37 s later. On the fixed 16 ms
clock a 3.5 s wait after the return lines SWEEP's rods up again. 2.0 s also
works; 1.5, 2.25, 3.0 and 3.75 s miss a beam or the corridor.

`bash scripts/n64/live_stage_route.sh build/n64/campaign-assets/clean-camp/converted/christ christ rat_vator_pearls LABEL RATEND`
clears RATEND with **31/84**, 26,300 points and one death. That is 17 more
than the 14/84 baseline: all of VATOR, minus one PURDIE treasure.

Treasure left: FLOWER 18, RBOSS 12, PURDIE 8, SWEEP 6, INTOIT 6, F 5,
WELCOME 4, SPINDY 3, SHOOT 2, SPIRAL 1.


## December 2, 2026: the 12 RBOSS treasures, and why FLOWER is still open

`scripts/fixtures/rat_arena_ring.py` builds on `rat_vator_pearls`. After
the Boss Rat falls, 12 treasures appear one at a time, about 2 s apart, in a
12-unit circle around the arena centre (151.0, 12.0) on the outer floor. None
are listed before the award, which is why the old route left them all. Max
now follows the circle (radius 11.9) toward each treasure as it appears. A
straight line would cross the island. He takes all 12 in about 25 s, then
returns to the island and the hatch as before.

`bash scripts/n64/live_stage_route.sh build/n64/campaign-assets/clean-camp/converted/christ christ rat_arena_ring LABEL RATEND`
clears RATEND with **43/84**, 32,300 points and one death.

Treasure left: FLOWER 18, PURDIE 8, SWEEP 6, INTOIT 6, F 5, WELCOME 4,
SPINDY 3, SHOOT 2, SPIRAL 1.

**FLOWER (18), not solved.** Each flower holds a ring of 8 pearls and a gem.
The ring (`PEARLIN`/`RPEARL`) circles at radius 1.0, 1 rad/s, at y 3.40,
and the gem sits at the centre at y 4.52. A pearl's pickup radius (0.6) plus
Max's (0.5) is 1.1. So one pass through the exact centre (116.01 or 126.01,
z 7.427) at y 2.95–3.85 would take all 8 pearls and the gem at once.

The flower key (`PETZONE`) tilts the six `GOLD` petals open, then raises
them 4 units. `PETAL.VRX` is chair-shaped. The seat runs from radius
2.66 to 4.49, with Max's centre at y 4.44. The backrest is a wedge from
radius 1.51 (y 4.12) up to a vertical face at radius 2.66, topped at y 6.01:
2.06 above the seat, about twice Max's jump height. Six probe dives from the
petals passed closest to the centre at 1.75–2.15 units while Max was at ring
height. Each time he slipped between petals and fell to the pit floor. That
costs 0.11 health; the route's existing floor-bumper recovery handles it.

What could still work: a start point above y 6 near a centre (the backrest
tops, or the large conch between the flowers at about (121.0, 6.5, 8.9)), or
reaching a backrest top while the petals rise after the key. The probe is
kept outside the tree at `/tmp/mr64-rat_flower_rings.py`.


**F column (5), probe only.** The five treasures hang at (94.35, −20.84),
y −0.08 to 3.76, between the fork ramps. A jump from the first ramp's landing
(91.59, −23.13) toward the column takes 4 of the 5. Max lands on the broad
floor (centre y −2.15), where three `lrat` rats take health at about
0.15/s. Walking back along the floor the key-return route uses (via
(95.1, −29.19) and (81.25, −29.22)) cost the life. A finished route needs to
fight the rats or find a shorter way back to the entry ramp. The probe is kept
at `/tmp/mr64-rat_fork_column.py`.

**INTOIT (6) and PURDIE (8).** Both are `PEARLING` rings: 8 `RPEARL`s at
radius 2.0, turning at 1 rad/s on a frame rocking ±0.25 rad, inside the well
shaft at about (128.2, −51.85). Max only passes them while falling. A pass at
radius 2 between two adjacent pearls (1.53 apart) can take both. So these
need several falls, each timed to a pearl pair, using the bumpers that return
Max up the shaft.




**Halls** (`halls_live_finish`, `wood`): finishes with **18/69**, 32,000 points,
two deaths. Left: FALLING 18, CREPE 8, ARENA 7, FLIP 4, CONMAN 3, GEER 3,
SKIING 3, WHEELS 3, ROUND 2.


## December 2 finish loop — ordinary route checks

The portable host simulator was rebuilt from engine revision `3ef9a36` on
Apple Silicon. These runs used the clean-camp converted assets, a 16 ms input
clock, and the default host body setting. Each final row had campaign state 4.

| Route | End | Inputs | Treasure | Score | Input SHA-256 prefix |
| --- | --- | ---: | ---: | ---: | --- |
| halls_n64_complete via live_stage_route.sh | WSTART | 34,842 | 18/69 | 32,000 | 9e279b8e7c29 |
| temple_live_finish | SEEYA | 27,735 | 8/84 | 12,700 | d02a2ab840cf |
| dragonfly_live_finish | WATEND | 50,399 | 25/60 | 33,500 | 125363ac235a |
| statue-room via live_cat_route.sh | ENDIT | 54,119 | 71/88 | 65,400 | cc25a285a01f |

Halls fell in ROOTER at input 10,440 with the native-timestep fixture. Its
fixed-clock runner now selects the existing live fixture. Both invocations
produced identical input files. Native-timestep callers retain the original
fixture. Temple waited 1.5 s on the first ledge and swept across both plates.
Its route needs the bridge entity observations for the EXIT trigger.
Dragonfly entered BMIKES with 0.01 health on the old route and respawned in
JOINT during the fight. Landing in the PLUNGE pool preserved enough health
to finish.

Cat entered SCHNOZRZ along the walkway used by the lower-cave route.
Aiming at yaw 1.52 and moving the launch point 0.32 units east both failed
at the later LEDHALLZ gap. Moving toward the destination for 0.12 s before
jumping cleared it. The lower-cave route still cleared ENDIT at 74/88 with
the same input file as archived runs 07–10 (SHA-256 prefix 23c2f93e4aca).

On the translated original Mac game in the main worktree at `3ef9a36`,
`cat_caves_native_statue_head.py` passed LTTONY, reached the third pedestal
at stage time 57.92 s, observed the fallen head, and completed its push
sequence at original tick 4,419. Reproduce with `verify_native_feedback.py`,
an empty menu, `--clock-step 8 --guest-args="-wrec.wpr rec" --close-on-stop`
and entity IDs `PLAYER,LTTONY,STATHEAD,BEHEAD,BHSTAT,GEMS`. The private run
is `build/native/finish-dec02-head` in the merge-main worktree. This confirms
the approach to the head. Opening John's Wall remains a separate test.

### Original Mac Cat Caves rail rides, December 2

The native translated game at `3ef9a36` reached CHURLZ from direct Cat entry
with the ordinary `cat-main-door/keys.csv` controller history at an 8 ms
clock step. At the north landing the controller walked through (102.58,
310.27) and (93.66, 310.27), faced south, boarded at (93.66, 313.67), waited
2.8 seconds and held forward for four seconds. The return completed at
original tick 15472. The private run is `build/native/finish-dec02-opposite-track`
in the merge-main worktree.

| Original ride | Peak y (z) | Max's y at nearest horizontal approach to end coin | Coin y |
| --- | --- | ---: | ---: |
| North, x 102.73 | 39.888 (328.454) | 37.125 at z 312.306 | 41.09 |
| South, x 93.66 | 39.734 (337.253) | 37.104 at z 354.307 | 41.09 |

The first ride took five treasures and the return took four. Both missed
their end coin. The host's earlier ordinary arc peaked at 40.13 near z 327.
These two native rides establish the ordinary launch height. Alternate
takeoff inputs and the statue solution remain open.

### Rat Race FLOWER approaches, December 2

From the live host route's earned tick 30427, a south-balcony dive with
0.60 or 0.72 seconds of waiting collected one west-flower pearl. Seventeen
launch phases were tested. The centre gem stayed beyond pickup range.
Three attempts to land on the centre overhang met its underside. A west
floor-bumper launch clipped the balcony with immediate steering. Delaying
the turn until y 2, 3.8 or 5 cleared the balcony and reached y 7.78, still
west of the ring. The next experiment is to board a petal while it rises.
The one-pearl probe ended in the pit and has no full-stage or cartridge clear.

### Halls treasure route, December 2

The 16 ms portable host cleared WSTART with 42/69 treasures, 44,000 points,
one hat and 0.40 health. Jumping along the CREPE crest took its eight
remaining pickups. Braking at the SKIING lip and releasing into the
downhill jump took the full ski line. In FALLING, Max jumped out over the
centre of the shaft and descended through all 13 vertically stacked
treasures. The route took 35,537 inputs, SHA-256
`13a6b4dd3c78ba9db213f0d051bcb2d07301880270b30704a22b85d68c181441`.
A second live run reproduced the complete state trace. Pass
`wood halls_chute_treasure LABEL WSTART` to the standard stage runner
after the converted Halls directory.

Remaining by room: ARENA 7, ROUND 2, CONMAN 3, WHEELS 3, FLIP 4, FALLING
5 and GEER 3. The route has no perfect-cartridge or earned-bonus receipt.

An original Mac statue-head interception also branched from the earned
pedestal at tick 3411. Max reached (124.81, 41.20, 285.41). The head landed
at (125.83, 41.03, 285.56) and stayed there when Max moved toward the pit.
The wall remained closed. This approach did not establish unreachability.

### Three high Cat coins and the Monkey fire ring

The original Mac game collected the high STALFALZ coin on a running jump
from the back of the third stalactite. Replaying the ordinary Cat inputs to
tick 4220 put Max at (87.29, 35.09, 249.71). He backed up to (87.5, 248.9),
faced the coin and ran for 0.56 s before jumping. The treasure counter
increased at tick 4512, at (88.41, 35.60, 254.24). In CHURLZ, adding forward
and jump at tick 14743 of the northbound ride collected the far coin at
tick 14812, at (102.55, 41.04, 313.30). The separate southbound native
trials have yet to collect the opposite end coin.

On the 16 ms host with the player body enabled, the Cat route took both cart
end coins on extra rides and returned to the third stalactite after the third
key. It cleared ENDIT with **84/88**, 76,900 points, three hats, 0.5161 health
and zero deaths. Only the four SCHNOZRZ wall gems remain. The Monkey route
jumped along the rotating top FIRECATC deck, collected all sixteen ring
pearls, defeated Taylor and cleared GONER with **35/113**, 26,600 points
and 0.40 health. Neither stage has earned its bonus yet.

| Route | Inputs | SHA-256 |
| --- | ---: | --- |
| Cat `live_cat_route.sh … high-coins` | 61,313 | `527b2ff5195588c7d0df1a322005dc064d00770eb2b69248518f43dd60142703` |
| Monkey `live_stage_route.sh … platter monkey_fire_ring LABEL GONER` | 47,495 | `6b89e7106863149320fb587deac0fd310a8e200162f5e339aee4e2cd680aef81` |

Set `MR64_PLAYER_OPENING=1` for both. Independent runs reproduced both
full input streams and both complete host traces.

### John's Wall and the perfect Cat Caves host route

On the original Mac game, Max rolled the fallen head west against the north
wall, around the northwest bevel, and past the weapon-hall doorway. Stepping
through the doorway let him get behind the head again. He guided it south
around the second bevel and pushed east along the south wall. The west slope
of John's statue lifted the head into the trigger at x 127.00, z 272.95.
The wall rose about 1.79 units. Max walked under it and collected all four
gems at x 129.71, gaining 4,000 points. Two original 8 ms runs reproduced
the pickups. The second used `cat_caves_native_john_wall.py` with the same
private `MONTE_STATUE_KEYS` approach as the punch probe and ended at tick 9230.

The player-body 16 ms host followed the same solution during a full Cat
clear. `MR64_PLAYER_OPENING=1 live_cat_route.sh … perfect` reached ENDIT with
**88/88**, 80,900 points, three hats, 0.3161 health and zero deaths. The
69,436 ordinary inputs have SHA-256
`ba506b4e9838123c16c759ae28885b1e3c7451d32009cecf6ec190b692e14dfc`.

A separate full Cat run reproduced all inputs and every host state. In Rat
Race, following the west ends of the SWEEP crossbeams gives three pearls.
Jumping and kicking on the approach to the well preserved enough health to
collect the key before the normal checkpoint respawn. The player-body
`rat_sweep_pearls` route reached RATEND with **49/84**, 36,800 points, two
hats and 0.4718 health. Independent runs matched all 36,455 inputs and all
host states. Input SHA-256:
`9ea6844bbd2b3bfba2026dd93511c320f2e30097a5c42940f9bf63af3524bbff`.

### Five normal-stage host treasure routes

Each route reached its ordinary exit on the 16 ms host. Independent runs matched all inputs and every host state. Pass the fixture name below to `live_stage_route.sh`. The Monkey, Circus, Spikes and Lair checks enabled `MR64_PLAYER_OPENING=1`. Halls used its ordinary host configuration.

| Stage and fixture | Treasure | Inputs | Score | Input SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Halls `halls_moving_deck_treasure` | 48/69 | 36,694 | 50,000 | `f26c2906472dd454ac415c255c1824eede68dcb5d9ab703d7d9260aaaf88de54` |
| Monkey `monkey_longpoke_pearls` | 89/113 | 57,320 | 54,600 | `40eff1f04aa3717cbadd86697afbc6f446a443e7c2cb0472c2cc667cc3148a03` |
| Circus `aztec_wind_treasure` | 28/99 | 44,186 | 26,000 | `3c688720ee05b0a5032822ff7630439628335f4aaa75397e78efdfd20468636a` |
| Spikes `spikes_escape_pearls` | 68/109 | 53,032 | 45,000 | `d288d2ee0c75e9e94f807fc88b32f5faaf4080187bb9c2e73efa08c427637569` |
| Lair `lair_shaft_pearls` | 30/129 | 51,175 | 28,700 | `bff07d6c0c846ccc196138ac592dd910348553dce85c080e0027754c565fe8c8` |

Halls collected all six pearls above the CONMAN and GEER moving decks. Monkey rode three LONGPOKE floaters for all 48 rotating pearls and walked the PLATRO beams on the westbound trip. Circus used the wind shaft to descend through both TOBOSS stacks. Spikes walked the upper BEACH row, dropped through all 28 ESCAPE pearls, reboarded the wheel and collected the skull drops. Lair collected eight pearls during the fall into STBHAL2T, swam to both bottom gems and surfaced through the shaft to reach the fuse socket.

### Cat Caves bonus earned from New Game in ares

The fixed 16 ms campaign cartridge started one New Game, finished Temple
with 84/84, continued from the map and cleared Cat Caves with **88/88** in
ENDIT. Cat ended with 80,900 points, three hats, 0.3161 health and no
deaths. The results screen offered Bonus Round. WHIRL finished with
**82/82**, 46,500 points, one hat and time remaining.

| Stage | Controller inputs | Exact host state samples |
| --- | ---: | ---: |
| Temple | 75,739 | 304 |
| Cat Caves | 69,436 | 279 |
| WHIRL | 2,144 | 10 |

The cartridge returned to the Cat map, advanced to Lair and wrote its
first Controller Pak note. A fresh ares process loaded the same 14,216
bytes (generation 1, CRC `19baa61c`). Both processes reported bonus access
mask 3 and perfect bonus mask 2. The cold process saw Cat's best result
at 100 percent and reopened WHIRL with 0/82 and one hat. Both Pak images
matched byte for byte. The host, native Mac statue and ares results each
use their own evidence.

Reproduce with the release player, RDP compatibility and flat room lighting
options and the `bonus2` mode of `scripts/n64/live_campaign_ending.sh`.
Supply the campaign assets, a fresh label, and the completed Temple-perfect,
Cat-perfect and WHIRL host route directories in that order.

## Rat Race perfect host route

Two independent 16 ms host runs produced identical controller recordings and state traces. Max reached RATEND on input 47,838 with 84/84, 58,800 points, one hat, two deaths and 0.4010 health. The input SHA-256 is `c72ce5c6f5b0b28ae51617b4da0d51e1ab38f5a9f1290f152590fe593b178c64`.

The route collects both FLOWER centre gems and all 16 surrounding pearls in two running dives. It crosses both ends of the three SWEEP beams, takes all eight INTOIT well pearls and collects the twelve spawned RBOSS pearls after the boss fight. A centred PURDIE descent keeps the final count at the game's exact threshold. An independent route collected 85 against the displayed total of 84. Rat Race opens GEMBOX (bonus9). Its separate host recording cleared 30/30 in 1,581 inputs with 30,000 points.

To reproduce the main route, set `MR64_PLAYER_OPENING=1` and run `scripts/n64/live_stage_route.sh` with the converted christ directory, `christ rat_perfect`, a fresh label and `RATEND`. The private traces are under `build/n64/campaign/rat-perfect-live` and `build/n64/campaign/halls-bonus-perfect`.

## Cat Caves every-tick cartridge comparison

The standalone ares cartridge replayed all 69,436 normal Cat inputs. All 69,437 states, including the entrance, matched the independent host trace with tolerance zero. Max exited ENDIT with 88/88, 80,900 points, three hats and zero deaths. The comparison covered position, yaw, pitch, room, stage clock, health, score, checkpoint, treasure, hats, deaths and stage state. Streaming the trace allows the complete route to fit in 8 MiB. The diagnostic records the full integer score through the late pickups and the boss award.

Use `scripts/n64/cat_perfect_cartridge.sh` in `build` then `verify` mode with the perfect host directory, staged campaign filesystem and a private output directory. The receipt is `build/n64/campaign/cat-perfect-stream2/parity.json`.

## Monkey FIRSTUP return

Two complete host replays reached GONER with 92/113, 56,600 points, one hat and 0.4000 health. Both state traces and all 58,043 inputs matched byte for byte (input SHA-256 `03d97177510a937d410d2f030b77d0cdb12b73f4f544648288886eccec367049`). After returning from the lava detour, Max drops through the three low FIRSTUP pearls. He jumps from the lowest west ledge to the overlapping east step, then back to the west ledge at the APEFACE doorway. The normal stage fixture is `monkey_firstup_pearls`.

## Halls lower decks host route

Two full 16 ms player-host runs reached WSTART with 59/69 treasure, 61,000 points, one hat and 0.4000 health. All 41,305 controller inputs and both state traces matched byte for byte. The input SHA-256 is `4a563d1a656f574850fecebbe6509215ebf6ce960cd4c07c835094fac99c899c`.

Max drops under the FLIP entrance for four pearls, skirts the paddle supports and climbs the side ramp back to the entrance shelf. In WHEELS he crosses the lower floor, hops onto the far shelf for three pearls, and returns to ride the six moving decks. In ROUND he jumps onto each half of the divider from its own entrance. The FALLING route adds two pearls beside the moving wall. The ten remaining pickups are seven in ARENA and three in FALLING.

Use `MR64_PLAYER_OPENING=1` with `scripts/n64/live_stage_route.sh`, the converted wood directory, `wood halls_lower_decks`, a fresh label and `WSTART`.

## Lair sliding platforms

Two complete 16 ms player-host runs matched byte for byte in both inputs and state trace. Max reached UNDONE with 36/129, 34,700 points, three hats and full health after 51,265 inputs. Input SHA-256 is `1df2d08f24ff3368d60482ef8d57be256b5badcfd9b5cadaa088c4490e5a92cf`.

All six FLATSLIT pearls sit on alternating sides of the normal backward-jump route. Max strafes toward each pearl during the approach and flight, then brakes sideways before changing direction for the next deck. The complete route also collects the ten previously verified shaft pearls. To reproduce it use `MR64_PLAYER_OPENING=1` with `scripts/n64/live_stage_route.sh`, the converted un directory, `un lair_sliding_pearls`, a fresh label and `UNDONE`.

## Halls perfect host route

The normal Halls route reached WSTART with 69/69, 71,000 points, one hat, two deaths and 0.4000 health. The independent driver and fresh player-host build matched on every input and state. The 49,999-input recording has SHA-256 `16ac8dacf4cf2a84771b95c67f9a485d54f9cbec51a7491230b84c51d3d658c7`.

Max clears the upper ski jump and eats both melons, then drops to the lower runway. Its first launch reaches the two ARENA jewels over the narrow ledge. He returns to the runway for a second launch onto the central shelves and jumps back and forth for all five suspended jewels. The west lift returns him to TSQ for the second ski crossing. In FALLING he follows the moving wall, jumps toward the remaining east-side pearls, and crosses back over the divider to the cube exit.

Halls opens ROLLERS (bonus8). The standalone ROLLERS host route cleared 48/48 in 3,952 inputs with 30,000 points. Earned cartridge access still needs verification. Reproduce them with `MR64_PLAYER_OPENING=1` and `scripts/n64/live_stage_route.sh`, using `wood halls_perfect` for WSTART and `bonus8 bonus8_perfect` for ROLLERS. Omit the normal-stage exit check for the timed bonus.

### Spikes WELL and BEACH on the same clear

The 16 ms macOS host reached T2DOWN with 81/109, 52,000 points, two hats and 0.4536 health. A second run on a fresh host build reproduced every input and state. The 53,533-input SHA-256 is `58745bcb9c640cc8821956ed5d47a3b39a8c2f8981e5477565d8f2feec05377d`.

After collecting the hidden key, Max crosses the north WELL shelf for 13 additional pearls. Returning to the maze skull with the brass ring activates the BEACH checkpoint and preserves access to the 13 deck pearls. The ESCAPE wheel retries from its lower opening if a tread drops Max before he reaches the top of the 28-pearl column. Reproduce with `scripts/n64/live_stage_route.sh`, stage `t2`, fixture `spikes_well_pearls` and end room `T2DOWN`.

### Rat Race every-tick cartridge verification

The standalone fixed-clock diagnostic replayed all 47,838 Rat Race controls in ares and reached RATEND with 84/84, 58,800 points, one hat and two deaths. All 47,839 states, including the initial state, matched the independent player-host trace at zero tolerance. Maximum position error was 0. The emulator finished at display frame 23,923. Reproduce with `scripts/n64/perfect_stage_cartridge.sh`, using `build rat` and then `verify rat` on the same private output directory. This verifies the normal clear. The New Game chain separately exercises the GEMBOX offer.

### Monkey UPHEAD, Circus FIVEJUMP and Spikes FUNNEL

The following 16 ms macOS host routes reached their normal exits. Each input recording and complete state trace matched an independent run byte for byte.

| Stage | Exit and result | Inputs | Input SHA-256 |
| --- | --- | ---: | --- |
| Monkey Madness | GONER, 94/113, 58,600 points, one hat | 58,029 | `ba7f563879cd1acb7bc5effd17154dc9b0961ca12b3f905e98a746ac851fb8f8` |
| Aztec Circus | ENDIT, 31/99, 27,500 points, one hat | 45,949 | `811183b19523bf05d5a085d165f3ecb50d2c70579b5354327a8b2712390adccb` |
| Spikes ’n’ Skulls | T2DOWN, 94/109, 59,000 points, two hats | 62,467 | `79f4fd547685fc137777701e9f68df4c6f31db6f6bc99299c46c411b5bdc070e` |

Monkey uses the two upper UPHEAD lifts to jump for both suspended pearls. Circus circles FIVEJUMP for all eight pearls before stepping on the timed pads. Max uses the original launcher checkpoint to regain the upper passage and realigns with the high FLING rope on the return. In Spikes, successive falls through the FUNNEL bumper collect all 16 pearls and return Max to ELBOW. This clear also took one MCWEST pearl.

Use `MR64_PLAYER_OPENING=1` with `scripts/n64/live_stage_route.sh` and fixtures `monkey_uphead_pearls`, `aztec_opening_pearls` and `spikes_funnel_pearls` respectively.

### Halls every-tick cartridge verification

The standalone ares diagnostic replayed all 49,999 ordinary controls and reached WSTART with 69/69, 71,000 points, one hat and two deaths. Its 50,000 states matched the player-host recording at zero tolerance, with maximum position error 0. The success marker was at frame 25,010. Reproduce with `scripts/n64/perfect_stage_cartridge.sh` using `build halls` and then `verify halls` on the same private output directory.

### Spikes side treasures

The fixed 16 ms macOS player host reached T2DOWN with 101/109, 65,500 points, two hats and 0.6726 health. A fresh build matched the full input and state trace byte for byte. Its 67,651-input SHA-256 is `f8aa2523b7bfb68cb507c374b768e16fb90f6041fb94541f2f84de2861378e84`. All eight missing pickups are in MCEAST and MCWEST, four in each.

The route uses the rising WORKS pool for the high pearl, enters the TRAP passage for three jewels and jumps down from the upper HDKEE stair for two more. Diagonal running jumps reach the pearl over the WELL shaft and the far side of the SWITCHD gap. Use `MR64_PLAYER_OPENING=1` with `scripts/n64/live_stage_route.sh`, stage `t2`, fixture `spikes_side_passages` and end room `T2DOWN`.

### Perfect Spikes and the hammer-gallery pearls

The fixed 16 ms player host cleared Spikes at T2DOWN with **109/109**, 73,500 points, two hats, one death and 0.6665 health. After taking the water key, Max enters the four slots in MCWEST on the return trip, then visits the matching slots in MCEAST before dropping through FUNNEL. Each hammer can push him through the pearl at the far end of its slot. An off-center approach lets him return to the aisle without getting stuck above its ceiling. Three full routes achieved the same perfect result. The shortest reproduced every input and state on a fresh player-host build.

With `MR64_PLAYER_OPENING=1`, use `scripts/n64/live_stage_route.sh`, stage `t2`, fixture `spikes_perfect` and end room `T2DOWN`. The 66,013-input recording has SHA-256 `6d4b44bbe588f3d45783962be97ead856968325a1d22f371094cc46b2eff918b`. The standalone FLIPPER bonus also cleared on the player host with 32/32 in 2,851 inputs for 22,000 points. Its input SHA-256 is `600209ea8f4ff39d6d474cecb44e69d61d58912c668fb3539068dec468488807`. The separate ares checks use `perfect_stage_cartridge.sh` with `spikes` and `live_campaign_ending.sh` with `bonus7` for earned access and a cold Pak replay.

### Lair bumper-room rings

The fixed 16 ms player host finished with **56/129**, 44,700 points, three hats and full health. Max collected all 16 BOHALLT pearls on the two bumper circuits and all eight BEGINT pearls by jumping through the rotating ring from the far ledge. Two runs matched every recorded input and state. The 54,164-input recording has SHA-256 `e6028b17148969be50e3c73a232e8e9e586178bfae419124e42b9e0e790a6636`. The fixture is `lair_bumper_rings`.

### Circus launcher ring

The 16 ms player host finished Circus at ENDIT with **47/99**, 35,500 points, one hat, two deaths and 0.80 health. After returning with the west key, Max stands on the elevated BASHOOT2 catwalk and jumps through the lower edge of the rotating ring until he collects all 16 pearls. Three runs with different departures finished. An independent player-host build reproduced every input and state of the 46,876-input route. Its SHA-256 is `74e6a4ff41b7cd9660310d86f57e35bb17c3df5e8acc9fbc2a5305474830d230`. Run `live_stage_route.sh` with `MR64_PLAYER_OPENING=1`, stage `flingy`, fixture `aztec_launcher_pearls` and end room `ENDIT`.

### Monkey Madness western Hub loop

The fixed 16 ms player host cleared GONER with **104/113**, 67,100 points, one hat, two deaths and 0.40 health. After collecting the spearhead, Max takes the western Hub exit, jumps between all three SEMICIRC spokes for six pearls, and crosses WAXOFF on its narrow rail. The two WAXON floats give access to the four pearls behind the hanging blades. The return uses the LEFTRITE float, all three LONGPOKE floaters and the Hub lift. Two player-host builds matched all 73,944 inputs and 73,945 states. The input SHA-256 is `a7a53b0572b2bdf58ff5c43dc44ae373067afb8d30bdd29410fa5084f8ad5629`. Use stage `platter`, fixture `monkey_western_pearls` and end room `GONER` with `MR64_PLAYER_OPENING=1`. Nine pickups remain, seven in OBHALL3 and one each in OBHALL2 and CIRCDRP.

### Circus swing-room floor and reentry spinner

The fixed 16 ms player host cleared ENDIT with **63/99**, 43,500 points, one hat, two deaths and 0.80 health. On the return with the west key, Max drops to the BIGSWING floor and jumps through the lower edge of its 16-pearl ring. The lower reentry spinner lifts him high enough to jump to the roller. From there he returns through the upper spinner and rocker to FLING. Three runs cleared both rings and the stage. On a fresh build, the shortest matched every input and state of the exploration run. The 48,350-input SHA-256 is `218610670ec9625aa73495ddb027124856cff323f3412e09619ffdb9ff6359f3`. Use `MR64_PLAYER_OPENING=1`, stage `flingy`, fixture `aztec_swing_pearls` and end room `ENDIT`.

### Perfect Monkey Madness and the block bonus

The fixed 16 ms player host cleared GONER with **113/113**, 72,100 points, one hat, two deaths and 0.50 health. On the way back from TOOTHBAR, Max collects the OBHALL2 pearl, uses the eastern OBHALL3 ledge to catch its six ropes and swings over each rope for its pearl. The middle rope also reaches the gem in the side alcove. At the timed second-tooth door, Max rides the northbound CIRCDRP float past the normal dismount to the northwest pearl, then jumps to the west corner of the door ledge before it closes.

Three complete routes cleared with all 113. The shortest matched every input and state on a fresh player-host build. Use `MR64_PLAYER_OPENING=1`, stage `platter`, fixture `monkey_perfect` and end room `GONER`. The 75,550-input SHA-256 is `c29358b3ca11d3639da6bffa6f41ca0156889d0f7827898e1e9392c20d41fb5d`.

The standalone fixed 16 ms block bonus cleared with **29/29**, 29,000 points, one hat and zero deaths in 3,585 inputs. The fixture `bonus5_live_blocks` uses the retail landing order and steers to each block on the live player clock. Its SHA-256 is `c1236d587b09f7bf6d2133b8e068bb6cb471f7a8307a18e62300389baebe914f`. The cartridge checks use `perfect_stage_cartridge.sh` with `monkey` for every-tick comparison and `live_campaign_ending.sh` with `bonus5` for earned access, save and cold replay.

### Circus Header rope

Max collected the seven remaining HEADER pearls by steering along the horizontal rope. After the return shot from the west launcher, he pushed the ball into the basket and lured Glen across the lava gap to open the cage. Two routes reached ENDIT with **70/99**. A fresh fixed 16 ms player-host build matched all 50,655 inputs and 50,656 states of the shorter route, ending with 45,500 points, one hat, two deaths and 0.80 health. Input SHA-256 `8f3236e0af469099659f4b4d83d403a29521a1809701c7d940b65f6d1fa8113d`. Use stage `flingy`, fixture `aztec_header_pearls` and end room `ENDIT` with `MR64_PLAYER_OPENING=1`.

### Lair lower conveyors and hall column

On the fixed 16 ms player host, Max collected all 24 pearls on the lower CONNIE conveyors. He jumped between moving plates to stay under each ring and rode the west turnaround to regain the upper track. At HOPHALLT he dropped through the three remaining pearls and used the original bumper to regain the crossbar. Two runs cleared UNDONE with **83/129**, 59,700 points, full health, three hats and zero deaths. A fresh host build matched all 55,335 inputs and 55,336 states of the shorter route. Input SHA-256 `71183f1f18381d143194d470d81f606c8e471aa403e3f451ae129f3918db006c`. Use stage `un`, fixture `lair_conveyor_pearls` and end room `UNDONE` with `MR64_PLAYER_OPENING=1`.

### Circus return through the spiral, Fling pit and Swing Hall

On the fixed 16 ms player host, Max collected all five QSPIRE gems by climbing the spiral and jumping back from the higher steps. He collected the four FLING treasures on the pit floor before taking the recovery jet. On the final SWINGHAL bumper he stayed near the pearl until the top of the arc, then steered to the exit shelf. Two full runs cleared ENDIT with **80/99**, 54,000 points, one hat, two deaths and 0.80 health. A fresh build matched all 52,600 inputs and 52,601 states of the shorter run. Use stage `flingy`, fixture `aztec_return_pearls` and end room `ENDIT` with `MR64_PLAYER_OPENING=1`. Input SHA-256 `494244c794f05b70249205a968e3459ea1bf25d12ac58e032865803161990bbc`.

### Lair spiral lift

Jumping from the rising SPIRBRIT lift before it stops carries Max through all six treasures in the column. The route previously took one. Two fixed 16 ms player-host runs cleared UNDONE with **88/129**, 62,700 points, three hats, zero deaths and full health. A fresh build reproduced all 55,291 inputs and 55,292 states of the shorter run. Use stage `un`, fixture `lair_lift_pearls` and end room `UNDONE` with `MR64_PLAYER_OPENING=1`. Input SHA-256 `84623c932bd67935730a90ce086cfabffcc33bcf67857349289b3fd179e46831`.

### Circus fan switches and Thwack crossbars

The right switch alone sends Max through FINSLIDE and up the THWACK shaft. He lands on the upper rail, crosses it and jumps to the side beams to collect five treasures. Back in FANBOUNC, both switches give Max vertical lift. He collects all eight rotating pearls by passing through the east and west sides of the ring and restarting the fan between passes.

Two full fixed 16 ms player-host runs cleared ENDIT with **93/99**, 62,000 points, one hat, two deaths and 0.80 health. A fresh build matched all 61,940 inputs and 61,941 states of the route with the shorter switch delay. Input SHA-256 `8f83cf83fba2a67eb4c705215ff72c7f811ed7f0635e866d468b6dd06b1e462c`. Use stage `flingy`, fixture `aztec_fan_crossbars` and end room `ENDIT` with `MR64_PLAYER_OPENING=1`. One treasure remains above the bouncing thwacker, two on the folding butterfly boards, two in the rotating can and one in the bounce room.

### Lair west rope-maze pocket

Max climbs the ROPINTT vertical rope to height 46.5, drops into the west pocket for its gem and jumps back to the rope. Two complete fixed 16 ms player-host runs cleared UNDONE with **89/129**, 63,700 points, three hats, zero deaths and full health. A fresh host build matched all 55,572 inputs and 55,573 states of the shorter route. Use stage `un`, fixture `lair_maze_pearls` and end room `UNDONE` with `MR64_PLAYER_OPENING=1`. Input SHA-256 `b6502d3dbb9f593e6936ac86f86def7f08ca725aa82f246018a483bbfbcd2df9`.

### Perfect Aztec Circus and the two-level bonus

The fixed 16 ms player host cleared ENDIT with **99/99**, 68,000 points, one hat, two deaths and 0.80 health. Max took two rides on the rotating can, crossed the bouncing disk to the BOINGRM gem and rode it back. After the upper Thwack crossbars, he jumped onto the bouncing thwacker for the high gem and landed on the east stone. On the return through BFLY he stayed on the folding board, jumped between the raised tips and took a running jump to the north bank.

Four complete routes reached ENDIT with 99/99. The shortest matched all 62,088 controls and 62,089 states on a fresh host build. Input SHA-256 `9c992cb5f53dde2d413fcab38a82c13f265a11cee27d5104361ce53a82402b35`. Use stage `flingy`, fixture `aztec_perfect` and end room `ENDIT` with `MR64_PLAYER_OPENING=1`. The prior `aztec_fan_crossbars` route also reproduced its complete 93/99 trace after the shared code change.

The standalone bonus host entered BONUS8 and finished in BONUS5 with **58/58**, 37,000 points, one hat and zero deaths in 5,278 controls. Its `bonus6_rings` input SHA-256 is `e226b3179de4c26d5f9bbb33a6a88c7d4157e95bc52ef70fef8dc4468343ec1e`. The diagnostic cartridges built for `perfect_stage_cartridge.sh` (`circus`) and `live_campaign_ending.sh` (`bonus6`). Standalone cartridge parity and earned access with cold replay await the serial ares runs.

### Lair secret room and east ramp

The fixed 16 ms host cleared UNDONE with **94/129**, 68,700 points, three hats, zero deaths and 0.60 health. From the east vertical rope Max crosses the upper ramp and jumps east for the gem. The high longitudinal rope leads to the SECBOXT door and all four treasures. The lower return rope leads back to the west vertical and its pocket. A fresh compile reproduced all 58,097 controls and 58,098 state rows byte for byte. Input SHA-256 `0631d56c432449607f197c6bf14003fe6fd3e714d0d1c57aaef9043863996d93`. Use `MR64_PLAYER_OPENING=1`, stage `un`, fixture `lair_secret_room`, end room `UNDONE`. The previous 89-treasure fixture also reproduced its input file after the rope-transfer refactor.

### Lair pillar rope and pendulum floor

On the fixed 16 ms host, Max swings both ways at eleven positions on the ROPPILT cable. At PENDROPT he drops from the rising rope, walks along the treasure line on the floor and catches the rope again after it descends. The two rooms add nine treasures. Two runs from stage entry cleared UNDONE with **103/129**, 75,200 points, three hats, zero deaths and 0.60 health. The fresh compile and existing simulator agreed on all 63,880 controls and 63,881 state rows. Input SHA-256 `3a5af7d51702e1d0fc3a02a19f7aa89075462f78536c9aff592788029e0fac63`. Use stage `un` with `MR64_PLAYER_OPENING=1`, fixture `lair_pendulum_pearls` and end room `UNDONE`.

### Perfect Lair and TRAP

Two runs from stage entry on the fixed 16 ms host cleared the Lavalord and reached UNDONE with **129/129**, 92,700 points, three hats, zero deaths and 0.60 health. The fresh build reproduced all 73,470 controls and 73,471 state rows byte for byte. Input SHA-256 `8222a4687c50e95cdfaf9ca5f706b5ad20e95b4b543414adab07ecbd22d59bc2`. The earlier 103-treasure fixture also reproduced its original controls.

Max takes all seven opening pearls in one arc. He moves the bouncer below the high gem before jumping into the carrot enclosure, then parks it beneath each of the two rotating pearl rings. He catches the exit rope on the descent from the north ring. After the weight tilts the balance beam, he jumps around the divider and off its raised end to collect the east gem. Swinging the final conveyor rope back and forth reaches the last gem above its upper stop.

Use `MR64_PLAYER_OPENING=1` with `live_stage_route.sh`, stage `un`, fixture `lair_perfect` and end room `UNDONE`. The direct bonus route uses stage `bonus3`, fixture `bonus3_trap` and room `TRAP`. It cleared with **58/58**, 33,500 points, one hat and zero deaths in 2,474 controls. Bonus input SHA-256 `afaccfe10cb2059ed8e4d5bfbed8ffcbe7cbc78efe0cdf718ac140ae6948d8ed`.

The standalone every-tick Lair cartridge and the earned TRAP and cold map-replay cartridges compiled. The ares queue runs `perfect_stage_cartridge.sh verify lair` for the normal stage and `live_campaign_ending.sh bonus3` for New Game, the earned bonus and the Dragonfly Pak note.

### Rat Race bonus earned from New Game in ares

On macOS, the 8 MiB fixed-clock campaign cartridge started at Temple and
played the first eight stages. Rat Race exited RATEND on input 47,838 with
84/84, 58,800 points, one hat and 0.4010 health. The campaign matched the
host at 193 Rat Race states. The separate every-tick cartridge matched all
47,839 states at zero tolerance.

The results screen opened GEMBOX. It cleared with 30/30, 30,000 points
and one hat in 1,581 inputs, matching eight host samples. The Halls map
save recorded bonus access mask 139 and perfect bonus mask 128. A fresh
ares process loaded the 14,039-byte generation 1 note with the same CRC
`ba95dd74` and reopened GEMBOX. The Controller Pak copies matched byte
for byte. Reproduce the campaign with the `bonus9` mode of
`scripts/n64/live_campaign_ending.sh`.

### Halls bonus earned from New Game in ares

On December 3 the fixed-clock cartridge ran from New Game through all nine normal stages on macOS in ares. Halls cleared with 69/69, 71,000 points and one hat. All 201 Halls samples matched the independent host trace. The 1,530-frame ending restored the Halls results and the map offered the earned bonus. BA cleared 48/48 with 30,000 points. Its 17 samples matched the host.

The cartridge saved slot A in Halls with access mask 395 and perfect mask 256. A separate cold process loaded generation 1, 14,059 bytes, CRC `3afc3370`, and reopened BA at 0/48. The Pak stayed byte-identical. Warm cartridge SHA-256 `612dc859e921265a577088ec5f347828bb184bda995dd920711323a98dd49501`, cold cartridge `17761525eac5506815922f4a0f748704024a0d71bf1df197a7dc714416963606`. Reproduce with the `bonus8` mode of `live_campaign_ending.sh`.

### Perfect cartridge replays for the remaining four stages

Each standalone fixed-clock cartridge matched the 16 ms host at zero tolerance on every recorded tick in ares on macOS. The comparison covers room, score, state, checkpoint, treasure, lives, deaths, position, yaw, pitch, health and stage clock. Reproduce with the corresponding stage in `perfect_stage_cartridge.sh`.

| Stage | Exact states | Exit | Treasure | Points |
| --- | ---: | --- | ---: | ---: |
| Spikes | 66,014 | T2DOWN | 109/109 | 73,500 |
| Monkey | 75,551 | GONER | 113/113 | 72,100 |
| Circus | 62,089 | ENDIT | 99/99 | 68,000 |
| Lair | 73,471 | UNDONE | 129/129 | 92,700 |

### All nine bonuses earned in one New Game in ares

The December 3 fixed-clock diagnostic played 608,035 ordinary controller inputs across nine normal stages and their nine earned bonuses in ares on macOS. All 2,458 sampled gameplay states matched the independent 16 ms host traces. Every map recorded 100% for the bonus just cleared. The Halls ending presented all 1,530 frames before the final bonus offer.

| Stage | Normal treasure | Normal samples | Bonus exit | Bonus treasure | Bonus samples |
| --- | ---: | ---: | --- | ---: | ---: |
| Temple | 84/84 | 304 | BOUNCE | 20/20 | 9 |
| Cat Caves | 88/88 | 279 | WHIRL | 82/82 | 10 |
| Lair | 129/129 | 295 | TRAP | 58/58 | 11 |
| Dragonfly | 60/60 | 245 | ANGLES | 107/107 | 14 |
| Monkey | 113/113 | 304 | BLROOM | 29/29 | 16 |
| Circus | 99/99 | 250 | BONUS5 | 58/58 | 23 |
| Spikes | 109/109 | 266 | FLIPPER | 32/32 | 13 |
| Rat Race | 84/84 | 193 | GEMBOX | 30/30 | 8 |
| Halls | 69/69 | 201 | BA | 48/48 | 17 |

The final Halls note retained all nine access and perfect bits (511). A fresh ares process loaded generation 1, 14,059 bytes, CRC `faee79f7`, verified all nine stored bonus percentages and reopened BA at 0/48. The copied Controller Pak stayed byte-identical.

The warm gameplay test used the None audio driver and the cold test used SDL. Reproduce with `scripts/n64/live_campaign_ending.sh all-bonuses`. The test confirms the stage map with Start so a fresh A press on the first Circus input still jumps.

Warm cartridge SHA-256 `c09cc2b48b054dad6ca658507588487b7aeb6a4a906bcd005a3770dbae323065`.
Cold cartridge SHA-256 `a8497c50d060d3fd1bb16c077c82c454ca6f7dffa4f1007e5140fe7267b19b72`.
