"""Measure the eight-pearl opening dive in the original Mac engine."""
import csv


def control(frame):
    row = frame.campaign
    if not row or row["level"].lower() != "water":
        return ()
    t = float(row["stage_seconds"])
    if t > 7.55:
        return None
    return ("up",) if 2.544 <= t < 3.664 else ()


def verify(output):
    with (output / "campaign.csv").open(newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["level"].lower() == "water"]
    if not rows or rows[0]["room"] != "WENTER":
        raise ValueError("expected the ordinary Dragonfly entrance")
    end = rows[-1]
    if (end["room"], end["treasure"], end["score"], end["lives"]) != ("HICHAIR", "8", "4000", "3"):
        raise ValueError("expected eight opening pearls and all three hats")
