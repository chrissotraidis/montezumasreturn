# N64 audio

The N64 engine streams WAV64 from DragonFS through libdragon's RSP mixer.
`music.c` initializes a 32 kHz output (31,995 Hz on the NTSC test ROM),
240 ms of headroom in 512-frame stereo buffers and sixteen mixer channels.
The pinned API interprets its legacy argument `6` as latency, not a buffer
count: this is fifteen buffers at NTSC. Earlier notes incorrectly called it
six. The code now uses `AUDIO_INIT_LATENCY_MS(240)` explicitly. Two channels serve
room music and its crossfade. Two other channels are reserved for MIDI
effect streams and twelve for VADPCM PCM effects.

## Music conversion

`xmidi.py` reads bounded IFF/XMIDI streams: delays add at 120 Hz, note-on
durations schedule note-offs, and ordinary MIDI messages retain stable
ordering. Tempo meta-events do not change this tick rate, matching the
native port. Unsupported Miles branch controllers and manufacturer sysex
fail explicitly; General MIDI reset is supported. All 121 disc XMIDI
occurrences decode, representing 91 distinct byte streams and 4,856.442
seconds of distinct music. Synthetic malformed-input tests are separate
from these disc observations.

`render_midi.c` uses the same pinned MIT TinySoundFont header and GeneralUser
GS 2.0.3 bank as the native port. It renders 24 kHz mono PCM with 18 dB of
fixed headroom, checks for clipping, and exports the second complete cycle
for looping tracks so release tails cross the loop boundary. This is an
N64 audio adaptation, not identity with the native stereo mix or its gain.
The synthesizer and bank run only on the build host. Neither occupies N64
RAM or is embedded in the ROM.

`mr64music.py` finds the Temple RAT `SOUND` room commands, writes
`music.bin` (`MR64MU01`) and converts ten tracks to 32 kbps CBR ULC WAV64.
The offline renderer uses `-ffp-contract=off`. Outputs and a hash-validated
cache live under ignored `build/n64/`. The cache key includes source event
bytes, renderer, font, synthesizer, converter binary, compiler flags and
codec settings. `assets.sh` stages only the compressed streams and metadata.
Repeated conversion compares ten binary bundles and all music/effect files.

`music.json` records input, event and compressed hashes, lengths, clipping
counts and byte sizes. The converter prints the music allocation and fails
above 20 MB; see [decision 15](DECISIONS.md). The unchanged full cartridge
cap is 64 MB. `music_inventory.py` audits the whole disc's music without
adding support for other levels: the 91 distinct streams actually compress
to 19,352,920 bytes, with no pre-render clipping, within 20 MB. It uses
distinct input hashes, not filenames: some archives contain different music
under the same name.

## Room transitions

Absent `SOUND` keeps the preceding music. `SOUND NULL` stops it; requesting
the same track preserves its position. New tracks fade in over 2.5 seconds
as the preceding track fades out over 0.5 seconds. Native behavior study
(`0045295c`, `004acd80`, `0045f8b0`, `0045f54c`, `0045eeac`, private output)
shows that a bare `SOUND` disables the old loop before requesting its fade;
`!` retains the loop during that fade. These observations became new engine
code; no original or decompiler code was copied. Room names, track names,
flags and volume are loaded from converted data.

Restart stops the music voices and requests the starting room's track again.
Music keeps playing while the gameplay pause freezes the stage clock.
`music_pump` runs during logic, rendering and deadline waits. It reports
queued-buffer starvation, peak, saturation, RMS and worst mixing time.
The interactive ROM avoids ISViewer framebuffer transmission during play.
The pinned ULC automatic-loop path saturated isolated samples at loop
boundaries. The engine instead plays finite waveforms and restarts them on
mixer events, using the mixer's exact fixed-point step to schedule the end.
This preserves score timing without re-timing or padding the music. Opus
was tested but missed the 30 fps target; see [decision 16](DECISIONS.md).

## Capture and checks

`n4_music` normally runs the live engine for 500 ticks with no scripted movement,
captures four seconds of the actual stereo PCM submitted to N64 AI, stops
audio, then transmits PCM and a HUD frame through ISViewer. This capture
comes from the ROM running in ares, not a host-side music substitute.
It does not claim to be a recording of the Mac speakers or loopback device.

`audio_log.py` checks capture completeness and converts it to a private WAV.
`check_music_capture.py` compares it with the pre-rendered track, allowing
the output rate, 2.5-second fade and a small codec/resampler delay. Its
correlation/SNR thresholds account for the mixer's twelve-bit playback-step
quantization and describe a lossy audio comparison, not sample
identity. `check_music_order.py` checks the full route's music requests
against its room sequence and the converted RAT commands. `temple.sh`
retains the separate exact gameplay-state and native event-order checks.

Full synchronized gameplay capture, saving, profiling and the N4
completion audit remain. See STATUS and N64_RESUME for the current evidence.

Run `bash scripts/n64/music.sh <fresh-label>` for the original opening.
`bash scripts/n64/music.sh <fresh-label> DANGER1.XMI 25.6 16` is a separate,
explicitly synthetic cue/timing fixture: it selects that track at CANNY,
runs 25.6 seconds and captures output seconds 16–20 across its first loop.
It is codec evidence, not a native gameplay music-order proof. Set
`MR64_VIDEO_SYNC=1` for synchronized video presentation; ares results also
record host arrival times for music and live heartbeat messages.

## Sound effects

`mr64effects.py` compiles `effects.bin` (`MR64FX02`): sample names,
descriptors, player-action bindings, event/pickup bindings, animation frame
cues and ambient sound factories. Source references are resolved from the
original RAT/OAT scripts, including inherited ANIM_SOUNDS. Current Temple conversion has 74
streams, 99 descriptors, 21 player bindings, 139 object bindings, 71 animation
cues and 22 factories. Metadata takes 6,184 bytes and the streams 1,425,110.

PCM effects use 22.05 kHz mono, four-bit VADPCM. The
[audio-pacing slice](evidence/N5/temple-audio-pacing/RESULT.md)
explicitly disables optional Huffman packing to enable ROM DMA streaming;
all residual frames and predictors remain identical. Conversion validates WAV bounds and rewrites a
private PCM-only container before audioconv64: one source WAV's editor
skip point caused a resampling failure. Original PCM and the audited inputs
are untouched. Script flags control loops, using finite playback restarted
on exact mixer events. Special MIDI effects use the same offline synth/bank,
24 kHz mono and 18 dB headroom as music; one-shots include a release tail.
MIDI effect output uses ULC's default quality setting and has a distinct,
hash-validated cache. PCM descriptor gains receive 18 dB of runtime headroom;
already-attenuated MIDI streams do not receive that gain twice.

The whole-disc PCM audit finds 874 occurrences and 683 distinct WAV inputs.
Plain VADPCM totals 14,145,342 bytes versus 12,854,628 with Huffman packing.
The 21 November [decision](DECISIONS.md) reserves 16 MB for effects and
reduces optional movies to 2–7 MB. The projected upper total remains 62 MB
and the hard cartridge cap stays 64 MB. Special MIDI effects and metadata
must fit the remaining approximately 1.85 MB; their assembled full-game
audit remains open. The actual RSP paired-stream fixture compares all 70
Temple PCM effects over 280 pitch/restart cases with zero differing samples.
The midpoint seek request rounds to zero for these finite files, which have
no skip points; nonzero seeking is not established or used by the game.
This is runtime equivalence evidence, separate from physical listening.

The runtime detects jump, landing, attacks, impacts, injury, steps, rope
climbing, pickups, regeneration and enabled sound objects from actual game
state. Ambient factories attempt each scripted period with an integer
1-in-N chance, honoring ON/OFF, enabled ancestors and seen rooms. This
corrects the former period-plus-random jitter. Each product voice expires
through its authored game-time lifetime and descriptor fade; the portable
per-factory RNG differs from the original global sequence. Animation sounds
fire when their selected frame is crossed, including
wraps; frozen frames do not retrigger and selection at a later begin frame
does not retroactively play earlier cues. Synthetic C tests cover these
boundaries. Script volume, pitch, falloff, fades, sourcing and loop fields
drive playback; the final N64 gain/pan is a platform adaptation. The native
descriptor reader (`00445c2c`, private study) supplies the default falloff
of ten units. The first-person cadence study (`0047a988`) supplies two
contacts per forty frames, scaling to 50 fps at 3.5 units/s.

The pinned mixer's append-margin reconfiguration asserted when a channel
changed from ULC to VADPCM after Gog. [Decision 18](DECISIONS.md) separates
the codec classes without modifying libdragon. A fresh route is required
to establish that fix; the isolated captures alone cannot establish it.
The fresh `effects-split-route` finishes all 25,785 rows, plays 937 cues and
reports no saturation or starvation. It preserves native event order and
all fifteen portable host pickup-to-sound bindings. Eleven voices are
replaced by higher/equal-priority sounds; no requests are rejected for lack
of a suitable voice. Logic/draw timing spikes remain a profiling item.

`bash scripts/n64/effects.sh <fresh-label> [player-role]` is explicitly
synthetic codec/output evidence. It captures a single cue through N64 AI
and compares it to its private PCM source at the loaded pitch and gain,
accounting for the mixer's Q12 step. It requires correlation ≥0.9, SNR ≥10 dB,
a small codec delay and an observed silent tail. Roles are defined in
`mr64effects.py`; examples are jump (0), pitched punch (4) and life jingle
(19). `check_effect_order.py` separately compares portable host pickups
with the ROM's cue requests. It does not claim a native audio-event trace.

## Later full-run profiling and paired captures

The [synchronized AV proof](evidence/N4/profiling-av/RESULT.md) retains real
opening/combat/Gog/exit PCM and completed framebuffers while verifying the
entire controller route. It averages 30.7578 fps with no clipping/starvation.
Building pickup-sound lookup indices at load time reduces effects work
from 2.372 to 0.672 ms/tick without changing cue order or the DSP path.
Local hitches and the sampling/pipeline measurement limits are recorded
in that evidence; this is a full-run average rather than an every-room
sustained-rate claim.

## Factory scheduling and respawn caches

Actor lineage generations reset old owned voices, point/touch activation
caches, pickup history, descendant factory clocks and animation cue cursors.
Distant point loops retry as they become audible; a stolen loop can resume.
One-shot activation remains unchanged. Load/restart resets these transient
audio clocks and voices. The effects metadata contributes to the save asset
signature; progress format remains `MR64SV03`.

The [factory sound evidence](evidence/N4/factory-sounds/RESULT.md) records the
read-only native countdown audit, independent portable schedule check,
guard replacement and complete-run/codec proofs, with exact limits on RNG
and native PCM comparisons.


## Final N4 source

The [final integrated audit](evidence/N4/completion/RESULT.md) retains four
actual 64,000-frame stereo AI windows at 31,995 Hz plus completed images.
Music/effect ordering and audio counters pass on the final engine: no clipping,
starvation or coherent-read mismatches (30,720 audited values). The startup
comparison is sized after mixer granularity, including two final-ring
rotations. Playback/captures read a cached alias only after invalidating the
completed mixer output; AI still receives the original uncached buffer.
Final SV05 Pak/menu tests hold/re-prime music around actual SI I/O and pass
fresh-process continuation. The paired windows retain generation timestamps;
AI queue latency prevents a sample-exact AV alignment claim.

### Room music across the normal campaign

The assembled ares run through the ending issued 167 room music requests across nine stages. All 158 track starts matched the expected room, track number, original XMIDI name and requested volume. All nine stops matched the room transition. An independent read of the private retail level and RAT scripts checked all 331 room entries against the converted music tables, including 122 rooms with an authored SOUND request. Track names, loop-during-fade flags and 32-bit volume values agreed. This measures cue selection and settings. Mixer continuity and audible output have separate checks.

Use `python3 n64/tools/check_music_order.py CONVERTED_STAGE HOST_ROUTE_CSV CARTRIDGE_LOG --campaign-stage flingy` for Circus, substituting the appropriate stage name for other routes. For Temple, the checker uses the New Game reset to distinguish its opening track from the earlier title playback.

The newer uninterrupted run matched the expected music requests through Circus. Comparing the same controller routes across the two cartridge runs, all 1,996 in-stage Temple sound-effect log entries, 2,166 Cat Caves entries, 2,954 Dragonfly entries and 1,297 Circus entries matched, including input tick, sample, gains and pitch. In Monkey, all 1,254 effects had the same ordered identities and pitch. One lava-pool effect started one tick later with left gain 0.00667 versus 0.00615. The right gain was 0.03580 in both.

### Bonus music and alternate boss starts

All nine bonus stages requested the track and volume specified by the retail room script during their recorded perfect-result cartridge replays in ares. Each stage started its track once at full requested volume. These replays measure the game's requests. Speaker output on a physical N64 still needs a listening test.

The campaign build now checks room music before accepting a cartridge. With boss starts enabled, the check covered 380 rooms across 27 layouts. The nine bonus layouts contain 13 rooms and nine authored music requests. The nine alternate boss layouts contain 36 rooms and nine authored requests. The checker follows the original room order, compares track selection, stop commands, loop flags and gain, then checks the source sequence, timed events and staged WAV64 against the conversion records. The rebuilt 62,373,888-byte player ROM matched the previous production image byte for byte.

### Pickup sounds across the assembled campaign

All 416 pickup sounds in the recovery-enabled ares run through the ending matched their host collection tick, object, cue, encoded sample name and requested pitch. Each level used its matching simulation build, assets and controller recording. The full host traces matched the archived gameplay rows before the sound comparisons. Counts were 91 in Temple, 82 in Cat Caves, 30 in Lair, 72 in Dragonfly, 26 in Monkey, 26 in Circus, 36 in Spikes, 25 in Rat Race and 28 in Halls. Pickups include health and inventory items as well as treasure.

Run `python3 n64/tools/check_effect_order.py ASSETS HOST_EVENT_LOG ASSEMBLED_LOG --campaign-stage t2 --inputs 47570` for the normal Spikes route. Generate the host event log with `MR64_EVENT_TRACE=1`. The checker isolates gameplay between stage entry and the final audio checkpoint. A wrong WAV name or pitch fails even when the object and cue numbers match. The [Spikes factory comparison](evidence/N5/t2-completion/RESULT.md#localizing-the-two-extra-gems-in-the-recovery-enabled-cartridge) traces the arena pickups to the retail script and the original Mac run.

### Five overlapping Temple treasure sounds in the gameplay mix

The standalone Temple replay collects five pearls in quick succession. The second and fifth pickup captures overlap by 34,304 stereo frames and match byte for byte over that span. Comparing the joined audio directly with the three original WAV files in the retail archive recovers all five sounds in the logged order (B, A, A, B, C). The fitted left and right gains range from 0.09864 to 0.10424 against a requested 0.10000. The largest channel difference is 0.00011. The second and fifth onsets each fall one audio frame before their labeled capture boundary. These are measurements from the mixed gameplay audio, including music and other effects.

Use `python3 n64/tools/check_temple_pickup_mix.py MAIN_WPR CONVERTED_TEMPLE AV_JSON CAPTURES` with NumPy installed. The check fits each channel separately. Halving the right channel on copies of both captures preserved their overlap and the five sound identities but failed the gain comparison.

The complete assembled replay also requested the expected centered gain for every one of its 416 pickup cues, including all 91 in Temple. The five-pearls comparison above measures the resulting samples for a standalone gameplay sequence. Listening checks on physical hardware remain open.

### Room music and pickups from New Game through Lair

A fresh assembled ares replay entered Dragonfly after completing Temple, Cat Caves (including the nine flooded pipe pearls) and Lair. All 477 scheduled gameplay checkpoints matched the host replay. The cartridge produced 66,484,736 stereo frames with zero reported underruns. The 145,408 audited samples had zero mismatches and zero clipping.

| Stage | Controller inputs | Room music requests, including stops | Pickup sounds |
| --- | ---: | ---: | ---: |
| Temple | 27,246 | 13 | 15 |
| Cat Caves | 43,173 | 19 | 38 |
| Lair | 47,863 | 14 | 30 |

The music comparison checks each request in order, including track and volume. The pickup comparison checks timing, object, cue, sample, pitch and stereo gain. Both live campaign milestone scripts now check the room music against the corresponding host trace. For older cartridges whose logs predate per-stage audio summaries, the last stage image must identify the exact expected stage and input before the music checker accepts the stage as complete.

A separate assembled ParaLLEl-N64 replay on virtual Android 15 earned the Temple scorecard with 84 treasures, 61,450 points and one hat after 65,336 controller inputs. It advanced through the earned map into Cat Caves. All 263 Temple gameplay checkpoints, 29 room music requests and 91 pickup sounds matched the host.

The same virtual Android campaign subsequently completed Cat Caves with 74/88 treasures, 68,400 points, three hats and 36% health. All 223 scheduled samples through input 55,460 matched the host, as did all 20 room music requests and 82 pickup sounds. The earned map opened Lair at ASTARTT and accepted gameplay input.

That Android New Game also cleared Lair in 49,220 inputs with 18/129 treasures, 21,700 points, three hats and full health. All 198 Lair checkpoints, 14 music requests and 30 pickup sounds matched the host. Dragonfly opened and reached HICHAIR and DRAIN under controller input. The first three completed Android stages account for 684 matched checkpoints, 63 room music requests and 203 pickup sounds.

Dragonfly then completed on the same virtual Android run. At WATEND, the cartridge had all 60 treasures, 54,500 points, one hat and 60% health. Its 242 sampled states through input 60,238, eight room music requests and 72 pickup sounds matched the independent host replay. The earned map opened Monkey Madness and controller input reached APEFACE. Across the first four Android stages, 926 gameplay samples, 71 room music requests and 275 pickup sounds matched.

Monkey Madness finished at GONER in 45,117 inputs with 19 treasures, 18,600 points, one hat and 40% health. All 182 checkpoints, 19 room music requests and 26 pickup sounds matched. The map opened Circus and controls reached FIVEJUMP. The five completed stages totaled 1,108 verified gameplay checkpoints, 90 music requests and 301 pickup sounds.

Circus finished at ENDIT in the same virtual Android New Game. It took 42,568 inputs and ended with 22 treasures, 22,000 points, one hat and 80% health. All 172 sampled states, 26 music requests and 26 pickup sounds matched the host. The map advanced to Spikes, where controller input reached WORKS. The first six stages total 1,280 matched gameplay samples, 116 music requests and 327 pickup sounds.

Spikes cleared T2DOWN in 47,570 inputs with 23 treasures, 19,500 points, two hats and 45.31% health. All 192 sampled gameplay states, 25 music requests and 36 pickup sounds matched. The earned map opened Rat Race and accepted input in WELCOME. The seven completed stages total 1,472 gameplay samples, 141 music requests and 363 pickup sounds.

Rat Race reached RATEND after 35,417 inputs with 13 treasures, 17,300 points, one hat and 70% health. All 143 scheduled gameplay samples, 13 music requests and 25 pickup sounds matched. The same New Game opened Halls and reached TTOO. Across the first eight stages the host and virtual Android replay matched on 1,615 gameplay samples, 154 music requests and 388 pickup sounds.

Halls cleared WSTART in 34,842 inputs with 18 treasures, 32,000 points, one hat and 90% health. Its 141 scheduled samples, 15 music requests and 28 pickup sounds matched the host. Across all nine regular stages, a single virtual Android New Game completed 435,768 ordinary inputs, with all 1,756 scheduled states, 169 music requests and 416 pickup sounds matching.

The movie started and logged frame zero with a mixer position of 0.192 seconds. The campaign diagnostic then reported `fail campaign ending frame order`. It stopped before final results or the return to the map. The final mixer audit depends on reaching that map and is still open on Android.

On the corrected ending build, a separate uninterrupted virtual Android New Game cleared Temple, Cat Caves, Lair, Dragonfly and Monkey Madness before reaching Circus. Across the first 275,113 controller inputs, all 1,107 scheduled gameplay samples matched the host. The ordered music and pickup checks matched all 91 room music requests and 258 pickup sounds. These totals use the corrected build's route through Cat Caves and Lair.

### Temple sound effects with diagnostic screenshots disabled

The screenshot-free virtual Android New Game completed Temple in 75,739 controller inputs with all 84 treasures. All 304 gameplay checkpoints, 31 room music requests and 91 pickup sounds matched the host. The mixer advanced by 40,194,560 stereo frames between the first and last Temple input boundaries. Through entry into Cat Caves it reported zero starvation events. The previous screenshot-enabled run reported starvation following both Temple captures.

All 2,097 logged Temple effect requests matched the earlier Android run in order, tick, reason, owner, cue, sample, stereo gains and pitch. These include 874 footsteps, 426 rope cues and 254 animation sounds. To repeat the comparison, add `--reference-rom-log EARLIER_ASSEMBLED_LOG` to the campaign-stage effect checker and use the same controller route in both runs. This measures requests to the mixer. The full-route mixer counters and physical listening check have separate gates.

### Cat Caves sound and pacing through normal entry into Lair

The same screenshot-free Android New Game finished Cat Caves in 44,777 inputs with 41,900 points, three hats and 70% health, then entered Lair. All 181 scheduled gameplay states, 19 room music requests and 37 pickup sounds matched the host. All 1,957 effect requests matched the screenshot-enabled cartridge log, including the stereo gains and pitch. The mixer advanced by 23,845,888 stereo frames between the Cat Caves boundaries. Through the first Lair input, the screenshot-free run logged zero starvation events.

Across 153 timing windows in Cat Caves, the median was 31.11 fps and 49 windows fell below 30 fps. Both runs had their slowest window in CCBHALLZ, at 9.30 fps without screenshots (inputs 5,566–5,659) and 9.38 fps with screenshots (inputs 5,551–5,645). Stage-entrance captures alone do not explain this hallway slowdown.

The screenshot-free replay then finished normal-entry Lair in 49,242 inputs. Max reached UNDONE with full health, three hats, 20 treasures and 22,700 points, and entered Dragonfly Dungeon. All 198 Lair checkpoints, 14 music requests and 32 pickup sounds matched the host. All 2,193 effect requests matched the screenshot-enabled run. The mixer advanced by 28,635,136 stereo frames between the first and last Lair inputs. It logged zero starvation events through the first Dragonfly input. Lair's 184 timing windows had a median of 27.785 fps, with 114 below 30 fps.

Dragonfly Dungeon finished at WATEND after 60,238 inputs with 54,500 points, 60 treasures, one hat and 60% health. All 242 scheduled states, eight music requests and 72 pickup sounds matched the host. All 2,918 effect requests matched the earlier cartridge run. The mixer advanced by 34,044,416 stereo frames between Dragonfly's first and last inputs. The replay entered Monkey Madness with zero starvation events across the first four stages. Dragonfly's 219 timing windows had a median of 30.16 fps and 109 fell below 30 fps. The slowest measured 13.17 fps.

Monkey Madness reached GONER after 45,117 inputs with 18,600 points, 19 treasures, one hat and 40% health. All 182 scheduled states, 19 music requests and 26 pickup sounds matched the host. All 1,254 effect requests matched the screenshot-enabled cartridge run. The mixer advanced by 22,910,976 stereo frames within the stage. At normal entry into Circus, the run had logged zero starvation events across 275,113 inputs. Monkey Madness measured a median of 31.15 fps across 147 windows, with 29 below 30 fps and a minimum of 17.71 fps.

The screenshot-free run cleared Circus at ENDIT and entered Spikes. Circus
took 42,568 inputs, finishing with 22 treasures, 22,000 points, one hat and
80% health. All 172 checkpoints, 26 room music requests and 26 pickup sounds
matched the host. All 1,297 effect requests matched the earlier Android
cartridge log. The mixer advanced by 21,676,544 stereo frames in Circus, with
zero starvation events logged through entry into Spikes. Across 139 timing
windows, the median was 31.15 fps, 36 windows fell below 30 fps and the
minimum was 16.09 fps. The cumulative six-stage totals are 317,681 inputs,
1,279 matched gameplay samples, 117 music requests and 284 pickup sounds.

Spikes finished at T2DOWN in 47,570 inputs with 23 treasures, 19,500 points,
two hats and 45.31% health. All 192 scheduled gameplay checkpoints, 25 music
requests and 36 pickup sounds matched the host. All 998 sound-effect requests
matched the previous cartridge run. The mixer advanced by 24,339,968 stereo
frames during Spikes. At entry into Rat Race, the run had logged zero
starvation events across 365,251 ordinary controller inputs. Spikes measured
a median of 31.16 fps across 156 windows, with 29 below 30 fps and a minimum
of 15.96 fps.

Rat Race finished at RATEND in 35,417 inputs with 17,300 points, 13 treasures,
one hat and 70% health. All 143 gameplay checkpoints, 13 room music requests
and 25 pickup sounds matched the host. All 1,519 effect requests matched the
screenshot-enabled cartridge log. The mixer advanced by 21,412,864 stereo
frames within the stage. Normal entry into Halls brought the cumulative total
to 400,668 inputs with zero logged starvation events. Rat Race measured a
median of 27.18 fps across 137 windows. All 17 whole-room RBOSS windows were
below 30 fps, with a median of 15.77 and a minimum of 11.52.

For a New Game cartridge with the ending queue diagnostic, add
`--require-ending-drain` to `n64/tools/check_chain_audio.py LOG CHAIN.json`.
It checks the movie mixer separately from the stage mixer. The last movie
picture must precede a single successful queue drain, with zero buffers
remaining before movie completion. The screenshot-enabled Android log
recorded eight queued buffers before the wait and zero afterward. Its
separate gameplay audio counter still reported 18 underruns.

The screenshot-free New Game then cleared Halls and returned to the final
map. The complete gameplay mixer passed with 235,041,792 stereo frames,
zero underruns, zero clipped samples and zero mismatches in the cached PCM
audit. All nine stages' 15,199 effect requests matched the earlier Android
run. [Full campaign, ending and mixer results](evidence/N5/ending/RESULT.md#uninterrupted-android-campaign-audio-through-the-final-map)

### Preserving diagnostic PCM through Android ISViewer

The Lair boss pacing cartridge completed the route and its mixer reported
zero underruns, but Android truncated the PCM dump. In the opening capture,
all 500 DATA rows contained only 236 of the 1,024 expected hex digits.
The waveform extractor rejected the capture. Those logs support the frame
timings and mixer counters; their incomplete samples cannot reproduce the
soundtrack.

Building with `MR64_SHORT_FRAME_ROWS=1` now limits both framebuffer and PCM
messages. The PCM writer sends 48 signed samples per row, with at most 205
characters before the newline. A host control ran the actual writer with
1,001 stereo frames, including a partial final row. After imposing the
Android line limit, the short rows recovered every sample. The standard
desktop rows recovered the same samples without the line limit and failed
extraction with it. The revised private Lair cartridge passed the 184-file
audit with identical DragonFS contents. Android recapture is queued.

For contiguous or overlapping AV captures, `av_log.py LOG CAPTURES
--join-audio OUTPUT.wav` reconstructs the stereo stream from the recorded
AI frame offsets. Any gap, backward offset, format change or disagreement
in the overlapping samples fails the join. On the archived Temple treasure
capture, the second- and fifth-pickup windows agreed on all 34,304 overlapping
stereo frames and yielded 93,696 consecutive frames at 31,995 Hz. Changing
a sample offset by one frame failed a synthetic replay of the join.

The Android Lair boss replay with short diagnostic rows matched all 177 host
states. Its four two-second stereo captures contained 180,736 distinct frames
at 31,995 Hz. All 75,264 overlapping frames matched byte for byte, and the
four windows had no clipped samples. The joined recording spans 5.65 seconds
of cartridge output.
