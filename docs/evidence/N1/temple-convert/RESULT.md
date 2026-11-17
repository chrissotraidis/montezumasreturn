# N1: Temple converted from the disc and drawn in ares

> **Correction (N2):** ScenePreview draws the world mirrored relative to the
> game. The engine now draws it unmirrored, checked against native frames;
> see [N2](../../N2/temple-walk/RESULT.md#camera-orientation). The geometry,
> texture and size results below are unaffected.

**PASS.** `n64/tools/mr64conv.py` converts all of Temple (`T1.LEV`) from the
player's `t1.wpr`, and the viewer ROM draws it in ares from CANNY's editor
camera. The picture matches ScenePreview from the same camera.

Base `4b54b25` plus this change; same tools as N0. Input: `t1.wpr` from the
disc in [INPUTS](../../../INPUTS.md); `T1.LEV` SHA-256 and the other input
hashes are in `build/n64/assets/t1/manifest.json`.

```sh
scripts/n64/check.sh n0n1-clean
python3 scripts/prepare_scene.py local/retail-us/DATA/t1.wpr build/n64/ref-canny-preview
build/ScenePreview build/n64/ref-canny-preview --capture build/n64/ref-canny-preview.png
```

## Size report

| Item | Result |
| --- | --- |
| Rooms / original triangles | 34 / 2,756 |
| Drawn triangles | 3,274 (518 extra from UV splits) |
| Vertices after batching | 6,932 in 70-vertex batches per texture |
| Textures | 42, cut to 64×64 or smaller, CI4 sprites |
| `level.bin` | 127,392 bytes, SHA-256 `46bc4ceb…88db1` on every run |
| Level filesystem | 296 KB |
| Heap after load and draw | 1.21 MB of 8 MB |
| Frame time, all 34 rooms, no culling | 24.8–25.1 ms |

## Comparison

`build/n64/n1-side-by-side.png` puts ScenePreview's 1024×768 capture
(resized to 320×240) beside the ares frame. Walls, the sand ledges and the
shaft line up, and the mean absolute difference is 10.6, 9.7 and 7.7 out of
255 per channel. The difference comes from the 64×64 textures and
bilinear filtering. Both use ScenePreview's work light; the original room
lights are not decoded yet.

## Decisions found while converting

- **Per-room vertex scale.** Rooms are within ±60 units and Max is about
  1–2 units tall, but the three sky boxes reach ±3,213. Each room stores
  room-local int16 vertices at the largest power-of-two scale that fits (512
  for most rooms, 8 for the sky boxes) and draws with its own matrix.
- **UV range.** The N64 texture coordinates hold ±1,024 texels. 86 triangles
  tile a texture more than 16 times, so the converter splits them along their
  longest UV edge and shifts each triangle's UVs back by whole repeats.
- **Left-handed world.** The original world is left-handed. Each room matrix
  mirrors X and the camera looks at the mirrored point, so the image keeps
  the original orientation. Back-face culling stays off until winding is set.
- Tiny3D's glTF importer needs fast64 material data, so the converter writes
  its own small format (`n64/engine/level.h`) and the engine draws it with
  Tiny3D's vertex and triangle calls.
