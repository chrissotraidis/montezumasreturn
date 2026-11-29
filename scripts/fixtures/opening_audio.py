"""Hold neutral controls until the requested original stage time."""
import os


def stop_at(frame, seconds_variable):
    if frame.campaign and float(frame.campaign["stage_seconds"]) >= float(os.environ[seconds_variable]):
        return None
    return ()


def control(frame):
    return stop_at(frame, "OPENING_AUDIO_SECONDS")
