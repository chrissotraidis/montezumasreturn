# Full campaign from New Game to the ending on the delivered game data

Date: December 1, 2026. Code: `codex/n64-fz-compat` at `8dd5052`. Its
standard game code equals `e02248a`, apart from one assertion line number
that `1b59f2f` restored. Emulator: ares, standard SDK, ParaLLEl RSP,
Expansion Pak, SDL audio.

## What was replayed

The replay cartridge (`n5_full_campaign_ending.z64`, SHA-256
`6155677f6f66dd6cfd3a4dcc0c7a776689a258b0ca573d7cb0157c45e4520a93`) holds
**all 2,736 game files of the delivered interactive campaign** byte for
byte. They come from the staged filesystem of the `e02248a` Android
download, `Full-Campaign-ParaLLEl.n64` (SHA-256 `68b872e3…0b94`). It adds
only the nine ordinary controller recordings (435,510 inputs) that drive New
Game through all nine regular stages. Build flags: `MR64_PLAYER_OPENING=1
MR64_RDP_COMPAT=1 MR64_SHORT_FRAME_ROWS=1`.

## Result

`MR64 DONE ok live full campaign ending chain frames=217838`.
`check_live_chain.py --ending-start new` and
`check_chain_audio.py --require-tail` both passed against the independent
host traces.

| Stage | Inputs | Sampled states | Exit | Stage points | Hats |
| --- | ---: | ---: | --- | ---: | ---: |
| Temple | 75,739 | 304 | SEEYA (84/84) | 61,450 | 1 |
| Cat Caves | 44,777 | 181 | ENDIT | 41,900 | 3 |
| Lair of the Lavalord | 49,242 | 198 | UNDONE | 22,700 | 3 |
| Dragonfly Dungeon | 60,238 | 242 | WATEND | 54,500 | 1 |
| Monkey Madness | 45,117 | 182 | GONER | 18,600 | 1 |
| Aztec Circus | 42,568 | 172 | ENDIT | 22,000 | 1 |
| Spikes 'n' Skulls | 47,570 | 192 | T2DOWN | 19,500 | 2 |
| Rat Race | 35,417 | 143 | RATEND | 17,300 | 1 |
| Halls of Montezuma | 34,842 | 141 | WSTART | 32,000 | 1 |

- All 1,755 sampled states matched the host across 435,510 inputs. Each stage
  was entered through the earned map.
- The ending presented all 1,530 pictures. The last picture appeared at
  101.933 s, and the stereo cursor reached 102.002 s. The soundtrack drained:
  8 buffers were queued before the wait, 0 remained, and the final buffer was
  silence.
- The game then restored the Halls results (32,000 points, 18 treasures, one
  hat) and returned to the map at the ninth slot (`menu screen=10 selection=8`).
- Mixer: 235,167,744 stereo frames; 0 clipped, 0 underruns, 0 mismatches in
  329,728 audited samples.

This matches the earlier revised New Game replay on the same recordings
(435,510 inputs and 1,755 states), now run on the current code and the
delivered game data. Private outputs are under
`build/n64/campaign/chain-8dd5052-01`.

## Reproducing the delivered ROM

With `1b59f2f`, the README commands rebuild the campaign from a different
worktree path, and the result matches the delivered download byte for byte:

```sh
export MR64_PLAYER_OPENING=1 MR64_TEMPLE_AUTHORED_CONTACTS=1
bash scripts/n64/campaign_assets.sh release-02 boss-starts rdp-compat
cmp build/n64/campaign-assets/release-02/Campaign-Entry.n64 Full-Campaign-ParaLLEl.n64   # identical
cmp build/n64/campaign-assets/release-02/Campaign-Entry.opt Full-Campaign-ParaLLEl.opt   # identical
```

## Not covered by this run

- Bonuses entered from their earned entrances inside one New Game. Only
  Temple's and Dragonfly's bonuses have been reached that way; all nine
  bonuses have perfect clears from their ordinary entrances.
- Campaign selection of the nine alternate X layouts. Each has a direct
  cartridge exit test only.
- CXD4 RSP and Android runs of this exact cartridge.
