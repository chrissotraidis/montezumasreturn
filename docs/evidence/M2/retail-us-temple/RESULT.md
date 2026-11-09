# Original Temple resource and native Metal diagnostic

- Machine: Apple M2, ARM64; macOS 27.2 (26B123).
- Working tree based on repository commit `9612982`; independently authored
  importer and renderer files introduced with this evidence.
- U.S. ISO SHA-256: `9f2cd7cccd07ab4dc614ac24ed957e868880be28b584eba232f752b3214062af`.
- Original t1.wpr SHA-256: `b6be19c0931f359cc8c524aa6c143330467ba7f83a21dec8479af50a97e192c9`.
- Test: `python3 -m unittest discover -s tests -p 'test_wpr.py'`, plus
  `python3 -m unittest discover -s tests -p 'test_temple_formats.py'`.
- Commands: see the diagnostic run in [FORMATS.md](../../../FORMATS.md).

PASS: Bounded archive decoding validated 6,107 entries across all nineteen
retail WPR files. T1.LEV loaded 4,551 vertices, 2,756 triangles and 1,429
BSP planes across 34 rooms. T1X.LEV loaded 781 vertices, 465 triangles and
202 BSP planes across five rooms. Every face texture name in both layouts
resolved.

PASS (diagnostic only): native arm64 Mach-O `build/ScenePreview` rendered
both sets on Metal. The screenshots stay local in the ignored build tree:

- `build/temple-canny-reference-comparison.png` (1024×768): CANNY editor-camera view of a shaft,
  786,419 pixels differing from the first pixel.
  SHA-256 `695c2e2f6ceb2a6650110cfb5856752233ce297eadc51c20c4f1177748bd4ce2`.
- `build/temple-placex.png` (1024×768): PLACEX editor-camera view of an
  indoor hall, 786,370 pixels differing from the first pixel.
  SHA-256 `90d0a5ba92f922390ac8191e9bb84f964f8babcb46039e74bae9197bc0b012c8`.

This is PARTIAL for M2 as a whole: loading the static scene and its BSP and
portal data does not decode animated objects or the scripted interactions.
The captures prove original room assets render; they do not prove that the
original gameplay camera, lighting, collisions, or any simulation ran.
