# U.S. retail data

The pinned disc contains nineteen WPR1.00 archives. The retail level list in
`DATA/monte.ga0` names nine main areas and their bonus archives; the separate
`monte.gam` lists two entries. The unmodified V1.29W reference selects
`t1.wpr` when starting Temple. Runtime scene placement is distinct from the
editor camera comments used by the static preview.

## WPR1.00

The first 64 bytes contain the signature and publisher metadata. Each
32-byte index record is decoded by reversing byte order, reversing the eight
bits in each byte, then XORing each byte with its decoded index and `0x52`.
The first 16 decoded bytes contain a NUL-terminated flat DOS filename; bytes
after the terminator can be nonzero and are not interpreted. The unsigned
little-endian sizes at offsets 20 and 24 are the complete gzip member size
and its inflated payload size, respectively. Other table fields are unused
by the importer.

The first retail gzip header starts on a record boundary. Members are
contiguous and their exact sizes come from the index. Inflate each full
member, validate both gzip CRC and size, and reverse the bits in each
inflated byte. There is no signature search inside a member. All 6,107
entries across the nineteen supplied archives pass validation, producing
143,028,834 decoded bytes. `scripts/wpr.py` supports index inspection,
decoded SHA-256 manifests, and extraction to a new directory.

Format reference: [nastys/wpr-unpacker](https://github.com/nastys/wpr-unpacker),
an MIT implementation. The parser here independently validates record sizes
and gzip checksums and does not use that project's delimiter scanning or
Qt code.

## Temple geometry and materials

- `T1.LEV` lists 34 rooms; `T1X.LEV` is a separate five-room variant. Each
  `ROOM` row has a resource stem, XYZ translation from room-local space, and
  north/south/east/west/up/down link names. Missing links are `NULL`. The
  files also name intro/completion FLM resources.
- Static room VRX data is a single textual clump with local XYZ/UV vertices,
  1-based triangle indices and stateful surface settings (texture, color,
  ambient, diffuse, opacity, specular and refraction toggle). Text may use a
  DOS EOF byte. Stateful `##NOCOLLIDE`/`##COLLIDE` directives mark per-face
  collision eligibility without removing render faces. CANNY.VRX lines 506 and 635 contain the two bytes `9e 01` as
  unused texture tokens. Both are followed by a valid Texture directive
  before any face. The unmodified reference and AOT run report the same
  two warnings byte for byte; every actual face texture resolves.
- The VRX BSP `Plane` record holds normal and point vectors, then two
  1-based child indexes (positive/negative half-space) and two face-list
  heads. `Root` marks the starting node. Each triangle's fourth integer is
  the next face index on its plane. Zero is the null link. Both lists cover
  every triangle in every Temple room. Triangles assigned to a plane in the
  supplied Temple layouts are within 0.01 units of its plane equation.
  Rendering/collision selection semantics for the two lists remain open.
- POR files define directional four-corner portals. All 33 present Temple
  POR files use `WORLD_COORDS true`; their coordinates must not be
  translated a second time. Some link directions have no matching quad,
  and some portal quads have no link in the selected variant. They are
  retained as separate data rather than presumed to be always traversable.
- `MAPPAL.PAL` is `PAL 256` followed by 256 decimal RGB triplets.
  `LEVEL001.TXL` has 108 concatenated records with an 8-byte texture name,
  a 32-bit little-endian base-2 mip exponent, and a square mip chain of
  palette indices from largest size to 1×1. Texture record boundaries,
  names, and payload sizes are validated before palette expansion.
- The supplied T1 archive also contains 124 Glide 3DF textures with
  `argb1555` or `i8` and a four-line text header. The parser validates
  the mip chain and decodes the largest texture. 1555 texels are
  big-endian; the T1 1555 payloads have zero in the alpha bit, which the
  static diagnostic ignores because the original render-state semantics
  have not been established. 3DF reference: [3Dfx Glide 3 loader source](https://sources.debian.org/src/glide/2002.04.10ds1-11/glide3x/h3/glide3/src/g3df.c).
- Both the unmodified reference and AOT run log absent override names
  `level001.pal`, `t1.sat` and `t1.tsm`; the original archive provides
  `MAPPAL.PAL`, `MONTE.SAT` and `MONTE.TSM` instead.
- SAT text names surfaces and static/kinetic friction, collidability,
  health/sound effects and a death flic. TSM maps texture names to
  surfaces. TAN contains texture animation directives. These are
  inventoried and not simulated by the diagnostic.
- HDR/MAP pairs in T1 define clearance distances, bounds and grid
  dimensions. Each row packs two 4-bit cells per byte, padded to a whole
  byte; every pair satisfies `ceil(width/2) * height` and observed cell
  values are 0–7. The relationship to the seven declared plane/clearance
  records is a strong lead; runtime AI meaning and nibble order remain
  unverified.
- RAT files contain per-room declarations for object placement, triggers,
  lights, music, forced movement and additional room activation. OAT
  describes reusable types and behavior with inheritance through
  `BASEFILE`. KIP animation, DAT/REC-style state and the original
  script semantics are not decoded by these tools.

## Diagnostic run

```sh
scripts/wpr.py local/retail-us/DATA/t1.wpr verify > build/t1-wpr.json
scripts/prepare_scene.py local/retail-us/DATA/t1.wpr build/temple-preview
scripts/build_scene_preview.sh
build/ScenePreview build/temple-preview --capture build/temple-canny.png
build/ScenePreview build/temple-preview
```

Use a fresh output directory and screenshot name. Add `--level T1X.LEV`
when preparing the alternate layout. The window uses WASD, Space/Q and the
arrow keys or mouse drag to inspect geometry; R resets the camera. This
diagnostic renders original geometry and textures with simple work lighting.
Its free camera has no collision, scripts, enemies, audio, or progression.
The AOT game host is the path used for original gameplay.

## Sound and music

WPR includes RIFF PCM WAVE and Miles XMIDI. All 874 observed WAVE entries
use PCM. Across all supplied archives,
121 XMI entries use the IFF `FORM XDIR` / `CAT XMID` / `FORM XMID`
structure with one EVNT track each. Delay bytes are summed in 120 Hz
intervals. Notes carry variable-length durations, used to schedule
matching note-offs. All supplied tracks use ordinary MIDI controllers; no
Miles branch or loop opcodes were observed. The host sequence layer handles
API loop counts and sends the decoded events to the native SoundFont
synthesizer. SysEx for hardware-specific devices and the exact original
patch bank are outside that synthesizer's coverage.

The ARM64 C++ decoder was run against all 121 entries: 334,646 scheduled
events, including 146,304 note-ons. The decoder rejected absent track indexes
and truncated images. The native game boot also initialized TinySoundFont and
started an original sequence through its imported Miles calls, then raised
it to audible volume during the menus. The mixer capture and note counts
are in [native audio evidence](evidence/M5/native-audio-initial/RESULT.md).
A subsequent Temple capture with PCM effects disabled isolated audible MIDI.
The XMIDI layout was checked against the original
[Miles AIL2 source release](https://www.ke5fx.com/ail2.html) and the supplied
retail archives.

Mixed model parts preserve the same per-face collision directives. A part can
contain solid and nonsolid sections; its summary collision flag is true when
any face is solid. SPIFLIP has 26 solid faces and two nonsolid decorative faces,
not an entirely nonsolid part. Rendering retains both sections. See
[rotating-pad evidence](evidence/N5/mixed-model-faces/RESULT.md).
