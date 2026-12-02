# N64 Controller Pak progress

The assembled cartridge accepts an earned Lair clear, opens Dragonfly from the map and saves and restores playable WENTER. A flushed 32 KiB Controller Pak retained the original 14,243-byte Lair note alongside the new 13,608-byte Dragonfly note. [Lair-to-Dragonfly cartridge evidence](evidence/N5/lair-dragonfly-transfer/RESULT.md)

Two historical Dragonfly saves also reached the exit on the current portable core. Fresh processes reproduced the rest of each route from a new underwater or mid-fight save. [Dragonfly save measurements](evidence/N5/dragonfly-monkey-transfer/RESULT.md#playing-both-historical-dragonfly-saves-on-the-current-core)

Both historical Monkey Madness notes also reached GONER. The late save reproduced every field recorded by the earlier build across the original 1,800 inputs. [Monkey save measurements](evidence/N5/monkey-circus-transfer/RESULT.md#historical-monkey-saves-on-the-current-portable-core)

The Circus opening save cleared the normal stage after 43,050 inputs. Original late-stage recordings for Circus, Spikes and Rat Race also reproduced all 28 historical fields through their exits. The earned Spikes, Rat Race and Halls opening notes also cleared their stages. All 117,742 states fit the note budget. [Opening saves](evidence/N5/rat-halls-transfer/RESULT.md#opening-saves-for-spikes-rat-race-and-halls) · [Circus and late-stage save checks](evidence/N5/rat-halls-transfer/RESULT.md#historical-saves-on-the-current-portable-core)

**Temple lighting and compact scene saves pass scoped integration checks.**
Temple's rebuilt AV ROM is byte-identical to the measured 30.292087-fps /
7,256,064-byte ROM. The Spikes compact-codec prototype completes all 33,927
states at 30.782560 fps / 6,400,000 bytes, with four unchanged inspected AV images.
The unchanged two-generation cap holds: each earned note is 14,131 bytes.
Final-source fresh generation-2 and corrupt-newest generation-1 readers each
match 7,080 states, preserve unrelated notes and leave media unchanged. All
145 host tests, the final N64 codec and Temple control/Pak failure fixtures pass;
all 26,528 Temple snapshot hashes remain unchanged. Local hitches and broader
fidelity remain open. Candidate 20 and its saves are unchanged; next owner
candidate delivery is being prepared. Full N5 remains open. See
[compact-save evidence](evidence/N5/compact-scene-saves/RESULT.md) and
[lighting-cost evidence](evidence/N5/room-lighting-cost/RESULT.md).

The texture-prewarm/command-reuse slice passes a fresh Temple earned-Pak
writer/reset/load and 2,529-state reboot continuation. Its 13,853-byte record
retains CRC 45a64b76, preserves the unrelated 512-byte note and does not
change media after reading. Legacy and camera-format readers each pass the
same continuation without changing their input Pak. Renderer caches are
derived state and do not change save identity. The shared T2 scripts now
expect the already-present camera-state byte (11,707 rather than 11,706
bytes), and feature flags 31 including the existing camera bit. Full T2
AV/Pak passes; a fresh-process newest-generation read and corrupt-newest
fallback each match 7,080 states, preserve the 512-byte note and leave
media bytes unchanged. The completed writer was preserved when its old
feature-15 assertion failed; the corrected physical-header audit and both
fresh readers pass. See
[the slice evidence](evidence/N5/temple-floor-and-hitch/RESULT.md).

Pause Temple with Start. L saves the current run; R loads the newest valid
save. The pause menu reports success, missing/full media, filesystem errors
and invalid/incompatible saves. Loading stays paused until Start. See
[INPUTS](INPUTS.md) for the complete controls.

The advanced homebrew ROM header requests controller port 1 with a
Controller Pak: `N64_ROM_CONTROLLER1 = n64,pak=controller`. The first
read-only probe otherwise detected a Rumble Pak. This uses the pinned
libdragon header tool and ares 148's [accessory selection](https://raw.githubusercontent.com/ares-emulator/ares/v148/desktop-ui/emulator/nintendo-64.cpp),
without changing the user's emulator settings. The test Pak has 32 KiB,
123 available data pages and sixteen note entries.

## Owned notes and failure handling

`pak.c` uses the modern `cpakfs` filesystem and two notes in its own
game/publisher namespace: `MR64.HB-TEMPLE.A` and `.B`. It mounts fresh for
each operation and unmounts afterward, so swapping accessories does not
reuse cached filesystem metadata. It never formats or repairs a Pak and
never deletes another game's note.

Save reads both generations, validates their checksums and asset IDs,
and writes the older/inactive slot. It checks page/note capacity before
opening that file for writing. The newest valid slot is left untouched.
Success requires closing, remounting, reopening and comparing the new file
to the serialized state. Generation comparison handles uint32 wraparound.
Load chooses the newest valid compatible slot, falling back to the older
one when the newer payload is corrupt. It validates the entire snapshot
before changing game state. Incompatible recognized saves are not silently
overwritten. Underlying filesystem damage is reported, not auto-repaired.

The earned boss checkpoint is 11,017 bytes, requiring 44 pages per note,
88 for both copies. Other points in the tested route use about 10.7 KiB.
The codec's hard limit is 14,336 bytes, so even two maximum-sized notes fit
within a blank 32 KiB Pak. Other occupied pages can cause a full-media error.
The format does not promise recovery from arbitrary filesystem metadata or
electrical damage; the tested CRC fallback assumes the filesystem mounts.

## Snapshot format

`snapshot.c` emits big-endian, versioned `MR64SV01` records without C
pointers or padding. A 40-byte header contains:

| Offset | Field |
| ---: | --- |
| 0 | Eight-byte magic/version |
| 8 | Total byte length, uint32 |
| 12 | CRC32, uint32; its own four bytes are zero during calculation |
| 16 | Converted gameplay asset-set CRC32, uint32 |
| 20 | Generation, uint32 |
| 24 | Six uint16 counts: bodies, events, actors, pickups, animation bindings, rooms |
| 36 | Reserved uint32, zero |

`saveid.bin` hashes the deterministic level, object, event, actor,
animation/program, gameplay, portal, factory, particle and combat bundles. It prevents loading progress
against different converted gameplay data. Schema changes require a format
version change too. The checksum is standard IEEE CRC32; it is integrity
checking, not cryptographic authentication.

The payload includes player position/velocity/view, contacts, seen rooms,
health, attacks and rope state; campaign hats/deaths/time/regeneration;
body path clocks/directions/enabled/wake state; event flags, counters and
pending actions; enemy state and damage; taken pickups; and animation
frames/rates, selections and private random state. Static asset pointers
remain attached to the loaded level. Derived body transforms are recomputed;
the host proof checks all of them against their pre-reset values.

The reader checks bounds, counts, boolean values, finite floats, room and
rope indices, action/clip/definition indices, length, checksum and asset ID.
It validates once without applying values, then restores in a second pass.
An invalid save therefore cannot partially move the player or reset enemies.

## Audio and persistence

Gameplay remains paused during blocking SI filesystem work. AI is drained
and closed for intentional silence, then reinitialized with its original
rate, buffer size and 240 ms headroom. Mixer time/state stays intact;
loading resets voices and starts the saved room's music. Output resumes
through a freshly primed push buffer ring. Two earlier attempts to switch
between push buffers and a silence callback left different ring cursors
and starved subsequent playback; [decision 19](DECISIONS.md) records that
failure and the change of method.

The earlier description of `audio_init(..., 6)` as six buffers was wrong:
the pinned API treats `6` as a legacy latency argument. It allocates 240 ms
of headroom, carved by the mixer into fifteen 512-frame buffers at NTSC.
The code now uses the explicit latency macro and retains the buffer size
when reinitializing AI. See [N64_AUDIO](N64_AUDIO.md).

For automation, `run_ares.py --save-memory --save-dir <private-dir>` enables
ares 148 autosave and waits at least 31 host seconds after the ROM's done
marker. The [ares source](https://raw.githubusercontent.com/ares-emulator/ares/v148/desktop-ui/program/program.cpp)
uses a thirty-second autosave timer. The resulting `.pak` stays under
ignored `build/n64/`; the reboot run uses that same private directory.
Ordinary baseline runs retain isolated settings and do not save memory.

## Proof commands

```sh
python3 -m unittest discover -s tests
bash scripts/n64/pak.sh <fresh-label>
bash scripts/n64/check.sh <fresh-baseline-label>
```

The Pak script earns the boss checkpoint using the recorded controller
inputs, saves it, resets the session, loads it through the actual SI/Pak
filesystem, checks snapshot bytes and body transforms, and finishes Temple.
It then waits for the private image to reach disk, reboots ares, loads the
note and runs the remaining input suffix. The fixture's input cursor is
test metadata, not part of a normal progress save. Native event checks and
exact host/ROM state checks remain separate.

Additional synthetic ROMs test the pause-menu buttons, absent accessory,
generation rotation, payload corruption/fallback, full data pages, full note
table and preservation of an unrelated sentinel note. The filesystem
fixture refuses to write unless its private test Pak is empty. Synthetic
protocol/media tests do not count as native gameplay evidence. Current
results belong in [N4 evidence](evidence/N4/controller-pak/RESULT.md).

## Lifecycle version (factory lifecycle slice)

Factory and movable state advances the snapshot codec to `MR64SV03`. Actor identity
generation, remaining/elapsed death time, orientation/spin and cached
contact forces are persistent;
factory ON state uses its event counter. Queued production drains before a
save point and is never left pending across a completed tick. Pak ownership
and the codec use one shared version constant; the factory and particle bundles join the
asset signature. Older/incompatible media remains untouched.

Version-three host checkpoints including both feather bursts and the full
Temple reset/load preserve 13,192–13,204 bytes and derived transforms.
Emitter countdowns, RNG and production counts persist; the bounded two-second
particle pool is transient and clears on load. The displayed
treasure total stays fixed while validation permits the additional factory
pickup. These are host proofs; real version-3 Pak/reboot evidence still needs
to replace the older figures above after final integration.

The body-depth slice keeps SV03. Thirteen additional host checkpoints restore
all joint and per-part draw matrices exactly, including late Waterway/Gog death
phases. Geometry scale is derived from saved death elapsed time and model depth;
no render matrices enter the payload. OB06 changes the asset signature. This
host evidence does not replace the pending final real Pak/reboot proof.

## Clip transitions (version 4)

`MR64SV04` adds previous clip, frozen previous frame and blend elapsed to each
animation binding, ten bytes each / 180 bytes for Temple. The complete state
is 13,372 bytes, below the 14,336-byte cap. Validation rejects out-of-range
clips, negative frames and clocks outside 0–0.3 seconds before mutating state.
Reset/factory reuse clears transition identity. Fifteen additional host
checkpoints preserve both joint and draw matrices exactly during the guard
and complete Temple routes. Existing incompatible notes remain untouched;
actual final version-4 Controller Pak/reboot proof is still pending.

## Pending hits (version 5)

`MR64SV05` persists hit-active, pending health strength and accepted-hit pulse
per actor (nine bytes each / ninety bytes for Temple). A complete checkpoint
is 13,462 bytes. Twelve completed-tick host checkpoints, including pending
eagle hits, restore all joint/draw matrices exactly and preserve the complete
controller replay. Factory reuse and restart clear old pending identity.
MR64CB01 joins the asset signature. These host checks do not replace the
pending final version-5 real Pak/reboot proof; incompatible notes stay untouched.


## Final actual SV05 evidence

[Final Pak/controls proof](evidence/N4/final-pak-controls/RESULT.md) supersedes
all pending actual-media notes above. Engine `3e40560` saves/restores a
13,468-byte earned checkpoint through actual emulated SI/Pak I/O, then a new
ares process loads it and finishes 2,421 exact states. The writer's full
26,421 states and the reboot match the ordinary host route; the read-only Pak
image stays identical. Variable contact caches account for the six bytes
above the 13,462-byte host checkpoints. Both use 53 pages per rotating slot.
Final-asset menu/missing/full/corrupt-generation/unrelated-note/incompatible
fixtures pass on explicitly fresh private media. Physical accessories and
arbitrary electrical/filesystem failures remain unverified.

## N5 optional swimming state and codec capacity

The swimming slice retains SV05's dry record layout byte for byte. Header
bytes 38–39 now hold feature flags: 0 for the legacy layout, 1 for a 13-byte
appendix (air, stroke clock, pitch rate and mode). Unknown flags and wet
records without swimming configuration fail validation. Old layouts reset
these fields to dry defaults. The wet bundle participates in the asset ID.

The portable codec now allows 32,768 bytes. Controller Pak writes separately
retain the 14,336-byte two-generation ceiling and return SAVE TOO LARGE before
opening a target note. Normal T2 needs 16,736–16,742 bytes in the opening;
its six host restores pass, but **T2 Pak integration remains open**. Compact
campaign serialization or another explicitly tested storage policy is needed.
This supersedes the earlier statement that the codec itself enforces 14,336.

The SW02 surface-force bundle leaves the snapshot appendix unchanged. Its new
static parameters/event flags change the asset ID. Current T2 opening-to-BALL
host snapshots use 16,864–16,870 bytes and retain the explicit Pak-too-large
result; source snapshots from different asset exports are not interchangeable.

The bumper slice stores activation serials in existing event counters, so SV05
layout remains unchanged. Bumper geometry is derived on load; audio caches
resynchronize to avoid replaying old cues. Normal-start LILINK host snapshots
use 17,568–17,574 bytes. An actual ROM 17,568-byte reset/load/rewrite at the first
BOPPER hit passes and the remaining pads finish. This memory-codec component
does not prove T2 Controller Pak storage; its write ceiling is unchanged.

## N5 optional inventory state

[Inventory evidence](evidence/N5/inventory/RESULT.md) adds SV05 feature bit 2:
a u16 item count followed by u32 stock values, after any swimming appendix.
Flags 0/1 keep their exact formats; flags 2/3 add dry/wet inventory. Unknown
flags, missing configuration and mismatched item counts reject atomically;
legacy layouts reset stock to empty. The static bundle affects the asset ID.
T2 adds 30 bytes: six 17,598–17,604-byte host restores and the actual ROM's
17,598-byte earned-SKEY reset/load/rewrite pass, followed by ordinary lock
consumption. T2 still exceeds the unchanged 14,336-byte Controller Pak ceiling.

The static-face collision correction changes `level.bin` and therefore its
save asset ID. Current Temple proof `t2-well-pak-20261119-1` retains the
13,468-byte earned checkpoint, exact 26,321-state writer and 2,321-state
fresh-process continuation with unchanged Pak bytes on read. Prior exports
remain intentionally incompatible; no snapshot layout or Pak capacity change
is introduced by that correction.

## N5 physical swimming orientation

The [SW03/water-wheel slice](evidence/N5/swim-orientation/RESULT.md) adds optional
feature bit 4, requiring bit 1 and SW03 configuration. Its additional f32 body
pitch follows the existing swimming mode byte, before any inventory appendix.
Flags 5/7 therefore have a seventeen-byte swimming extension, without/with
inventory. Camera pitch remains in the original player payload. Unknown bits,
incompatible configuration and nonfinite/out-of-range physical pitch reject
atomically. Older wet flags 1/3 derive physical pitch from camera pitch; dry
flags 0/2 reset it to zero. Legacy dry wire bytes remain unchanged.

The final T2 export has asset ID `a5d6f6b7`. Actual 17,666-byte in-ROM
save/reset/load/rewrite checks pass both during camera/body divergence and at
zero air while health drains. The continuation refills air, consumes the earned
water key and clears the wheel. These are memory-codec checks; the unchanged
14,336-byte Pak write ceiling still excludes T2 saves.

Current Temple's checkpoint is 13,852 bytes, with asset ID `73e7bfc3`. Its
earned writer/reset/load proof is `t1-surface-dive-pak-20261119-1`. A fresh
final-kernel reader in `t1-surface-dive-pak-final-reader-20261119-1` resumes
2,529 exact states and completes Temple without changing the Pak image.

## N5 compact path clocks

[Compact-save evidence](evidence/N5/sparse-pak/RESULT.md) introduces SV05
feature bit 8. Each body retains its eight flag/direction bytes, followed by
`path_count` f32 angular clocks and `path_count` f32 linear clocks, rather
than three of each. The loaded, asset-bound body instance provides the count
(0–3); it is not duplicated in the record. Omitted slots restore to positive
zero. All other fields and appendices retain their existing order.

The writer validates and measures the dense form first. Dense records at or
below 14,336 bytes retain their existing bytes. Larger records use bit 8 only
if every omitted slot contains positive-zero bits and metadata is valid.
Signed zero or nonzero unused state preserves dense serialization; nonfinite
state is rejected. Selection does not depend on caller buffer capacity. New
readers accept both forms; older executables reject unknown bit 8. This does
not raise the two-generation Pak limit or guarantee every future state fits.

Current T2 (`78d03c25`) saves 5,960 unused clock bytes, producing 11,706-byte
records. Current Temple (`ddb9f046`) retains its dense 13,852-byte checkpoint.
Host full-T2 and all 80 synthetic/host tests pass. Actual two-generation T2
Pak/reboot/corrupt-newest fallback and the old Temple reader pass; the full
save-inclusive AV run completes 24,002 frames at 30.4281368 fps with a
5,634,048-byte peak. The linked evidence records synchronous save pauses,
local hitches, native/UI scope and remaining full-game requirements.


## Persistent automatic camera target

The Temple camera slice adds SV05 feature bit 16 and one boolean byte after
all existing appendices. It stores the automatic downward target separately
from current camera pitch: a player can hold Up while the released view still
needs to return down. New readers reject values other than 0/1 before applying
any state. Existing field offsets remain unchanged. New records grow by one
byte and may therefore cross the existing compact-layout threshold.

Records without bit 16 remain readable. They reconstruct the previous
stateless target from dry, unattached, ungrounded downward speed greater than
5 units/s. Older records cannot recover an unrecorded target during a manual
glance or slow fall. Older executables reject the new feature explicitly;
candidate 12 and its media stay preserved. Synthetic legacy fixtures cover
slow/fast fall and corruption atomicity. Actual new-Pak/reboot and older-Pak
continuation pass: the new checkpoint is 13,853 bytes, and both readers match
all 2,529 remaining states with media unchanged. See the
[camera evidence](evidence/N5/temple-camera/RESULT.md).


## Room drawing precision and asset identity

Static-room coordinates now start at a 1,024-unit packing cap. Canonical
pre-conforming save identity retains its historical 512-unit cap, including
the original per-room range fallback. Actual level hashes still identify the
drawing data; changes to logical geometry or gameplay still change save identity.
Temple retains asset ID ddb9f046. Actual fresh-process readers for both the
older earned Pak and camera-format Pak match 2,529 continuation states each,
with media byte-identical and eight inspected images. This adds no codec
feature or save-write timing claim. See
[room-precision evidence](evidence/N5/room-precision/RESULT.md).


## Continuous-particle prototype (not yet admitted by retail conversion)

The PT02 foundation uses SV05 feature bit 32. This bit is required
exactly when the loaded scene uses continuous emitters. After emitter clocks,
the extension stores pool capacity and active count (u16), births/expired/
rejected counters (u32), peak occupancy (u16), then one 152-byte record per live
slot. Each record contains slot/emitter indices (u16), remaining lifetime (f32),
scale (3 f32), sound-active/pending booleans (2 u8), elapsed request time (f32),
and the existing mutable actor fields
(126 bytes). Sparse records precede optional swimming/inventory/fall-view data.
Static actor definitions are rebound from emitter identity; occupied extent
and collision caches are derived rather than serialized.

Checksum-valid duplicate/out-of-range slots, over-budget per-emitter counts,
invalid lifetimes/scale/booleans/rooms and non-finite floats fail validation
before mutation. Float decoding rejects NaN/infinity bit patterns before any
ordered comparison, avoiding a MIPS exception observed in the first component
run. PT01 retains its previous clock-only encoding and clears transient
particles on load. Current and base legacy synthetic fixtures emit identical
bytes. Actual new-feature Controller Pak, complete scene save-size budgets and
retail continuation remain open. Synthetic queued-request restoration reproduces
the same remaining delay and subsequent serialized state. See
[component evidence](evidence/N5/continuous-particles/RESULT.md).

Configured particle lights additionally require feature bit 64 (and bit 32).
Each light-bearing live slot appends 29 bytes after the 152-byte base: active
boolean, clock f32, color 3 f32 and child position 3 f32. Its total is 181 bytes;
non-light slots retain 152. Position is the light's preceding-parent position,
not the actor's already-updated pose. Clock bounds, finite fields, nonnegative
colors and booleans validate before mutation. Births retain white at clock zero,
so color is explicitly stored. The synthetic N64 probe restores byte-identical
state and continuation; nine checksum-valid light corruptions reject atomically.
Legacy serialized bytes remain identical (`legacy-save-compatibility-light`).
Full retail save budgets and new-feature Controller Pak evidence remain open.

An explicitly bound shared light order additionally requires feature bit 128,
which requires bit 64. After the sparse particle records, this adds capacity,
particle-ID base and count (three u16), followed by count ordered scene IDs
(u16 each). IDs include static and pooled lights; the pool owns the contiguous
range `[base, base + particle_capacity)`. The header must match that configuration.
IDs must be unique/in range, and reserved-ID membership must exactly match live
active particle lights. Bit 128 preserves interleaved IDs; the separate bit-256
section below preserves authored static-light state.

A synthetic shared order survives restore-plus-eight-tick continuation on N64.
Eight checksum-valid ordering corruptions reject before mutation. Unbound light
scenes retain the prior bit-64 layout, and legacy fixture bytes remain identical
(`legacy-save-compatibility-order`). Full scene budgets, gameplay sequencing and
new-feature Controller Pak evidence remain open.

## Optional authored scene lights (SV05 bit 256)

Register `world.scene_lights` to include this section. The 16-bit feature word
now reads both header bytes. Unknown features, missing scene configuration,
wrong descriptor identity/count/capacity/initial seed, bad fields or inconsistent
shared static/pooled membership reject before any game state changes. Existing
records without a scene registration remain byte-identical.

The appended section begins with count/capacity u16, descriptor-byte identity,
initial seed and current random u32, then a 29-byte default source (position3,
intensity, direction3 f32 and kind u8). Standalone scenes add count u16 plus
ordered u16 IDs; shared particle scenes reuse bit 128's validated list. Each
static descriptor uses 56 bytes for event u16, active/fading u8, fraction/target/
rate f32, cached position3/intensity/direction3 f32 and RGB3 f32. Optional flicker
adds two f32. KEY nodes store clock then cached RGB3; CHANNEL nodes store cached RGB3 then
two f32 per selected channel; MULTIPLY nodes store cached RGB3. Definitions, pointers and scratch stay out of
saves. Hidden cached poses and valid finite negative fade state are preserved.

The real 37-light component adds 2,657 bytes. Host/N64 restore/replay, malformed
state rejection, shared-pool ordering and legacy byte compatibility pass. The
9,858-byte real body/event/light component excludes other full gameplay state;
complete live/checkpoint budgets and new-feature earned Controller Pak/fresh
process evidence remain open. See
[component evidence](evidence/N5/continuous-particles/RESULT.md).

The optional normal Temple controller path now passes an earned ares Pak save at
input 24,000: **12,810 bytes / 51 pages**, feature word **280**, CRC **86fb438d**.
Reset/load preserves the writer's complete 26,529-state route; a fresh process
matches all 2,529 remaining states and leaves the virtual Pak byte-identical.
This replaces the earlier component-only status for Temple. Complete Cat and
other new-level budgets, feature-specific missing/full/corrupt/unrelated-note
checks, and physical hardware retain their separate open status.


Experimental LV05 flat room materials retain the LV04 canonical logical level
identity when scene controllers/messages are identical. Room material and scratch
bundles do not change that identity. This is rendering compatibility only; the
experimental visual path still needs native fidelity and full runtime gates.

The subsequent native palette-transfer correction changes only derived drawing
colors. It does not change converted bundles, canonical asset ID or serialized
controller state. The corrected normal Temple route is verified separately;
no corrected-variant earned Pak run is claimed.

## Moving a standalone Temple Pak between Gopher64 builds

Gopher64 v1.2.2 names its four-port Pak image after the cartridge title and the SHA-256 of the canonical big-endian ROM. A different Temple binary can therefore start with an empty Pak even when both builds use the same level save identity. Close Gopher64 first. To bring a previous review's Pak into a fresh save directory, run

```sh
python3 scripts/n64/copy_temple_gopher_pak.py \
    /path/to/previous/Temple-N64-Review /path/to/new/Temple-N64-Review \
    /path/to/previous/portable_data/data/saves /path/to/new/portable_data/data/saves
```

The tool verifies both review ROMs against their manifests, compares the level save identities and copies the complete four-port image under the destination name. It stops if that name already exists. Use the destination folder from a fresh Gopher64 profile in that case. The original Pak stays in place.

The prewarmed and room-indexed production ROMs each cold-loaded the other's 12,812-byte note in a new Gopher64 process. Both accepted movement after loading. The earlier note retained CRC `99578c61` and the newer note retained CRC `177ae6c9`. Both source profiles matched their pre-test file hashes. Retaining the old filename alone produced an empty-slot result in the updated ROM.

### Capacity and interrupted creation of named campaign profiles

The assembled campaign checks both free Controller Pak pages and free directory entries before reserving a note for its player list. When the older directory generation already exists, its page and directory entry are available for replacement. A full Pak can therefore switch between existing players when the older copy has enough space. A zero-byte directory left by an interrupted creation can be retried. Unrecognized nonempty data and the newest committed directory stay intact.

The host filesystem regression exercises an exhausted page table, an exhausted note table, an empty first note, reuse on a full Pak, recovery of the previous valid generation after corruption, and preservation of an unrelated file at the other directory path. It also checks independent normal, boss and bonus filenames. The development Mac passed all 220 tests on this branch. The integrated revision passed 221 tests.

### Named players and original saves across cold starts

On the integrated campaign, the Gopher64 controller probe created MAX and B and saved a 12,829-byte Temple checkpoint for each. Both first-generation notes had distinct CRCs (MAX `ffd9041e`, B `21724080`). Selecting MAX recovered his original note. A fresh emulator loaded the retained MAX selection, recovered the same note and verified an empty Original saves slot on that test Pak.

A separate check used the production 62,259,200-byte cartridge and ordinary controller input. Starting with a copy of an older Temple Pak, the title's Players screen created A. A had an empty Load Game slot. After restarting, the title retained A. Returning to Original saves restored the older 12,859-byte generation-1 checkpoint (CRC `1d713705`) at 391.203064 seconds. Max moved and paused after the load. The donor Pak matched its original bytes. Private inputs, logs and screenshots are in the integration worktree under `build/integration/title-*` and `build/integration/legacy-*`.


### Signed-material campaign restore checks

All nine normal routes reached their recorded exits after 32 in-memory save/restart/load checks per route. A second pass used the same 32 positions and a synthetic populated campaign map with nine Boss Start records, enemy counters, all bonus access bits and a mixture of partial and perfect bonus results. Both passes reproduced the complete uninterrupted host CSV for every stage. Each restore also rewrote the note and compared its bytes, the body transforms and the actor draw transforms. Four additional restores per stage covered specific route events including the Dragonfly swim and Rat Race regeneration. In total the 612 restores exercised 437,467 ordinary inputs per campaign pass.

| Stage | Largest stage-only sample | Largest sample with populated map |
| --- | ---: | ---: |
| t1 | 12,826 | 13,037 |
| rec | 14,334 | 14,322 |
| un | 14,320 | 12,367 |
| water | 14,237 | 14,111 |
| platter | 12,181 | 12,392 |
| flingy | 13,356 | 13,567 |
| t2 | 14,135 | 14,336 |
| christ | 13,452 | 13,663 |
| wood | 14,046 | 14,257 |

Sizes are serialized bytes. The largest populated-map Spikes sample exactly filled the 14,336-byte note limit. The compact representations become active at different sizes, so a populated Lair map can yield a smaller note. These are sampled sizes. The map fixture measures save capacity independently of earning its contents through the frontend.

Cat Caves produced 14,334-byte notes on consecutive inputs 5,404 and 5,405. Each was exported with the staged asset ID. The SDK Controller Pak tool wrote both to an empty 32 KiB image as CAT CAVES.A and CAT CAVES.B, found no filesystem issues, and extracted both payloads unchanged. This exercise used a new private image. Cold emulator loads and physical Pak writes have separate checks.

To reproduce the stage-only sweep, pass the normal-stage route to the feedback simulator with `--inputs-from`, fixed 16 ms inputs, and `MR64_SNAPSHOT_TICKS` set to 1, the 30 interior multiples of the recording length divided by 31 (rounded down), and the penultimate input. Compare the resulting full CSV with the uninterrupted run. Private receipts are in the native-landings worktree under `build/landing/campaign-sweep.json`, `map-sweep.json`, `campaign-restore.json` and `cat-limit/`.

### Saving during hard-landing recovery

A GP02 hard landing can leave Max in locomotion mode 6 for three seconds. The save stores elapsed recovery time at full float precision only while recovery is active. The pre-existing view byte identifies the extra four bytes. Reading an ordinary or older record clears recovery. A snapshot probe verifies the older layout, exact timer restoration and rejection of an active recovery record on a stage without landing materials.

Four lower-cave control sequences each restored at six points spanning contact, recovery and the return to ordinary movement. Each complete host trace matched the same run without restores. Two actual Cat Caves notes exported during recovery (ticks 6,490 and 6,552) occupied 13,726 bytes each. Both notes fitted on the same freshly formatted private 32 KiB Pak image, passed the libdragon filesystem check and extracted byte for byte. Another 36 restores across the nine complete normal routes matched every reference row. Physical Pak and cold-emulator recovery during this specific effect remain unverified.

### Cold host load during Cat Caves recovery

The feedback simulator accepts a host-exported raw note via `MR64_SNAPSHOT_IMPORT`. It reads the current stage's asset identifier and validates the note before accepting controls. Host exports use the controller tick for their generation. Send inputs starting at that tick to continue a recorded route.

Each of the two lower-cave coast notes was extracted from the private Pak image and loaded in a fresh simulator process. All 215 rows from generation 6,490 and all 153 rows from generation 6,552 matched the uninterrupted trace, including the return from mode 6 to mode 1. A second private image contained notes from ticks 6,464 and 6,610 of the full normal route. Both fresh processes reached ENDIT with 74 treasures, 68,400 points and three hats. Their 49,387 and 49,241 rows matched exactly, including the loaded state. A checksum-damaged note and a Cat note opened against Lair assets both failed before the first gameplay row.

The assembled diagnostic `n5_cold_landing.z64` uses the ordinary title's Load Game and Cat Caves selection. The queued ares cases use copies of the idle-route image, first with both notes intact, then with the newer note's checksum invalid. The older note remains valid in the second image. Run `n64/tools/check_cold_landing.py <host.csv> <ares-log> <generation>` for each case to compare every sampled player position, orientation, mode, time, health and score through the first 16 ordinary inputs. Cartridge results remain pending.

### Checking a standalone ParaLLEl cold load against the saved bytes

Run `python3 n64/tools/check_temple_cold_save.py FIRST_LOG COLD_LOG SAVE_RAM` on an ordinary Temple save followed by a fresh launch and Load Game from the title. The checker reads the port-one Controller Pak directory in a ParaLLEl-N64 save RAM file and follows the note's allocation chain. It compares the snapshot size, generation and full CRC with the saved and loaded receipts, then checks that the title returned to gameplay with the original stage clock. It also validates the snapshot’s internal CRC with the header checksum field zeroed, as the cartridge does. The Android slide-demo note passed this check. A private copy with a damaged header checksum was rejected even when the outer CRC receipts and pose checksum matched the modified bytes.

Two separate desktop RetroArch runs each restored a 12,816-byte generation-one Temple note across 51 pages. One returned to 10.703919 seconds with CRC `f9780a98`; the other returned to 10.671920 seconds with CRC `90c56e50`. Changing one payload byte in a test copy made the check fail.

The current portable simulator also reopened both of those earlier cartridge saves using the current Temple demo assets. Each restored Max in NGCAVE and accepted 520 neutral controller inputs at 16 ms. Across the two cold desktop cartridge runs, all four subsequent gameplay samples matched the simulator on the stage clock, three position coordinates and hats at the logged precision. The earliest sample was seven inputs after restoring the stock save and caught Max still falling. The latest was 425 inputs after restoring the indexed save. Changing the host position at the seventh input made the comparison fail.

For this check, copy bytes 2,048 through 34,815 inclusive from the libretro save RAM file into a fresh private Pak file. Run the SDK's `cpaktool test` and `cpaktool extract` on the copy. Set `MR64_SNAPSHOT_IMPORT` to the extracted Temple note, `MR64_START_FIRST=1` and `MR64_SIM_LEVEL` to the matching converted Temple level. With a valid recording header in `MR64_SIM_RECORDING`, run `bash scripts/n64/sim.sh TRACE feedback` and supply one `0 0.016` line per neutral input, followed by `STOP`. Add `--neutral-host-trace TRACE` to the cold-save checker invocation above. It verifies the simulator's starting position directly against the serialized note and requires a later running cartridge sample. For a run using other controls, reproduce its input sequence before drawing a movement comparison.

### Saving a directional first-person strike

A save made during a hook, roundhouse or airborne kick stores its visual
variant in an eight-byte trailer after the ordinary snapshot. Its checksum
covers the snapshot and the variant. Earlier builds read the ordinary
snapshot up to its declared length. A missing or damaged trailer restores
the ordinary straight pose while preserving the saved position, score and
attack recovery.

A host round trip used independent readers and writers from the current
tree and revision `10ba296` on a fresh test card. The older reader opened a
generation-one directional kick at 111 points and 0.75 health, then saved
generation two. The current reader reopened generation two. The Pak probe
also checks the legacy bytes and the damaged-trailer recovery.

### Pausing and cold-loading in the middle of a jump

The jump trial stores a twelve-byte optional trailer when the legs are
animating after takeoff. Its checksum covers the playable snapshot and
any preceding directional-strike trailer. An intact strike trailer can
still restore a hook if the later jump trailer is damaged. Old cartridges
read the ordinary snapshot through its header length.

On Android ParaLLEl the standalone Temple cartridge jumped, paused in
midair and wrote generation one at 15.455858 stage seconds. A fresh process
loaded the note from the title screen at the same time with the same
0.255999714 seconds elapsed in the jump animation. The playable snapshot
was 12,816 bytes (CRC `b4851a77`), and the note including the jump trailer
occupied 12,828 bytes on 51 pages. The resumed audio contained 55,458
stereo frames. The preceding lighting cartridge loaded a separate copy of
the new card at the same stage time and resumed with stereo audio.
Changing a jump-time byte in a private copy failed the cold-save checker.

### Cold-loading a held stomp

The standalone Android cartridge saved while kick was still held in midair.
A fresh core process loaded generation one at the saved stage time of
15.423859 seconds and resumed play through 17.007898 seconds. The Controller
Pak recorded pose 4 (stomp), a 12,816-byte snapshot with CRC `6e3aaceb`,
and its eight-byte pose trailer in 51 pages. Resumed audio contained 55,460
stereo frames. The host snapshot probe also restored the active stomp's
elapsed time past the ordinary strike duration. To require the stomp trailer
in a matching private save and cold-load run, pass `--expected-strike-pose 4`
to `n64/tools/check_temple_cold_save.py`.

### Cold-loading a walking pose

The standalone Android Temple cartridge paused during a forward stride
and saved generation one at 15.103863 stage seconds. A fresh process loaded
Max at that time and at the same walk animation frame, 16.942346573. The
checker verified the twelve-byte walk trailer against both logs and its CRC.
The note occupied 51 pages, with 12,816 snapshot bytes and 12,828 stored
bytes. Play advanced to 16.511875 seconds with 55,458 resumed stereo frames.

The previous held-stomp cartridge loaded a separate copy of the same note
(CRC `0bd772b9`) and resumed with 55,460 stereo frames. The walk and jump
trailers occupy the same optional slot because Max can only be in one of
those motions at a time.

### Partial-stick turns after an Android cold load

The feedback simulator accepts two optional signed N64 stick bytes after
the usual key mask and simulation step. For example, `0 .016 56 0`
turns right with 70% stick travel. The cartridge and host share the stick
mapping, including clamping and the directional action thresholds.
Two-field input continues to use the original digital controls.

Three Android ParaLLEl runs turned right for 35 simulation ticks after
loading an earlier save. The core harness supplied 24,576 on the
libretro horizontal axis. Replaying raw N64 X = 56 on the host matched
the observed response. This value was inferred from the cartridge motion.
At the first held tick and the first released tick, all six position,
heading and stage-clock samples matched to the six logged decimal places.

| Restored note | Stage | Heading on engagement | Heading on release |
| --- | --- | ---: | ---: |
| Earlier standalone Temple A | NGCAVE | 0.002384 | 0.994381 |
| Campaign Cat Caves B | NEWJAG | −0.369302 | 0.622695 |
| Fallback to earned Cat Caves A | NEWJAG | −1.424791 | −0.432794 |

The standalone host trace using digital input matched the earlier digital
trace byte for byte. That full-stick turn reached 1.422061 radians at
release. Physical controller mapping still needs an on-device check.

### Resuming the revised Lair route inside HBOSS

The 49,262-input Lair route entered normally at ASTARTT. A fresh host simulator exported the ordinary LAVALORD.A note at tick 39,000 in HBOSS with 16,700 points, 18 treasures, three hats and a stage clock of 623.827209 seconds. The 14,243-byte note had full CRC `285523b8`. The SDK accepted it on a new private Controller Pak. A separate host process restored it and matched all 10,264 reference rows from load through the UNDONE exit at 787.945007 seconds. The fresh run also matched all 39,001 rows checked around the save.

This comparison uses the revised Lair recording. The older 48,960-input recording ends in TICTACT when played with the updated physics. It remains the reference for the earlier cartridge that recorded it. Verification of this new HBOSS note in the Android campaign is pending.

### Circus jump and gait in a portable snapshot

The Pak reader originally zeroed jump and gait values after loading a valid portable snapshot with no motion footer. It now keeps the decoded pose unless a valid motion footer overrides it. Ordinary cartridge saves still use their backward-compatible base record and optional footer. Regression checks load both inline jump and walking poses through the Pak reader and retain its damaged-footer test.

The host build of the cartridge Pak reader and writer exercised the 42,568-input normal Circus route with first-person rendering state enabled. Two saves in BASHOOT2 captured tick 16,000 and the jump at tick 17,755. A fresh process loaded generation two at 284.093933 stage seconds and matched all 24,815 remaining state rows through ENDIT, including the loaded row. Damaging the newer base record on a separate copy selected generation one and matched all 26,570 rows through the same 22,000-point exit. Both reads preserved their input files.

For the jump saved directly by the portable codec, the previous reader lost the pose on the load tick. The corrected reader matched every sampled jump, active gait and strike pose through the exit. The SDK accepted both 13,312-byte notes on a private 32 KiB Pak. The standalone Temple and assembled campaign passed their cartridge filesystem checks. Android playback of this Circus save remains pending.

### Standalone Temple walking pose at the late PLACE save

The 84,012-input perfect route saved in PLACE at tick 81,000 with 47,450 points, 69 treasures and two hats. The standalone Pak writer recorded generation two at 1,295.458130 stage seconds and walking animation frame 28.197626114. The host build of the cartridge reader loaded that note in a fresh process and matched all 3,014 gameplay states through SEEYA at 61,450 points. With a damaged newer note in a separate copy, the reader selected the earlier save and matched all 3,274 states through the same exit. Neither load modified its input notes.

On a portable-codec note with the same pose written inside the base record, the previous Pak reader differed from the reference animation on 42 ticks. The corrected reader matched every active pose through the exit. The walking phase advanced to 28.997625351 on the first input after loading. Position and score alone matched with both readers.

### Resuming Temple on the opening slide

With the experimental Temple collision model, the next movement step depends on the gravity and drag from the preceding step while Max is touching a surface. Before the fix, loading at tick 529 changed vertical velocity on the very next input. At tick 537 Max touched two surfaces and the same error recurred.

With that force recorded, fresh host processes matched every recorded gameplay row from each save through tick 1,700 (1,172 and 1,164 rows respectively, including the load tick). A third portable save in PLACE at tick 63,000 matched all 2,338 rows through the 84/84 exit.

The host also ran the cartridge Controller Pak reader and writer against private test notes. The two notes occupied 12,836 and 12,840 bytes. A fresh process selected the newer note and reproduced the two-surface replay. Corrupting the newer note in a copy selected the earlier generation and reproduced the one-surface replay. The previous cartridge format can still read the base record. The optional force footer carries the base checksum so stale bytes in a Pak page can be distinguished from the current save. The regression test also covers a damaged force footer with intact base data.

The rebuilt interactive ROM also booted in the ParaLLEl-N64 core on virtual Android 15 with Angrylion graphics and CXD4 RSP. Ordinary menu and controller inputs entered Temple, reached the cave and saved to a new private Pak at 14.015877 stage seconds. A fresh Android process restored generation one with the same checksum (`68fd6e45`), shuffle direction and walk frame (2.731696129). After loading, Max moved and turned, and the core delivered 55,458 stereo frames with peaks of 2,015 and 2,062. This cartridge test exercised the cave save. The two mid-slide restores above ran on the host. The tested little-endian interactive ROM has SHA-256 `a963942b995223d3e0535e7f31cab9c179d4433578415c96abf02927e08f68a6`.

### Android cartridge restores on the Temple slide

Two fresh Android 15 ParaLLEl-N64 processes loaded private 32 KiB Controller Paks from the interactive cartridge's menu. The first selected generation two (8.575947 stage seconds) on two surfaces in FUNNEL. On a separate Pak with a corrupted newer note, the cartridge selected generation one (8.447948 seconds) on a single surface. Both tests used the same notes verified by the host above.

The test driver let Max slide, turned him in place and released the stick. At the onset and release of the turn, each cartridge position (all three coordinates) and stage time agreed to all six logged decimals with a fresh host simulation. The host used neutral movement to verify the slide trajectory. Yaw was excluded because the driver applied an analog turn. Each Android process delivered 55,458 resumed stereo frames before pausing. The earlier interactive ROM and the rebuilt ROM with the shared authored-plane query both passed. The latter has SHA-256 `92063339fe9539c54c1711f8fa1ca37571674eafcd4e9d38f642d5b510fe6426`.

### Standalone Temple saves across the sprite update

The portable host exported three notes from the previous standalone Temple
assets on the ordinary 84-treasure route. Two fresh 32 KiB Controller Pak
images each carried the FUNNEL note in slot A, a later note in slot B and
a separate 1,024-byte control note. The SDK integrity check passed for both
cards. Extraction returned every note byte for byte.

| Point on the route | Tick | Payload bytes | Remaining inputs to clear |
| --- | ---: | ---: | ---: |
| Moving down the slide in FUNNEL | 640 | 12,812 | 75,100 |
| TREASURE with 83 pickups, one input before the last pickup | 75,410 | 12,833 | 330 |
| Falling into the SEEYA exit with 84 pickups | 75,725 | 12,808 | 15 |

Separate processes loaded the three extracted payloads using the rebuilt
standalone assets. All 30 recorded gameplay fields matched on the load frame
and after every remaining input. Each reached SEEYA with 61,450 points and
84/84 treasures. The last fifteen inputs from the SEEYA note were neutral.
The Android title-menu load, results and Play Again check for that card is
queued on the interactive standalone ROM.

### Controller Pak read errors during save selection

A failed header read could look like an empty note. A failed payload or
footer read could also leave incomplete information for choosing the slot
to replace. The standalone and assembled writers now stop with the existing
Controller Pak I/O message when either slot cannot be read. The loader also
checks for an I/O error when reopening the selected note. An intact read of
a damaged checksum still allows recovery from the other valid generation.
The campaign's player directory uses the same read-error handling.

Host fault injection covered header, payload and footer reads, including
the second read immediately before restore. Each failed save preserved the
committed note byte for byte and left the other slot unused. Failed restores
preserved the live player's health. Interrupting a player-directory read
also preserved the selected name and directory generation. The preceding
writer returned success after an injected header error and replaced the only committed 467-byte note with different contents under the same generation. The corrected build also reported I/O failure when opening the newest of two valid notes failed. Once access returned, the original newest generation loaded successfully. The full suite passed 241 tests.
The corrected standalone and campaign ROMs passed their 213-file and
2,736-file filesystem checks. Emulator cold-load checks for these builds
remain pending.

### Cold restore through the standalone Temple scorecard on Android

The Controller Pak read-error revision reopened the earned SEEYA note from
the title screen on virtual Android using ParaLLEl-N64 and CXD4. Slot B,
generation 75,725, restored at 1,211.104492 seconds. Fifteen neutral inputs
later the finished stage clock was 1,211.344360. The captured scorecard
displayed all 84 treasures, 61,450 stage points, a 4,000 health bonus and
65,450 total. Moving the selection to Play Again and confirming started
Temple with three hats, zero points and 0/84 treasures. All 32,768 Controller
Pak bytes were preserved. The original note stayed in private storage.

Run `python3 n64/tools/check_android_perfect_restore.py ANDROID_LOG
SCORECARD.ppm RESTART.ppm` on the exit-reader outputs. The checker verifies
the ordered title/load/results/restart receipts, the complete score tablet
and the restarted score and treasure HUD in the 640 × 240 frontend captures.
Changing one pixel in either region or removing the card-retention receipt
failed its corresponding check. The audio captured around this scorecard
was silent. Resumed gameplay audio is checked separately in the ordinary
mid-stage restore.

### Campaign and bonus saves after the Lair collision change

The portable simulator built from the clean `230a198` source archive
restored an older midpoint save for each of the nine regular stages against
the freshly converted campaign assets. All 217,771 restored and subsequent
player rows matched the recorded regular-stage routes through their exits.

Twelve earlier saves span all nine bonus stages, including four points in
Bonus 9. Their 15,107 restored and subsequent rows matched fresh-start
runs from the prior simulator. All 21 source notes retained their original
bytes. These are fresh-process host checks. The interactive ROMs have
separate Android Controller Pak tests.

### Replaying an Android Pak save with its slide friction

The host feedback simulator accepts a complete SDK-extracted Pak note via
`MR64_PAK_NOTE_IMPORT`. Feed it the stage's converted level and a valid input
recording as for `MR64_SNAPSHOT_IMPORT`. Use the latter for a raw portable
snapshot. The complete-note path shares the cartridge's motion-footer reader,
including the checksum and the previous substep's load used by slide friction.

The standalone and campaign Android playtest ROMs at `230a198` each saved
during the Temple slide. The SDK checked copies of both 32 KiB cards and
extracted notes of 12,852 and 12,869 bytes. Each includes a 36-byte gait and
friction footer. In a host replay using only the standalone base record,
Max's X position differed from the Android turn-onset sample by 0.005697.
With the complete notes, X, Y, Z, heading and stage clock matched the Android
log to all six printed decimals at engagement and release in both games.
The host used the previously measured horizontal stick value of 56.

| Android save | Saved stage seconds | Turn starts | Stick released | Release heading |
| --- | ---: | ---: | ---: | ---: |
| Standalone Temple | 15.279860 | 15.919852 | 16.463873 | 0.959553 |
| Campaign Temple | 15.295860 | 15.967852 | 16.511875 | 0.959553 |

Flipping one checksum-covered friction byte in each scratch copy caused the
host to reject both notes. Both original test cards remained byte-identical.
The standalone and campaign cartridge builds passed their packed-file checks.
The same host binary also restored nine regular-stage snapshots and twelve bonus snapshots and reproduced all 232,878 subsequent reference states.

The same check also covered two earlier Cat Caves saves from Android. The
newest intact slot B restored NEWJAG at 40,900 points. On a separate card
with that slot damaged, Android had loaded slot A. The current host accepted
both extracted good notes, rejected the damaged B, and matched all 121
and 122 rows of the two older analog replays. At stick engagement and
release, the two positions, headings and clocks in each replay matched the
Android log to six decimal places.
