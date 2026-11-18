"""Read initial body defaults after entering Temple through the original menus."""
def control(frame):
    if frame.campaign and frame.campaign.get("level")=="t1" and frame.entities.get("GOG"):
        return None
    return ()
