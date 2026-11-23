# Initial Lair conversion survey

Status: **Conversion fails explicitly; no Lair N64 runtime evidence.** Normal-start
exit coverage remains 3/9 defaults. This is a dependency survey while Cat
performance verification runs, not a Lair implementation or completion claim.

The ordinary converter, with `UN.LEV` and `--scene-lighting`, rejects
`invalid particle clock`. A private read-only inspection identifies MINEFACT,
a child of HOT in HBOSS: period and delay are zero, lifetime is eight seconds,
and the factory is on. Its product is the null-controller `lavaballparent`.
Current particle discovery selects null-controller factory products, but the
periodic particle scheduler requires a positive period.

The same source inspection identifies HOT's `cobra` controller. The portable
actor export currently handles bat2, land and ordinary null controllers; cobra
needs its own observed behavior. Changing the mine timer alone cannot establish
this boss or the normal Lair route.

The existing native alternate-boss trace has active-mine observation transitions
at ticks 204, 700 and 1195, with one simultaneously observed mine. This is
consistent with controlled production and does not justify substituting a
per-frame periodic emitter. Address reuse can hide births; these observations
prove neither capacity nor the original scheduling implementation. Inspect the
original cobra/factory behavior and obtain focused native evidence before
choosing the portable gameplay representation.

Private artifacts under `build/n64/diagnostics/cat-lava-20261122-1/`:

- `lair-initial-convert-1.log`: ordinary conversion failure.
- `lair-clock-inventory-1.json`, `lair-controller-inventory-1.json`: resolved
  source fields; wrapper import/path failures remain in the numbered logs.
- `lair-native-boss-mine-observation-1.json`: scoped observations from the
  existing native `build/lair-boss-verified-a/entities.csv` in the original root.
- `lair-initial-survey-1.json`: failure and next dependency.

The survey reads the supplied archive and the existing native trace. Next,
establish cobra-controlled mine production and ownership with native evidence,
then implement a bounded gameplay representation and verify the normal route.
