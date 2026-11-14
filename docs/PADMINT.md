# PadMint

Montezuma's Return! is ready to be built by PadMint but is **not listed**.
The repository stays private until the owner decides to publish it.

## What the recipe does

[`padmint.json`](../padmint.json) declares one input, the player's own U.S.
V1.29W ISO, pinned by SHA-256 and read at build time. Both targets run
[`scripts/padmint-build.sh`](../scripts/padmint-build.sh), which checks the
disc, links it at `ref/`, and runs the normal build:

| Target | Output | What the player does next |
|---|---|---|
| `ios` | Unsigned IPA | Sign and install it, open the app, and choose the same ISO in Files. |
| `macos` | ZIP of `MontezumaReturn.app` | Move the app to Applications and open it; it asks for the ISO once. |

The first build downloads Recomp Toolkit and Ghidra 11.1.2 and translates the
game, so it needs Xcode, Homebrew's `cmake ninja bison sevenzip openjdk@17
python@3.13 rustup`, and about 15 GB. Built copies contain translated game code
and are never published.

On 15 November 2026, PadMint's `scripts/player-check.sh` passed for both
targets with this repository's checkout at `6dc6c99`, using Apple's Python
3.9.6 and an empty PadMint folder. It ran from a private copy of PadMint that
held the catalog entry below; the real catalog does not list the game. The iOS
check made a personal IPA in 400 seconds and the Mac check a ZIP in 379
seconds, on an Apple M3 Max with this Mac's existing Rust and Homebrew caches.
PadMint's catalog audit found no difference between the entry and the recipe.

## Catalog entry to add when publishing

```json
{
  "schema_version": 1,
  "id": "montezumasreturn",
  "repo_url": "https://github.com/chrissotraidis/montezumasreturn",
  "name": "Montezuma's Return!",
  "game": "Montezuma's Return! (Windows)",
  "player_targets": ["ios", "macos"],
  "player_game_file": "build",
  "free_space_gb": 15,
  "player_help": "https://github.com/chrissotraidis/montezumasreturn#get-montezumas-return",
  "reviewed_revision": null,
  "notes": "Montezuma's Return! owns padmint.json in its repository. The build translates the player's U.S. V1.29W ISO; the app then asks for the same ISO.",
  "before_build": {
    "commands": [
      "brew install cmake ninja bison sevenzip openjdk@17 python@3.13 rustup",
      "rustup-init -y"
    ]
  },
  "manifest": null
}
```

## Publishing checklist

1. Make the repository public and run
   `python3 scripts/audit_source_snapshot.py --history HEAD --retail-manifest local/retail-us/.manifest.json`.
2. From PadMint's current `main`, run
   `scripts/player-check.sh montezumasreturn ios ISO CHECKOUT` and the same for
   `macos`, with this repository's clean checkout.
3. Tag a release that carries `padmint.json`; releases publish no app.
4. Add the catalog entry above to PadMint in its own PR, run
   `scripts/audit-catalog.py`, and release PadMint.
5. Run `scripts/player-check.sh montezumasreturn ios ISO` again without the
   checkout, against the published release.
