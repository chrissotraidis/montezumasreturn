# Verification matrix

| Capability | macOS ARM64 | iPadOS | iOS |
| --- | --- | --- | --- |
| AOT retail initialization and original input | PASS — original CD check, DirectInput/DirectDraw, game menus | NOT RUN | NOT RUN |
| Retail archives and original simulation | PASS — original Temple state advances; 18 campaign entries start and render | NOT RUN | NOT RUN |
| Original renderer and camera | PASS — windowed framebuffer, HUD, movement and camera changes | NOT RUN | NOT RUN |
| Movement, jump, collision, interaction and restart | PARTIAL — live Temple jumps, pressure buttons, bird fight, moving bridge and death/respawn; later mechanics still in progress | NOT RUN | NOT RUN |
| Gameplay clock | PASS — native live stage time matches wall time; retail recording timing retained | NOT RUN | NOT RUN |
| Effects, music and cinematics | PARTIAL — original opening and Temple videos, sequenced music and PCM effects; all 39 retail Smacker files decoded in the adapter probe | NOT RUN | NOT RUN |
| Clean shutdown | PASS — original game handled close and exited through ExitProcess | NOT RUN | NOT RUN |
| Player profiles | PASS — original menus create and reload a save byte-identical to the Windows reference | NOT RUN | NOT RUN |
| Campaign progression and complete playthrough | PARTIAL — private finish fixture exercised original saved unlock, next-level reload, and finale; a live playthrough remains unproved | NOT RUN | NOT RUN |
| Clean checkout rebuild | PASS — `d500993` rebuilt ARM64 app and passed Temple controls with the pinned input | NOT RUN | NOT RUN |

macOS runs on Apple Silicon, macOS 27.2 (26B123), on the U.S. V1.29W
input identified in [INPUTS](INPUTS.md). See [native evidence](evidence/native-aot/RESULT.md),
[Temple controls](evidence/M6/native-temple/RESULT.md) and the
[coverage smoke](evidence/M7/retail-level-smoke/RESULT.md).
See [live timing](evidence/M6/live-timing/RESULT.md) for the original physics
time clamp and its verification on the native host, and
[progression tests](evidence/M7/native-progression/RESULT.md) for profile
and post-win results.
The [reference run](GAME_BEHAVIOR.md) and asset preview are separate evidence.
