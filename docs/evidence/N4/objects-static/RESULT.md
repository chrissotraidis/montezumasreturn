# N4 step: static objects from the room scripts

**Interim (N4 not passed).** The converter reads every Temple object with a
visible body from the RAT files, converts its model, and the engine draws it
in place. Cutout textures are transparent.

- `src/formats/model.py` reads all 66 object models in t1.wpr and main.wpr
  (parts, BSP planes, `##NOCOLLIDE`, clump hierarchy, multi-line
  transforms). `src/formats/kip.py` reads all 97 KIP animations.
- `objects.bin`: 50 models and 134 placed instances in 146 KB. Placement:
  OBJSTR position plus the room translation, Y-X-Z rotation, OBJSTR scale
  times `BODY_SCALE`.
- Palette index 255 is transparent in TXL textures. Only cutouts use it
  (palm leaves, hawk, pearls, fire, feathers); the engine alpha-tests at 128.
- Native-frame checks: the tick-7 render matches native frame 70 (palm on
  the sand ledge, stone band, shaft), and tick 330 matches frame 710 (pillar
  on the left, pit on the right, George and the slab in place). The native
  run presents about two frames per tick; frame 60 is near tick 1.

`scripts/n64/check.sh n4a-check` passed with objects in the level data (N0–N3
unchanged; heap 1.35–1.42 MB).

## Moving bodies and collision (second step)

- `objects.bin` v3 carries collision triangles per model (colliding parts
  only) and up to three nested path levels per instance; 60 of 134 placed
  objects collide (`BODY_COLLIDE`). `n64/engine/bodies.c`, shared with the
  host simulator, runs `rocking_rotation`, `uniform_rotation`,
  `linear_sin`, `bounce`, `linear` and `offset` paths. The slab's rocking
  law and its clock (from Max's first entry into the room) match the native
  entity trace.
- Max collides with bodies in their own frame and friction uses the surface
  velocity; he rises with the rocking slab as the reference does.
- Whole-recording N3 score with bodies: 59 of 125 segments (58 without);
  the five N3 routes still pass.
- Speed work so physics and objects fit 30 fps on the N64: bodies grouped
  by room and posed once per tick, an XZ collision grid per room, one
  triangle gather per tick, fast trig, objects culled by distance and
  facing, rooms behind the camera skipped, draw lists recorded at load, and
  no per-frame wait for the RDP. Route A: physics 6.8 ms average, frames
  21.8 ms average, worst 33.39 ms (two frames landing on the second NTSC
  field, so still 30 fps).

Not yet: KIP animation playback, triggers that turn paths on, pickups,
enemies, sound, HUD and saves.
