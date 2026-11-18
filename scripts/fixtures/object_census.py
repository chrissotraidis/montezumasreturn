"""Stop after three untouched native gameplay ticks for a read-only census.

Run with MONTE_ENTITY_OBJECT_AUDIT=1 and --close-on-stop. The normal menus
still create the private player and start the original level.
"""


def control(frame):
    if frame.campaign and frame.tick >= 3:
        return None
    return ()
