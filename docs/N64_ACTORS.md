# N64 actors, strikes and pickups

The original's intelligent actors are only partly decoded. The N64 engine
(`n64/engine/actors.c`) reproduces what the route needs, fitted to native
entity traces (`temple-complete-1/entities.csv`). Where a value is an
estimate, this file says so.

## Records

`n64/tools/mr64events.py` writes `actors.bin` (MR64AC01): every `IS_ENEMY`
object with a `bat2` (flying) or `land` (walking) controller, then every
`CAN_PICKUP` object. Actors keep their event object, so a death runs the
script's `DEATH_ACTIONS` (the eagles' bird counter and points).

## Max's strikes

- A fresh press of punch or kick starts a strike. Phase 1 lasts 7 ticks
  (0.112 s) and phase 2 lasts 16 ticks (0.256 s), as `combat_phase` shows.
- Every traced hit happened in phase 1, with the target 0.3 to 1.6 units in front of
  Max, within 0.9 to either side and from just below his centre to 0.8 above.
  The window is that box plus half the target's radius.
- A hit pushes the target 7 units/s along Max's facing for a 35-mass eagle
  (impulse 245, capped at 9 units/s) and makes it reel for 0.45 s.
- **Estimate:** damage is a flat 0.8. Traced drops range from 0.32 to 0.97,
  and the original sometimes applies them later, when the knocked-back body
  is stopped.

## Flyers (bat2: FLEX's eagles)

They wake when their room is seen (tick 2927 in the trace) and circle Max
about 1.6 units out at 1.4 rad/s, swooping in for 0.8 s every 3 s. Their
acceleration is limited to MAX_ATTACK_ACCEL / MASS. A bite inside 0.8
units takes HEALTH_PENALTY (0.03), and the bird then pulls away for half a
second. **Estimate:** the orbit and swoop timing; the traced birds hover 1
to 3 units away and pass in front of Max.

## Walkers (land: George, rats, Gog)

They turn toward Max at ATTACK_YAW_VELOCITY and walk or run at the
script's limits within MAX_ATTACK_DIST. They are held to MAX_FORCE / MASS,
fall under gravity and collide with the world as spheres. A punch or bite inside
radius + 0.5 + INIT_PUNCH_DIST takes BITE_DAMAGE_HI (0.1 when unset, which
matches George's traced 0.1 per punch), once per second. START_ASLEEP actors (Gog)
wait for a wake message.

## Pickups

Max collects a pickup when his centre comes within RADIUS + 0.5 of it. It adds
POINTS, HEALTH (capped at 1) and one treasure if IS_TREASURE, and its
body disappears.

## Not modelled yet

Impact damage from moving bodies (HOLLY's and FALL's skulls cost the original
0.005 to 0.16), surface health penalties (MONTE.SAT), and KIP animation.
