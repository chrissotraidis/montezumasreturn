# Retail progression and player saves

The original U.S. V1.29W engine loads `monte.ga0` for its nine-stage
campaign. Its front end uses `player.lst` to select a profile. A trailing
`*` marks the selected player, and the `.plr` filename uses the first eight
characters of the player name, padded with underscores. A normal native
launch created `Y*\r\n` in `player.lst` and `Y_______.plr` through the original
menus, then reopened both from a fresh process. A fresh native profile is
byte-for-byte identical to the Windows reference profile from CrossOver.

```sh
scripts/verify_native_profile.py build/native/profile-roundtrip
scripts/audit_profile.py path/to/before.plr path/to/after.plr
```

`scripts/audit_profile.py` is read only. It checks for the exact 2,434-byte
format and can show the changed fields and byte ranges between two saves.
The format has no magic header. The identified fields are little endian;
unidentified bytes are opaque.

| Save offset | Meaning |
| --- | --- |
| `0x000`, 4 bytes | Highest unlocked stage index, zero initially. It advances to at least the completed stage's zero-based index plus one. The branching map also uses per-stage state. |
| `0x004`, 20 × `0x51` bytes | Stage records, in campaign order for the nine main stages. |
| Stage `+0x30`, 4 bytes | Best score. |
| Stage `+0x34`, 4 bytes | Best time as stored by the game. |
| Stage `+0x48`, 1 byte | Bonus/access state. The map renders `4` as locked; the original completion path may change several entries to `0` at once. `1` denotes a bonus earned and `2` is set by a perfect bonus-round result. |
| Stage `+0x4d`, 4 bytes | Best treasure percentage. |
| `0x658`, `0x38` bytes | Settings copied from the live game on save. |
| `0x78e`, 20 × `0x19` bytes | Boss Start checkpoints, in stage order. Each holds six 32-bit values: score, treasures found, total treasures, enemies killed, total enemies, and elapsed time. Bit 0 of the final byte enables Boss Start. |

The original save reader/creator is at `0x004a3bd4`, and its writer is at
`0x004a5958`. The writer requires normal campaign/profile mode and rejects
replay playback. A direct `-w` level launch and a `-p` replay are useful for
gameplay probes but do not establish saved campaign progression.

In a normal level, the original default `GAME` action goes through
`0x0046b744` and sets the finish flag at `0x004efc04`. The main gameplay
update consumes it, runs the completion presentation (`0x004ac4f4`), and
updates stage records and the unlock index (`0x004ac040`). The last-stage
branch selects the original `FINAL.FLM` based on the active stage index and
campaign count. These addresses apply only to the pinned V1.29W executable.

The distinct `BOSS_SAVE` action updates a Boss Start checkpoint only when
the current treasure count exceeds the saved count and no replay or
recording is active. Boss Start restores its saved score, counts and time,
then gives the player one life. This layout comes from the original reader
and writer; the fresh-save and finish diagnostics do not exercise that
checkpoint.

The Temple starts in `CANNY`. Its original room links lead through `FUNNEL`,
`NGCAVE`, `NSHOOT`, `ENTER`, `DROP`, `FLEX`, `CURVE`, `ENTERT`, `HOLLY`,
`FALL`, and `WATERWAY`. From there either the left or right room pair leads
to `BRIDGE`, then `EXIT`, `TOJAG`, and `PLACE`. This is geometry-derived
topology; it does not establish that every obstacle on the route has been
played. The supplied `t1.rec` demonstrates traversal through `WATERWAY`.

`EXIT` is a room on the route, not the finish. In `PLACE`, the original
button wakes GOG, and GOG's death grants 5,000 points and opens `ENDOOR` to
`TREASURE`. The west portal beyond `TREASURE` is near world x = −115.13,
z = −165.94. The passage drops into `SEEYA`, where the original `SEEYA.RAT`
contains the default `GAME` action in an action zone. Its world bounds are
x −123.97 to −115.13, y −78.94 to −57.35, and z −167.29 to −164.58.
The disc's `T1X` is an alternate test definition that starts at the boss
room and uses the same end zone. That start does not prove a normal Temple
playthrough or persist a campaign win.

See the [later campaign routes](CAMPAIGN_ROUTES.md) for normal stage
starts, portal waypoints, and gates derived from the original resources.

The [campaign chain](evidence/M7/campaign-chain/RESULT.md) earned the
first three unlocks from a fresh player through ordinary keyboard inputs.
The playthrough audit checks the original finish rows, save records and
byte-for-byte handoffs in campaign order:

```sh
scripts/audit_campaign_playthrough.py --allow-prefix \
  build/native/temple-campaign-recheck build/native/cat-earned-complete-02 \
  build/lair-upper-e-earned
```

Remove `--allow-prefix` when all nine runs are available. The audit then
requires the original final movie in the ninth run as well.

The [completion diagnostic](evidence/M7/native-progression/RESULT.md) invokes
the original `GAME` action inside an isolated build. In Temple this exercises
results, the new unlock, the original save writer and a fresh production
launch into Cat Caves. In the last stage it also plays the real finale. Use
this to test behavior after a win while separately testing the routes and
combat that lead to it.
