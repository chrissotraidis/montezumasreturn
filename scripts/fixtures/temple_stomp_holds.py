"""Measure Temple airborne stomp timing with six holds and six press offsets."""

import csv


# Each jump starts on the cave floor, with the view already pitched down.
CASES = (
    (8, 1), (8, 2), (8, 4), (8, 12), (8, 24), (8, 40),
    (1, 40), (5, 40), (10, 40), (15, 40), (20, 40), (25, 40),
)


def control(frame):
    tick = frame.tick
    if tick >= 390 + 65 * len(CASES):
        return None
    keys = ["pagedown"] if tick >= 355 else []
    if tick >= 390:
        case, elapsed = divmod(tick - 390, 65)
        offset, hold = CASES[case]
        if elapsed < 14:
            keys.append("ctrl")
        if offset <= elapsed < offset + hold:
            keys.append("space")
    return keys


def verify(output):
    with (output / "campaign.csv").open() as source:
        rows = {int(row["tick"]): row for row in csv.DictReader(source)}
    with (output / "animation.csv").open() as source:
        poses = {int(row["tick"]): row["current"] for row in csv.DictReader(source)
                 if row["node"] == "0" and row["id"] == "PLAYER_LEGS"}
    active_ticks = (2, 2, 4, 12, 18, 18, 18, 18, 18, 16, 12, 6)
    for case, ((offset, hold), active) in enumerate(zip(CASES, active_ticks)):
        start = 390 + 65 * case
        phases = [rows[i]["combat_phase"] for i in range(start + 1, start + 66)]
        expected = ["0"] * offset + ["1"] * active + ["2"] * 8
        expected += ["0"] * (65 - len(expected))
        if phases != expected or any((poses[i] == "MNTSTOMP") != (phase != "0")
                                     for i, phase in zip(range(start + 1, start + 66), phases)):
            raise ValueError(f"Unexpected stomp for press offset {offset}, hold {hold}")
