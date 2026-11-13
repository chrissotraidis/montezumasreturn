# Port architecture

`wmonte.exe` plus a private Ghidra map feed the offline recompilation tool.
Generated functions compile to ARM64 and run in a 32-bit guest address space
inside the Mac process. Native host adapters supply imported Windows services
and DirectDraw/DirectInput object methods. Unknown code targets remain fatal;
the JIT and interpreter are omitted from the runtime build.

The same generated sources now compile for both Apple iOS SDKs and have run
the original Temple on an iPhone simulator. The UIKit/SDL host presents the
original framebuffer with Metal and maps the touch controls to original
keyboard inputs. The Mac projects a mounted disc as read-only `D:`. On iOS,
the Files importer verifies the pinned ISO, extracts its files into private
storage, and gives the original game the same read-only drive and volume
label. The game's original save files live in a separate writable directory.

On mobile, Balanced and Full Width compose the 3D rectangle from the
original software framebuffer during live play in the audited 320×200 mode.
Balanced limits the landscape crop. The guest camera and renderer are
unchanged. A read-only snapshot after each original gameplay update feeds
the UIKit HUD. Original Frame, movies, and original menus use the existing
whole-frame mapping, including its touch coordinates. Portrait reserves
space below the game for the touch layout, and UIKit owns the HUD, ellipsis,
and Start button.

On iOS, direct taps on the original menus place the game's own cursor
and wait for the original hover check before sending the click. The host
hides the gameplay controls while that menu loop is active. The original
game still tests the menu items and runs their actions. Its standalone
confirmation dialog uses a separate cursor poll, so a touch waits for that
poll before confirming Yes or No.

The local build bundles the generated guest symbol map alongside the native
executable so the runtime can check symbol addresses against the mapped retail
executable. The map stays in ignored build output. On iOS only plugins compiled
into the app can run; the runtime does not discover plugins in writable folders
or execute external scripts.

The independent original geometry preview in `src/render` is for asset and
coordinate diagnosis. It does not execute original simulation.


The Apple input host separates movement (forward/back and strafe), camera
(turn and pitch), actions (jump, kick, punch), and menu navigation. Touch
and SDL gamepads bind these to the original retail input; mouse deltas feed
the original turn command and camera pitch reader in live play. The adapter
does not replace the physics or add Apple device code to the translated
game. A future N64 host can supply the same actions from its analog stick,
C buttons, A/B and shoulder buttons, and Start. There is no ROM target yet.
