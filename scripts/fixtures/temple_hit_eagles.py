"""Native key-only hit audit, stopping after both eagles' death rewards."""
from fixtures.temple_waterway import Temple
route=Temple()
finished=None


def control(frame):
    global finished
    row=frame.campaign
    if row and row['room']=='FLEX' and int(row['score'])>=1200:
        if finished is None:finished=float(row['stage_seconds'])
        return None if float(row['stage_seconds'])>finished+.6 else ()
    return route.control(frame)
