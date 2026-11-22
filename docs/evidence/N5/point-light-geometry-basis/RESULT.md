# Empty point-light geometry rotation

Status: **HOST/NATIVE AND TEMPLE AV PASS; SPIKES PAK SIZE FAILURE IS BEING FIXED.**
Source is developed on `codex/n64-continuous-fireballs`; owner candidate
20 is unchanged. Private evidence is under
`build/n64/diagnostics/cat-lava-20261122-1` and remains ignored.

The first optional Spikes-controller host start fails explicitly in body binding:
controller 26 / event 243 / instance 208 / room HDKEE has authored BODY_ROTATION
(0,-1.57,0). Its empty point light has no body offset, own path or collision.
The binding guard required every geometry basis to be identity, even though
point position uses the object frame translation independently of that basis.
`scene-t2-binding-failure-1.json` and the failed diagnostic logs retain this case.

A read-only native observer follows the ordinary Spikes route into HDKEE and
stops 120 inputs later. It records both native point lights' local/current
positions and supplied parent matrices. There are **26,818** observations,
including **860 active** samples. Matching each observed position to the two
portable body frames has maximum component error **0.0000019**, within 0.000002
(`native-t2-point-position-fit-1.json`). No positions, light state or guest
matrices are injected. This establishes these point positions; native intensity,
color, global ordering and other light kinds retain their separate evidence.

Two earlier native diagnostics were misconfigured: one omitted named guard
telemetry needed by the controller; another omitted the platform matrices and
anonymous-room telemetry used by the ordinary route. Both failures are retained.
The successful third run uses the normal full T2 telemetry configuration and
finishes at original input 13,408 (`native-t2-placed-light-3`).

Binding now admits finite geometry bases for point lights while retaining
identity-only admission for directional kinds. Own paths, geometry offsets,
collidable light bodies and nonfinite bases still reject. Cached own placement,
completed parent frames, callback order and transactional binding remain intact.
A regression checks rotated point geometry preserving position, nonfinite point
basis rejection and continued nonpoint geometry rejection with the previous
binding unchanged.

The private point-only hypothesis completes all **33,927** Spikes host states
exactly against the prior ordinary portable route
(`scene-t2-point-basis-host-parity-1.json`). The promoted source independently matches all 33,927 Spikes host states
(`point-basis-t2-host-parity-1.json`) and passes all
**144 host tests** in 24.402 seconds (`host-tests-point-basis-1.log`). Source and
ROM hashes are retained in `point-basis-source-1.json`; the broader source freeze is
`point-basis-frozen-source-1.json`.

The prior Temple lighting proof passes at 30.0592176 fps / 7,219,200 bytes
before this source revision. The newer binary has its own proof below. Actual
Spikes ROM/Pak/AV verification, full N5, hardware checks, broader fidelity and
owner promotion remain open.

## Latest frozen Temple ROM verification

`point-basis-av-ares-1` completes with **30.2920870 fps**, **13,483 submitted /
13,483 presented frames**, exactly four capture waits and **7,256,064 /
8,388,608 bytes** conservative footprint. All 26,529 states agree with the host;
the four actual AV images are pixel-identical to the individually inspected
prior images. Audio has zero clips/underruns and zero mismatches over 30,720
audited samples. Residency assertions pass, and all 379 source hashes remain
unchanged (`point-basis-av-audit-1.json` plus profile/parity/audio/residency/
capture JSON). Worst draw remains **72.305 ms at input 1,571**; overall fps
passing does not close local pacing. This is the actual newer binary result.

`point-basis-t2-pak-av-ares-1` is now running with the normal Spikes controller
tape, 46 scene controllers / three messages and a separate private Pak. Initial
body binding succeeds. Its full playthrough, two earned generations, unrelated
note preservation, AV, memory and fps remain pending. No further engine source
changes are made during these gates.

The actual Spikes run subsequently fails at its first earned Pak write: the
14,788-byte record exceeds the unchanged 14,336-byte two-copy cap. It is not a
full Spikes AV/Pak pass. The [lossless compact-save slice](../compact-scene-saves/RESULT.md)
records the failure, 14,131-byte replacement and pending actual Pak verification.
