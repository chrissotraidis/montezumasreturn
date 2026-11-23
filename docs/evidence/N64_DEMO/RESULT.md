# Baseline Temple demo verification

This records the earlier package. The [frontend follow-up](../N64_FRONTEND/RESULT.md)
replaces its development menu. Physical Enter/Pause was subsequently owner-confirmed.

Ready for an owner playtest in ares v148 on macOS. This is the interactive
first-level ROM, not an autoplay recording or the complete N64 campaign.

- ROM: `Temple-Demo.z64` — 5,128,192 bytes.
- SHA-256: `0c22bbc755fc074a9a3210d0658cf72730672f477386878050ff21f23452476a`.
- Build source: `fc9b43bf837875aa8007ccfaadb121ce34afc738`; per-file hashes in manifest.json.
- Two fresh isolated conversions/builds produced byte-identical ROMs. The 193
  game payload files match the tested Temple set; seven developer replay/probe
  files are excluded. No native reference traces are needed for this build.
- The delivery ROM was freshly launched and visually inspected in ares v148.
  Its normal Controller 1 path is enabled; the live ROM has no pad substitutions.
- The same gameplay/renderer completed Temple with 26,526 exact host/ROM states,
  native room/score/life/kill/exit event checks, passing audio and memory gates.
  The measured full-route average was 30.755802 fps; this is not a locked minimum.
- A fresh ordinary-input route completed with 21 individually inspected target
  screenshots across CANNY, NGCAVE, FLEX, WATERWAY, DRUM, PLACE and TREASURE.
  A separate camera-only diagnostic completed with 42 individually inspected
  images (four directions plus up/down per room). Both retain exact gameplay
  state parity. No obvious navigation-blocking holes, unrelated cobbled textures
  or black texture replacements were reproduced in these inspected samples.
- Shared live-loop controller probes passed movement, look/release, pause,
  resume and restart. The normal route exercises jumping, combat, death/recovery
  and completion. Save/load through the pause menu succeeded for a 12,812-byte,
  51-page Controller Pak record with matching generation/CRC. Audio/render
  checkers passed for both live-loop probes.

## What was not verified

The controller probes substitute synthetic pad samples in test ROMs. They are
not physical keyboard/gamepad evidence. Desktop automation could click emulator
menus and inspect the boot, but its generated key presses did not reach ares's
polled keyboard. A physical Enter-key check remains pending; this does not prove
that physical keys fail. The displayed profile bindings were inspected.

Manual full-level free play, exhaustive temporal visual fidelity, listening on
physical audio hardware, all-emulator compatibility, physical N64 hardware and
reboot persistence on the owner's Pak were not newly verified here. The software
Pak check covers save/load within one emulator run. Quit normally to flush saves.

## Known limits and next work

Experimental lighting and other native rendering differences remain possible.
Brief frame hitches remain; no universal 30-fps guarantee is made. Other N64
levels, bonuses and the assembled campaign are outside this demo milestone.
The hard follow-ups are broader native visual comparisons, reducing worst-case
stalls, and validating additional emulator/RSP implementations and hardware.

The source repository also retains the working original-engine macOS build path.
Game data and generated original translation stay local and are rebuilt from
supported retail inputs. See [the build guide](../../N64_DEMO.md) and the repository README.
