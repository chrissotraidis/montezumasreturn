# N4 subset: nested animation programs

Implementation: `540c14a`. MacBook Air M2, macOS 27.2.1, ares 148,
libdragon `39d0d6096`, Tiny3D `49c2537`. Disc provenance remains in
[INPUTS](../../../INPUTS.md). All data, ROMs, screenshots, traces and private
behavior-study output remain ignored.

The earlier converter saw only top-level default rates and inferred six
clips by name. The new `MR64AP01` bundle resolves nested message lists and
their BASEFILE inheritance and named overrides. Temple has 18 bindings and
124 definitions in 4,000 bytes; the 68 raw KIP clips are unchanged. Selected
lists now supply frame-rate ranges, begin frames, frozen poses, movement
rate/minimum parameters, timed default sequences and finite repeat counts.
The animation random generator is isolated from gameplay and resets with
the session. Resolved ANIM_SOUNDS are available to the next effects slice.

Two synthetic C timeline tests cover zero FPS, speed scaling, minimum rate,
loop boundaries, default sequencing, hit pulses, rate ranges, two finite
repeats, death visibility and deterministic reset. They are protocol/runtime
evidence, not native gameplay evidence. All seventeen tests pass:

```sh
python3 -m unittest discover -s tests
bash scripts/n64/check.sh animation-programs
bash scripts/n64/temple.sh animation-program-final
```

The baseline passes all seven ROMs, deterministic conversion of nine
bundles plus music streams, N3 routes 5/5 and host recording segments
63/125. The diagnostic `n4_walk` worst frame is 35.411 ms, preserving the
previously recorded profiling issue; its mean is 16.663 ms.

The first integration run, `animation-program-route`, passes all 25,785
host/ROM state rows with zero position error and native room/score/kill/life
order, reaching SEEYA state 4 with 12,700 points and two hats. The raw sampler
still passes 5,289 poses, maximum component error `3.50e-7`. A subsequent
data audit found a two-repeat death definition; the final run below includes
that correction and the duration-range handling.

`animation-program-final` passes the same 25,785 exact state rows and all
28 room transitions, 14 score changes, four kills, hat loss and completion.
Music requests and regeneration checks pass. Audio has 10,310,144 frames,
peak 14,564, zero saturated samples and zero starvation; worst mixing time
is 4.576 ms. Heap at completion is 3,183,480 bytes (not a high-water mark).
Logic averages 6.961 ms, worst 22.096 ms; drawing averages 9.947 ms, worst
27.877 ms. These are CPU timings; RSP/RDP profiling is still outstanding.
The saved PLACE frame shows the upright animated boss with the live HUD;
the completion frame shows the exit state.

| Final private artifact | SHA-256 |
| --- | --- |
| Animation programs | `4e94607bb4fc35d7b2f5cdeaf432145cc3e3d2813f2d1504fd459f7704dba8b7` |
| Integration ROM | `a00f93df556635b623d681024cff8b4ee4a2334a425d2d211670215c6a0cbf60` |

Exact native AI animation phase, transition choreography and random
choices are not established by these checks. The adapter still selects its
main roles from the portable actors. This is a rendering/timeline improvement
with unchanged gameplay parity, not completion of all N4 animation review.
Effects, Controller Pak persistence, profiling, secondary emulators and the
completion capture/audit remain.
