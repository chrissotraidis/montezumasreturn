"""Repeat the cave sidesteps at a 16 ms simulation step."""

from fixtures.temple_strafe_view import keys_at


def control(frame):
    return keys_at(frame.tick//2)
