"""Retain the original Cat reference command and cutoff variable."""
from fixtures.opening_audio import stop_at


def control(frame):
    return stop_at(frame, "CAT_OPEN_SECONDS")
