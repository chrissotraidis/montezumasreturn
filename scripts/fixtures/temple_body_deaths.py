"""Native body-effect audit; stop at Gog's delayed death reward, before SEEYA."""
from fixtures.temple_complete import control as temple_control


def control(frame):
    row=frame.campaign
    if row and row.get("room")=="PLACE" and int(row.get("score") or 0)>=11700:
        return None
    return temple_control(frame)
