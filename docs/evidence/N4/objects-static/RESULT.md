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

Not yet: animation playback, object collision, behaviors.
