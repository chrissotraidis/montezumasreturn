"""Drive the four diagonal inputs at the 16 ms simulation step."""
import csv

from fixtures.temple_diagonal_view import keys_at, verify_releases


def control(frame):
    return keys_at(frame.tick//2)


def verify(output):
    with (output / "animation.csv").open() as stream:
        legs = {int(row["tick"]): row for row in csv.DictReader(stream)
                if row["id"] == "PLAYER_LEGS" and row["node"] == "0"}
    verify_releases(legs, .016, ((826, 845, "MNTLSTAN", .48, 9.12),
                                (881, 909, "MNTRSTAN", 0, 9.6),
                                (945, 973, "MNTLSTAN", 0, 9.6),
                                (1009, 1057, "MNTRSTAN", 0, 9.6)))
