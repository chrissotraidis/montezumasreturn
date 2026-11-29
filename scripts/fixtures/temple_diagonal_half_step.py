"""Drive the four diagonal inputs at the 16 ms simulation step."""
from fixtures.temple_diagonal_view import keys_at


def control(frame):
    return keys_at(frame.tick//2)
