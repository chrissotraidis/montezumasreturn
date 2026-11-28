"""Stand still on a normal bonus entrance until the authored clock expires."""


def control(frame):
    row = frame.campaign
    if row and row["state"] == "6":
        return None
    return ()
