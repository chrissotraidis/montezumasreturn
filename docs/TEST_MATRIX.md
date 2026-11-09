# Verification matrix

| Capability | macOS ARM64 | iPadOS | iOS |
| --- | --- | --- | --- |
| AOT retail initialization and original input | PASS — original CD check, DirectInput/DirectDraw, game menus | NOT RUN | NOT RUN |
| Retail archives and original simulation | PASS — original Temple state advances; 18 campaign entries start and render | NOT RUN | NOT RUN |
| Original renderer and camera | PASS — windowed framebuffer, HUD, movement and camera changes | NOT RUN | NOT RUN |
| Movement, jump, collision, interaction and restart | PARTIAL — movement/jump/restart proved; later mechanics and collision parity still in progress | NOT RUN | NOT RUN |
| Gameplay clock | PASS — native live stage time matches wall time; retail recording timing retained | NOT RUN | NOT RUN |
| Effects, music and cinematics | PARTIAL — original opening and Temple videos, sequenced music and PCM effects; all 39 retail Smacker files decoded in the adapter probe | NOT RUN | NOT RUN |
| Clean shutdown | PASS — original game handled close and exited through ExitProcess | NOT RUN | NOT RUN |
| Saves, progression and complete playthrough | PARTIAL — player-name persistence; full campaign unlocks and playthrough unproved | NOT RUN | NOT RUN |
| Clean checkout rebuild | PASS — `d500993` rebuilt ARM64 app and passed Temple controls with the pinned input | NOT RUN | NOT RUN |

macOS runs on Apple Silicon, macOS 27.2 (26B123), on the U.S. V1.29W
input identified in [INPUTS](INPUTS.md). See [native evidence](evidence/native-aot/RESULT.md),
[Temple controls](evidence/M6/native-temple/RESULT.md) and the
[coverage smoke](evidence/M7/retail-level-smoke/RESULT.md).
See [live timing](evidence/M6/live-timing/RESULT.md) for the original physics
time clamp and its verification on the native host.
The [reference run](GAME_BEHAVIOR.md) and asset preview are separate evidence.
