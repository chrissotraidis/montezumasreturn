# Monkey Madness cannon and tooth branch

An ARM64 macOS diagnostic used the US V1.29W `platter` rooms. It reordered the
entry room to `APEFACE`, placed Max near the stock third spearhead, and added
two copies of that spearhead nearby. Max collected all three with an ordinary
jump. The cannon and all rooms beyond it were unchanged.

Max followed the east side of the `APEFACE` ramp, entered `APECANON`, and
inserted all three spearheads. The three original decorations enabled and
`SPDOOR` moved from z 30.443 to z 31.653. Max crossed the opened doorway and
took the original rising ramp into `FIRECATC`. There he jumped between all
nine rotating decks, from the lowest standing height of y −2.02 to the
highest at y 5.98. He jumped onto the west ledge, crossed `CATCHALL`, and
entered `CIRCDRP` at (−51.66, 7.34, 46.21) without taking damage.

Private evidence: `build/native/monkey-cannon-probe-02/` and
`build/native/monkey-cannon-probe-04/`. The reusable input sequence is
`MonkeyCannonRoute.reach_tooth_room()` in `scripts/fixtures/monkey_cannon.py`.
The added pickups were only for this diagnostic; the route expects all
three original spearheads to be in inventory in a normal game.
