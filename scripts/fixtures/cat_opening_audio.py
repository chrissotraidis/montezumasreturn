"""Record the unassisted Cat entrance through the requested stage time."""
import os


def control(frame):
    if frame.campaign and float(frame.campaign["stage_seconds"]) >= float(os.environ["CAT_OPEN_SECONDS"]):
        return None
    return ()
