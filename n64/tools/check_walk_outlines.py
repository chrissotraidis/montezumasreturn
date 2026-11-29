"""Compare N64 walking or sidestep outlines with matched original Mac poses."""
import argparse
import csv
import json
from pathlib import Path

from check_player_stance import BackgroundChanged, silhouette
from check_player_view import read_probe


def records(folder, name):
    with (folder / name).open() as stream:
        return list(csv.DictReader(stream))


def check(native, cartridge, strafe=False, diagonal=False, resting=False):
    visible, raised = native / "visible", native / "raised"
    for name in ("campaign.csv", "entities.csv", "animation.csv"):
        a, b = (records(folder, name) for folder in (visible, raised))
        for row in a + b:
            row.pop("elapsed_ms", None)
        if not a or a != b:
            raise ValueError(f"native visible and raised runs disagree in {name}")
    with (visible / "present.csv").open() as stream:
        presentations = {int(t): int(f) for t, f in csv.reader(stream)}
    if (visible / "present.csv").read_bytes() != (raised / "present.csv").read_bytes():
        raise ValueError("native captures do not have the same presentation schedule")

    # Fixed comparisons use the same relative tick after each button press.
    aligned = {}
    if strafe:
        aligned = {785: (898, "MNTRSH", "1"), 790: (908, "MNTRSH", "1"),
                   792: (912, "MNTLSH", "2"), 800: (928, "MNTLSH", "2")}
    elif resting:
        aligned = {851: (828, "MNTLSTAN", "4"), 883: (884, "MNTRSTAN", "3"),
                   915: (948, "MNTLSTAN", "4"), 949: (1016, "MNTRSTAN", "3")}
    elif diagonal:
        aligned = {835: (788, "MNTWALK", "0"), 872: (862, "MNTWALK", "0"),
                   905: (928, "MNTWALK", "0"), 940: (998, "MNTWALK", "0")}
    clips = {tick: clip for tick, clip, _ in aligned.values()}
    poses = {True: [], False: []}
    fixed_poses = {}
    for row in records(visible, "animation.csv"):
        tick = int(row["tick"])
        if row["id"] != "PLAYER_LEGS" or row["node"] != "0":
            continue
        if aligned:
            if row["current"] != clips.get(tick):
                continue
        elif row["current"] != "MNTWALK" or not (782 <= tick <= 848 or 910 <= tick <= 976):
            continue
        presentation = presentations[tick]
        shot = f"frame_{presentation:04d}.ppm"
        try:
            mask = silhouette(visible / shot, raised / shot, True, walking=True)
        except BackgroundChanged:
            continue
        pose = (float(row["current_frame"]), tick, presentation, mask)
        if aligned:
            fixed_poses[tick] = pose
        else:
            poses[tick < 910].append(pose)

    full = read_probe(cartridge / "view.log")
    hidden = read_probe(cartridge / "view_hidden.log")
    if len(full) < 601 or len(full) != len(hidden) or any(
            a[:5]+a[6:] != b[:5]+b[6:] for a, b in zip(full, hidden)):
        raise ValueError("cartridge poses or stage clocks disagree")
    states = {int(row[0]): row for row in full}
    report = []
    for frame in (aligned if aligned else (558, 562, 566, 570, 596, 600, 606)):
        state = states[frame]
        if state[8] != ("0" if resting else "1"):
            raise ValueError(f"unexpected movement at frame {frame}")
        phase = float(state[9])

        def gap(candidate):
            distance = abs(candidate[0] - phase)
            if resting:
                return distance
            return min(distance, (20.999 if strafe else 38.999) - distance)

        if aligned:
            tick, _, variant = aligned[frame]
            if state[10] != variant or tick not in fixed_poses:
                raise ValueError(f"missing matching visible stride at frame {frame}")
            best = fixed_poses[tick]
        else:
            matches = poses[frame < 590]
            if not matches:
                raise ValueError("no clean native reference for this direction")
            best = min(matches, key=gap)
        if gap(best) > .5:
            raise ValueError(f"no native pose within half a stride frame of cartridge frame {frame}")
        filename = f"frame-{frame}.png"
        mask = silhouette(cartridge / "view-png" / filename, cartridge / "view_hidden-png" / filename,
                          False, walking=True)
        if not mask.any() or not best[3].any():
            raise ValueError("empty walking outline")
        overlap, union = int((mask & best[3]).sum()), int((mask | best[3]).sum())
        report.append(dict(cartridge_frame=frame, native_tick=best[1], native_presentation=best[2],
                           phase_error=gap(best), intersection=overlap, union=union, iou=overlap/union))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("native", type=Path, help="output from capture_native_walk.py")
    parser.add_argument("cartridge", type=Path, help="paired view logs and decoded view-png / view_hidden-png")
    route = parser.add_mutually_exclusive_group()
    route.add_argument("--diagonal", action="store_true", help="compare the four diagonal poses")
    route.add_argument("--resting", action="store_true", help="compare the resting foot after each diagonal")
    route.add_argument("--strafe", action="store_true", help="compare the four aligned sidestep samples")
    args = parser.parse_args()
    print(json.dumps(check(args.native, args.cartridge, args.strafe, args.diagonal, args.resting), indent=2))
