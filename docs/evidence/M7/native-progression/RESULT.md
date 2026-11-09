# Native profile and post-win paths

Verified on Apple Silicon using the pinned [retail U.S. V1.29W disc](../../../INPUTS.md).
These tests verify normal player profile creation and reload, and exercise
the original code after a level win through an explicit private fixture.
They do not establish a start-to-finish playthrough.

The production headless build created player `Y` through its original UI.
The resulting `Y_______.plr` was 2,434 bytes, equal to the original Windows
reference's fresh profile (`a44c9974bcbee210f19fdd4da5da4889c16e5db1f7c05b74f1c8a80c6a1c2d48`).
A fresh production process reopened the same profile and showed the original
campaign map. All saves were under a private profile directory.

The private fixture relinks only the gameplay trace adapter. It supplies a
default `GAME` action record to the original `0x0046b744` dispatcher once, at
gameplay tick 100. The original dispatcher sets the finish flag and the
unchanged guest runs the rest. No disc archive or campaign definition is
modified. The fixture is excluded from the production app.

| Path | Native result |
| --- | --- |
| Temple, fresh campaign | Original “Level Completed”, best score 15,500, unlock index 0 → 1, newly enabled map branch. |
| Reload with the production host | The saved result reopened byte-for-byte. Original map inputs Down, Left, Return, Return loaded Cat Caves (`rec.wpr`). |
| Halls of Montezuma, seeded private stage access | Original WOOD stage started from the map. Its injected finish played the disc's `FINAL.SMK` (1,530 frames reported), then displayed results and returned to the campaign map. The original saver persisted unlock index 8 → 9 and score 15,500. |

The private runs reported no undeliverable imports. The last-stage test
starts from a copied profile with its access fields set to allow WOOD; it
does not claim that the earlier stages or the final boss were beaten.

```sh
scripts/verify_native_profile.py build/native/profile-roundtrip
scripts/verify_native_completion.py build/native/completion-fixture \
  build/native/profile-roundtrip/profile/Y_______.plr
```

Private scripted report: `build/native/completion-fixture-full-v1/report.json`.
First-pass evidence: `build/native/profile-roundtrip-v1/`,
`build/native/progression-diagnostic/temple-v2/` (results and unlocked map,
plus `reload-keyboard.log`), and `build/native/progression-diagnostic/finale/`
(movie, results, map, and profile diff). Game screenshots and saves stay
out of the tracked repository.

The separate finale trace diagnostic counted 1,530 original
`SmackDoFrame` calls between opening `FINAL.SMK` and its
`SmackClose` call. The campaign audit now requires that full
sequence in the earned final stage. The diagnostic still does not
count as a playthrough.

Private output: `build/native/finale-frames-diagnostic/`.
