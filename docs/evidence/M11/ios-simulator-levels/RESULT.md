# Original retail level entry in the iOS app

The regular ARM64 app opened all nine main and nine bonus layouts on both
the iPad Air 11-inch (M4) and iPhone 17 Pro simulators. The runs used iOS
26.5 and Xcode 26.6 on an Apple M2. Both used the byte-identical app build
with UUID `56d8f4a3-41eb-3775-b9d3-69eff1fa7a92` (`bd6f586`).

The smoke test derived the level list from the original `monte.ga0`,
verified all 154 paths and file digests of the Files import, and used a
fresh app process for each layout. It selected the original level with
the retail command-line argument, verified replay was off, and required
the original stage clock to advance from tick 1 through at least tick 40.
It kept two distinct color frames after entry in every layout. It checked
the imported disc again after each complete sweep. Both runs entered the
same original starting room in every layout.

| Original stage | Main archive and first room | Bonus archive and first room |
| --- | --- | --- |
| Temple | `t1` / `CANNY` | `bonus1` / `BOUNCE` |
| Cat Caves | `rec` / `SEEYA` | `bonus2` / `WHIRL` |
| Lair of the Lavalord | `un` / `ASTARTT` | `bonus3` / `TRAP` |
| Dragonfly Dungeon | `water` / `WENTER` | `bonus4` / `ANGLES` |
| Monkey Madness | `platter` / `INAPE` | `bonus5` / `TOP` |
| Aztec Circus | `flingy` / `FIVEJUMP` | `bonus6` / `BONUS8` |
| Spikes 'n' Skulls | `t2` / `INCOME` | `bonus7` / `FLIPPER` |
| Rat Race | `christ` / `WELCOME` | `bonus9` / `GEMBOX` |
| Halls of Montezuma | `wood` / `DROPIN` | `bonus8` / `BA` |

Run on a booted test simulator with the app installed, the pinned ISO
already imported, and the game closed:

```sh
./scripts/smoke_ios_levels.py "$SIM_UDID" build/mobile/retail-level-check --seconds 75
```

The pinned U.S. V1.29W ISO SHA-256 is
`9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
The iPad app reported 41–52 gameplay ticks per layout, and the iPhone
app reported 40–52. The iPhone `MAX` profile and `player.lst` matched
byte for byte before and after all 18 entries. Raw traces, frames and
build identities are under `build/mobile/ipad-retail-levels-final-02/`
and `build/mobile/iphone-retail-levels-final-01/`. These are level-entry checks
in the production app. Earned progression is covered separately by the
[campaign verifier](../ios-simulator-campaign/RESULT.md), and physical
iPhone/iPad testing is still open.
