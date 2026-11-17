# N2: walking connected Temple rooms in ares

**PASS.** Max walks the original route through 11 connected Temple rooms in
ares with the original camera and collision, never falls through a floor, and
every frame fits in 30 fps. Two of the routes stop where moving objects take
over (NGCAVE's rocking slab, FLEX's flexing platform), which are N4.

Same tools as N0. Input: the disc in [INPUTS](../../../INPUTS.md); the route
comes from a native replay of the retail `t1.rec`
(`scripts/verify_native_replays.py build/n64/ref/t1-replay-1 --case t1`).

```sh
scripts/n64/check.sh n2-check
```

## How the walk is driven

`n64/engine/autopilot.c` steers Max only through controller actions (turn,
forward, jump) toward the original's path. Walls, floors, gravity and the
room force zones decide where he goes; nothing moves him directly. Ticks use
the recording's frame times. Three ROMs start at different points of the
route because the static world cannot carry Max past N4's moving objects:

| ROM | Start | Rooms entered | Falls through | Worst frame | Worst physics |
| --- | --- | --- | --- | --- | --- |
| `n2_walk` | Max's real start (CANNY's camera point) | CANNY, FUNNEL, NGCAVE | 0 | 17.3 ms | 10.0 ms |
| `n2b_walk` | route at reference tick 930 | ENTER, DROP, FLEX | 0 | 22.3 ms | 17.0 ms |
| `n2c_walk` | route at reference tick 2669 | CURVE, ENTERT, HOLLY, FALL, WATERWAY | 0 | 18.9 ms | 7.3 ms |

Frames average 16.6 ms because the display waits for 60 Hz; the worst frame
(drawing up to two link steps of rooms plus physics) is 22.3 ms, inside the
33.3 ms that 30 fps allows. Heap use stays near 1.25 MB of 8 MB. A fall-through
is any tick below the lowest room bound minus half a unit; there were none.

## Camera orientation

N1 matched ScenePreview, which uses its own mirrored convention. Native
frames of the opening (`build/n64/ref/t1-frames-1/t1/frame_0070.ppm`)
settle the game's orientation: Max looks and walks along
(sin yaw, 0, −cos yaw), turning right raises yaw, and the world is drawn
unmirrored. `build/n64/mirror-check7.png` shows the native frame beside
the unmirrored and mirrored N64 renders of the same pose; the sand patch and
stone band only line up unmirrored. N1's ScenePreview comparison is
therefore a mirror image of the game.

## Movement used here

N2 runs on the decoded movement model in [N64_PHYSICS](../../../N64_PHYSICS.md)
(force-driven walking, turning, jumping, gravity, drag, friction and FORCE.OAT
zones). How closely it matches the original is N3's question.

## Not covered

Room-to-room visibility is "current room plus two link steps", not the
original portal test. Lighting is the diagnostic work light. Objects,
enemies, sound and the HUD are N4.

## Secondary emulators

`scripts/n64/run_retroarch.sh` runs a ROM in RetroArch 1.22.2 (Homebrew
`retroarch-metal`, universal, Vulkan through MoltenVK 1.3) with an isolated
configuration and saves a screenshot after a set number of frames. Cores are
the current libretro nightlies in `local/n64/cores`.

| Emulator | Settings | `n0_triangle` | `n1_room` |
| --- | --- | --- | --- |
| ares v148 | default, Expansion Pak | renders correctly | renders correctly |
| RetroArch ParaLLEl-N64 | ParaLLEl RDP and RSP | boots; image has regular black horizontal bands | boots; same bands across the scene |
| RetroArch ParaLLEl-N64 | angrylion RDP, ParaLLEl RSP (x86 build) | same bands | not run |
| RetroArch Mupen64Plus-Next | ParaLLEl RDP and RSP | starts the CPU, then shows no frame | not run |
| simple64 | — | no macOS build | — |

The bands appear with both RDP back ends, so the RSP or video-interface
emulation in these cores is the likely cause. ares, the primary target,
draws both ROMs correctly. Revisit at N4 with the full engine.
