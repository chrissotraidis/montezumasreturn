#!/usr/bin/env python3
"""Play the normal retail campaign in a private iOS Simulator diagnostic host.

The diagnostic binary accepts original menu and gameplay keys. Each stage
starts from the preceding stage's actual iOS save, never from a Mac save.
This runner is separate from the shipped touch app and does not edit its data.
"""

import argparse
import csv
from itertools import zip_longest
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

from audit_campaign_playthrough import (
    FINAL_MOVIE, SMACK_CLOSE, SMACK_FRAME, audit_inputs, audit_stage, data_file,
)
from audit_profile import inspect, read_profile
from inventory_inputs import DISC_SHA256, EXTRACTION, ROOT, digest, verify_imported_disc
from smoke_ios_levels import BUNDLE, sim
from smoke_native_levels import parse_campaign
from verify_native_profile import PLAYER


DEFAULT_MAC_AUDIT = ROOT / "build/native/earned-campaign-audit.json"
DEFAULT_BINARY = ROOT / "build/mobile/simulator/ios/recomp/recomp_ios_campaign"
PROOF_KIND = "montezuma-ios-simulator-campaign"
RELEASED = re.compile(r"\[campaign-input\] released at original tick ([0-9]+)\b")
MENU_KEYS = {"DOWN", "LEFT", "RETURN", "RIGHT", "SPACE", "UP", "Y"}


def private(path, root):
    path = path.resolve()
    if root not in path.parents:
        raise ValueError(f"{path}: expected a private path below {root}")
    return path


def write_json(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2) + "\n")
    temporary.replace(path)


def verify_menu(path):
    text = path.read_text(encoding="ascii")
    elapsed = 0
    keys = set()
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "wait" and len(parts) == 2 and parts[1].isdigit():
            elapsed += int(parts[1])
        elif (parts[0] == "key" and len(parts) == 3 and parts[1] in MENU_KEYS
              and parts[2] in ("up", "down")):
            if parts[2] == "down" and parts[1] not in keys:
                keys.add(parts[1])
            elif parts[2] == "up" and parts[1] in keys:
                keys.remove(parts[1])
            else:
                raise ValueError(f"{path}: unmatched menu key transition: {line}")
        elif (parts[0] == "guestclick" and len(parts) == 3
              and all(n.isdigit() and 0 <= int(n) < limit for n, limit in zip(parts[1:], (640, 480)))):
            continue
        else:
            raise ValueError(f"{path}: unsupported menu command: {line}")
    if not 0 < elapsed <= 120000 or keys:
        raise ValueError(f"{path}: unfinished or invalid menu script")
    return text


def load_plan(path):
    audit = json.loads(private(path, ROOT / "build").read_text())
    stages = audit["verified_stages"]
    campaign = parse_campaign(EXTRACTION / "DATA/monte.ga0")
    if not audit.get("complete") or len(stages) != len(campaign):
        raise ValueError("the source must be the complete audited macOS campaign")
    plan = []
    previous = None
    for index, ((level, title, _), source) in enumerate(zip(campaign, stages)):
        if source["level"].lower() != level.lower():
            raise ValueError(f"stage {index + 1}: expected {level} in the source campaign")
        run = private(Path(source["run"]), ROOT / "build")
        record, previous = audit_stage(run, level, index, previous)
        menu = run / "menu.keys"
        verify_menu(menu)
        plan.append({"level": level, "title": title, "source": str(run),
                     "menu_sha256": digest(menu), "keys_sha256": digest(run / "keys.csv"),
                     "stop_tick": audit_inputs(run), "mac_finish_tick": record["finish_tick"],
                     "finish_room": record["finish_room"], "fmv": index + 1 == len(campaign)})
    if (plan[-1]["level"].lower() != "wood" or record["final_movie_frames"] != 1530
            or not record["closed_original_final_movie"]):
        raise ValueError("the original Halls source run must include the complete finale")
    return plan


class Lines:
    """Tail complete lines, including an unfinished line at the next poll."""

    def __init__(self, path):
        self.path = path
        self.file = None
        self.pending = ""

    def read(self):
        if self.file is None:
            if not self.path.is_file():
                return []
            self.file = self.path.open(encoding="utf-8", errors="replace", newline="")
        text = self.pending + self.file.read()
        lines = text.split("\n")
        self.pending = lines.pop()
        return lines

    def close(self):
        if self.file is not None:
            self.file.close()


class StageObservation:
    def __init__(self, output, stage, index):
        self.log = Lines(output / "run.log")
        self.trace = Lines(output / "campaign.csv")
        self.stage = stage
        self.index = index
        self.header = self.finish = self.release = None
        self.tick = 0
        self.movie_open = self.movie_close = False
        self.movie_frames = 0

    def refresh(self):
        for line in self.log.read():
            release = RELEASED.search(line)
            if release:
                tick = int(release[1])
                if self.release is not None or tick != self.stage["stop_tick"]:
                    raise ValueError(f"unexpected iOS input release tick {tick}")
                self.release = tick
            if not self.stage["fmv"] or self.movie_close:
                continue
            if not self.movie_open and FINAL_MOVIE.search(line):
                self.movie_open = True
            elif self.movie_open and SMACK_CLOSE.search(line):
                self.movie_close = True
                if self.movie_frames != 1530:
                    raise ValueError(f"the original finale closed after {self.movie_frames} frames")
            elif self.movie_open and SMACK_FRAME.search(line):
                self.movie_frames += 1

        for line in self.trace.read():
            if self.finish is not None:
                break
            fields = next(csv.reader([line]))
            if self.header is None:
                self.header = fields
                continue
            if len(fields) != len(self.header):
                raise ValueError("malformed original gameplay trace row")
            row = dict(zip(self.header, fields))
            if (row["level"].lower() != self.stage["level"].lower() or row["replay"] != "0"
                    or row["campaign_enabled"] != "1" or row["campaign_index"] != str(self.index)
                    or row["level_mode"] != "0"):
                raise ValueError(f"unexpected gameplay route: {row['level']} at original tick {row['tick']}")
            self.tick += 1
            if int(row["tick"]) != self.tick:
                raise ValueError(f"missing original iOS gameplay tick {self.tick}")
            if self.tick == 1 and (row["state"], row["exit_flag"], row["checkpoint"],
                                   row["best_time_recorded"]) != ("3", "0", "0", "0"):
                raise ValueError("the original stage did not start through the normal campaign menu")
            if row["state"] == "4" and row["exit_flag"] == "1":
                if row["room"] != self.stage["finish_room"] or self.tick <= self.stage["stop_tick"]:
                    raise ValueError(f"unexpected original finish at {row['room']} tick {self.tick}")
                self.finish = row

    def close(self):
        self.log.close()
        self.trace.close()


def saved_finish(profile, index, finish):
    if finish is None:
        return None
    try:
        if (profile / "player.lst").read_bytes() != b"Y*\r\n":
            return None
        saved = inspect(read_profile(profile / PLAYER))
    except (OSError, ValueError):
        return None  # the original writer can still be finishing
    stage = saved["stages"][index]
    if (saved["highest_unlocked_stage_index"] == index + 1
            and stage["best_score"] >= int(finish["score"]) and stage["best_time_raw"] > 0):
        return saved
    return None


def configure(data, disc, fmv):
    source = data_file(disc / "DATA", "monte.cfg" if fmv else "lowmem.cfg")
    config = data_file(data, "monte.cfg")
    contents = source.read_bytes()
    # The imported disc itself can be read-only. Replace just the C: copy.
    with tempfile.NamedTemporaryFile(dir=data, prefix=".monte-config-", delete=False) as tmp:
        tmp.write(contents)
    temporary = Path(tmp.name)
    try:
        temporary.replace(config)
    finally:
        temporary.unlink(missing_ok=True)
    return contents


def process_env(binary, output, data, disc, close, seconds, fmv):
    options = {
        "MONTE_IOS_DISC": disc, "RECOMP_EXE": data_file(data, "wmonte.exe"),
        "RECOMP_PROFILE_DIR": output / "profile", "RECOMP_INPUT_SCRIPT": output / "menu.keys",
        "MONTE_CAMPAIGN_TRACE": output / "campaign.csv", "RECOMP_FRAMES": output / "frames",
        "MONTE_IOS_KEYS": output / "reference.keys.csv", "MONTE_IOS_KEYS_LOG": output / "keys.csv",
        "MONTE_IOS_CLOSE_FILE": close,
        "RECOMP_PIN_CLOCK": "100:8", "RECOMP_MAX_FRAMES": "0", "RECOMP_MAX_SECONDS": seconds + 20,
        "RECOMP_FRAME_EVERY": "5000", "RECOMP_DDRAW_MODES": "320x200x8,320x240x8,640x400x8,640x480x8,800x600x8",
        "RECOMP_SHOW_WINDOW_ON_BOOT": "1", "RECOMP_SOFTWARE_FRAMEBUFFER": "1",
        "RECOMP_TRACE_IMPORTS": "ExitProcess,SmackDoFrame,SmackClose" if fmv else "ExitProcess",
    }
    resources = binary.parent / "campaign-resources"
    if not resources.is_dir():
        resources = binary.parent.parent / "MontezumaReturn.app"
    if resources.is_dir():
        options["RECOMP_RESOURCES_DIR"] = resources
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("SIMCTL_CHILD_", "RECOMP_", "MONTE_"))}
    env.update({"SIMCTL_CHILD_" + name: str(value) for name, value in options.items()})
    return env


def stop_process(process, close):
    if process.poll() is None:
        close.touch()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            # The guest also has an independent native timeout. Do not target
            # other processes or anything installed in the simulator.
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)


def run_stage(udid, binary, output, data, disc, stage, index, previous, seconds, extra_ticks, build):
    output.mkdir()
    profile = output / "profile"
    profile.mkdir()
    (output / "frames").mkdir()
    (output / "data").symlink_to("../data", target_is_directory=True)
    if previous is not None:
        (profile / "player.lst").write_bytes(b"Y*\r\n")
        (profile / PLAYER).write_bytes(previous)
        (output / "before.plr").write_bytes(previous)
    (output / "C-config.cfg").write_bytes(configure(data, disc, stage["fmv"]))
    source = Path(stage["source"])
    for name, dest, pin in (("menu.keys", "menu.keys", "menu_sha256"),
                            ("keys.csv", "reference.keys.csv", "keys_sha256")):
        shutil.copyfile(source / name, output / dest)
        if digest(output / dest) != stage[pin]:
            raise ValueError(f"{source}: the original input changed after the audit")
    close = output / "request-close"
    command = ["xcrun", "simctl", "spawn", udid, str(binary)]
    write_json(output / "simulator.json", {"kind": PROOF_KIND, "platform": "IOSSIMULATOR",
               "udid": udid, "binary_sha256": build, "command": command, "source": stage})
    observed = StageObservation(output, stage, index)
    env = process_env(binary, output, data, disc, close, seconds, stage["fmv"])
    with (output / "run.log").open("xb") as log:
        process = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + seconds
        try:
            while True:
                observed.refresh()
                saved = saved_finish(profile, index, observed.finish)
                movie_done = not stage["fmv"] or (observed.movie_close and observed.movie_frames == 1530)
                if observed.release is not None and saved is not None and movie_done:
                    break
                if observed.finish is None and observed.tick > stage["mac_finish_tick"] + extra_ticks:
                    raise ValueError(f"original inputs diverged before the {stage['level']} finish")
                if process.poll() is not None or time.monotonic() >= deadline:
                    raise ValueError(f"{stage['level']}: stopped before release, finish, save and required movie "
                                     f"(tick {observed.tick}, release {observed.release}, "
                                     f"finish {bool(observed.finish)}, save {bool(saved)}, "
                                     f"movie frames {observed.movie_frames}); see {output}")
                time.sleep(.20)
            close.touch()
            try:
                code = process.wait(timeout=20)
            except subprocess.TimeoutExpired as error:
                raise ValueError(f"{stage['level']}: did not close after the verified result") from error
        finally:
            observed.close()
            stop_process(process, close)

    native_log = (output / "run.log").read_text(errors="replace")
    if code != 0 and not (code == 3 and re.search(r"guest exit code:\s+2\b", native_log)):
        raise ValueError(f"{stage['level']}: abnormal iOS diagnostic exit {code}; see {output}")
    record, save = audit_mobile_stage(output, stage, index, previous)
    return record, save


def audit_mobile_stage(output, stage, index, previous):
    meta = json.loads((output / "simulator.json").read_text())
    command = meta.get("command", [])
    if (meta.get("kind") != PROOF_KIND or meta.get("platform") != "IOSSIMULATOR"
            or len(command) != 5 or command[:3] != ["xcrun", "simctl", "spawn"]
            or command[3] != meta.get("udid") or not re.fullmatch(r"[0-9a-f]{64}", meta["binary_sha256"])
            or meta.get("source") != stage):
        raise ValueError(f"{output}: expected a recorded iOS Simulator run")
    for filename, pin in (("menu.keys", "menu_sha256"), ("reference.keys.csv", "keys_sha256"),
                          ("keys.csv", "keys_sha256")):
        if digest(output / filename) != stage[pin]:
            raise ValueError(f"{output}: expected the audited original input file {filename}")
    if (output / "profile/player.lst").read_bytes() != b"Y*\r\n":
        raise ValueError(f"{output}: expected the original player's list")
    log = (output / "run.log").read_text(errors="replace")
    if RELEASED.findall(log) != [str(stage["stop_tick"])]:
        raise ValueError(f"{output}: no exact iOS gameplay input release")
    record, save = audit_stage(output, stage["level"], index, previous)
    if record["finish_room"] != stage["finish_room"]:
        raise ValueError(f"{output}: original finish appeared in the wrong room")
    if stage["fmv"] and (record["final_movie_frames"] != 1530 or not record["closed_original_final_movie"]):
        raise ValueError(f"{output}: did not verify all original finale frames and close")
    record["simulator_udid"] = meta["udid"]
    record["simulator_binary_sha256"] = meta["binary_sha256"]
    record["delivered_keys_sha256"] = stage["keys_sha256"]
    return record, save


def resume_runs(path, plan):
    path = private(path, ROOT / "build/mobile")
    report = path / "report.json" if (path / "report.json").is_file() else path / "progress.json"
    proof = json.loads(report.read_text())
    if proof.get("kind") != PROOF_KIND or not proof.get("verified_stages"):
        raise ValueError("resume requires a strictly audited iOS Simulator campaign prefix")
    records, previous = [], None
    for index, saved in enumerate(proof["verified_stages"]):
        if index >= len(plan):
            raise ValueError("the resume prefix contains too many stages")
        run = private(Path(saved["run"]), ROOT / "build/mobile")
        record, previous = audit_mobile_stage(run, plan[index], index, previous)
        records.append(record)
    return records, previous


def report_for(records, previous, count):
    latest = inspect(previous)["stages"][:len(records)]
    for stage, record in zip(latest, records):
        if stage["best_score"] != record["saved_score"] or stage["best_time_raw"] != record["saved_time_seconds"]:
            raise ValueError(f"the latest iOS save changed the original result for {record['level']}")
    return {"kind": PROOF_KIND, "platform": "IOSSIMULATOR", "complete": len(records) == count,
            "retail_main_stages": count, "total_gameplay_ticks": sum(r["finish_tick"] for r in records),
            "grand_total_saved_score": sum(r["best_score"] for r in latest),
            "grand_total_saved_seconds": sum(r["best_time_raw"] for r in latest),
            "verified_stages": records}


def compare_gameplay(mobile, mac):
    """Compare the original trace through the exit, omitting host wall time."""
    with (mobile / "campaign.csv").open(newline="") as a, (mac / "campaign.csv").open(newline="") as b:
        current, reference = csv.DictReader(a), csv.DictReader(b)
        # Early Mac campaign captures predate both enemy counters. New
        # captures must still match every counter recorded by the reference.
        counters = {"enemies_killed", "enemy_total"}
        legacy = counters.isdisjoint(reference.fieldnames or ()) and counters.issubset(current.fieldnames or ())
        for index, (left, right) in enumerate(zip_longest(current, reference), 1):
            if left is None or right is None:
                return {"matched_ticks": index - 1, "matched_finish": False, "difference": "trace ended"}
            left.pop("elapsed_ms")
            right.pop("elapsed_ms")
            if legacy:
                for key in counters:
                    left.pop(key)
            if left != right:
                fields = {key: [left.get(key), right.get(key)] for key in sorted(left.keys() | right.keys())
                          if left.get(key) != right.get(key)}
                return {"matched_ticks": index - 1, "matched_finish": False, "difference": fields}
            if left["state"] == "4" and left["exit_flag"] == "1":
                return {"matched_ticks": index, "matched_finish": True}
    return {"matched_ticks": 0, "matched_finish": False, "difference": "no original finish"}


def compare_mac_stage(record, stage):
    mobile, mac = Path(record["run"]), Path(stage["source"])
    result = compare_gameplay(mobile, mac)
    if (not result["matched_finish"] or
            result["matched_ticks"] != record["finish_tick"] or
            result["matched_ticks"] != stage["mac_finish_tick"]):
        detail = result.get("difference", "finish tick differs")
        raise ValueError(f"{stage['level']}: macOS gameplay diverged after "
                         f"{result['matched_ticks']} matching ticks: {detail}")
    if read_profile(mobile / "profile" / PLAYER) != read_profile(mac / "profile" / PLAYER):
        raise ValueError(f"{stage['level']}: original save differs from macOS")
    return {"level": stage["level"], **result, "matched_save": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("udid", help="UUID of the booted test simulator")
    parser.add_argument("output", type=Path, help="new evidence directory below build/mobile/")
    parser.add_argument("--binary", type=Path, default=DEFAULT_BINARY, help="private iOS campaign diagnostic")
    parser.add_argument("--disc", type=Path, help="verified private Disc tree; defaults to the imported app disc")
    parser.add_argument("--app-bundle", default=BUNDLE, help="bundle ID holding the imported Disc tree")
    parser.add_argument("--mac-audit", type=Path, default=DEFAULT_MAC_AUDIT)
    parser.add_argument("--through", type=int, default=9, help="last one-based stage to verify")
    parser.add_argument("--resume", type=Path, help="audited iOS output prefix to recheck and continue")
    parser.add_argument("--seconds", type=int, default=1200, help="wall-clock cap per stage")
    parser.add_argument("--extra-ticks", type=int, default=2400, help="original tick margin before divergence")
    parser.add_argument("--plan", action="store_true", help="audit the Mac inputs and print the plan without launching")
    parser.add_argument("--audit-only", action="store_true", help="recheck existing iOS evidence without launching")
    args = parser.parse_args()
    try:
        plan = load_plan(args.mac_audit)
        if not 1 <= args.through <= len(plan) or args.seconds < 1 or args.extra_ticks < 1:
            raise ValueError("choose a valid stage and positive limits")
        if args.plan:
            print(json.dumps(plan[:args.through], indent=2))
            return
        output = private(args.output, ROOT / "build/mobile")
        if args.audit_only:
            records, previous = resume_runs(output, plan)
            report = report_for(records, previous, len(plan))
            report["mac_gameplay_comparison"] = [
                compare_mac_stage(record, stage) for stage, record in zip(plan, records)
            ]
            print(json.dumps(report, indent=2))
            return
        binary = private(args.binary, ROOT / "build/mobile")
        if not os.access(binary, os.X_OK):
            raise ValueError(f"missing executable: {binary}")
        info = subprocess.check_output(["xcrun", "vtool", "-show-build", str(binary)], text=True)
        if not re.search(r"^\s*platform\s+IOSSIMULATOR\b", info, re.MULTILINE):
            raise ValueError("the campaign runner needs the private iOS Simulator binary")
        disc = args.disc
        if disc is None:
            container = Path(sim(args.udid, "get_app_container", args.app_bundle, "data").stdout.strip())
            disc = container / "Library/Application Support/MontezumaReturn/Disc"
        disc = disc.resolve()
        verify_imported_disc(disc)
        records, previous = resume_runs(args.resume, plan) if args.resume else ([], None)
        if len(records) >= args.through:
            raise ValueError("the resume prefix must end before the requested stage")
        comparisons = [compare_mac_stage(record, stage) for stage, record in zip(plan, records)]
        output.mkdir(parents=True)
        data = output / "data"
        shutil.copytree(disc / "DATA", data)
        write_json(output / "plan.json", {"kind": PROOF_KIND, "simulator": args.udid,
                   "binary": str(binary), "build_version": info, "disc": str(disc),
                   "disc_sha256": DISC_SHA256, "stages": plan[:args.through]})
        build = digest(binary)
        if records:
            write_json(output / "progress.json", report_for(records, previous, len(plan)))
        for index in range(len(records), args.through):
            stage = plan[index]
            print(f"Starting {index + 1}: {stage['title']}", flush=True)
            record, previous = run_stage(args.udid, binary, output / stage["level"].lower(), data,
                                         disc, stage, index, previous, args.seconds, args.extra_ticks, build)
            comparisons.append(compare_mac_stage(record, stage))
            records.append(record)
            write_json(output / "progress.json", report_for(records, previous, len(plan)))
            print(f"{stage['title']}: original tick {record['finish_tick']}, earned unlock {record['unlock']}",
                  flush=True)
        report = report_for(records, previous, len(plan))
        report["mac_gameplay_comparison"] = comparisons
        write_json(output / "report.json", report)
    except subprocess.CalledProcessError as error:
        parser.exit(1, f"iOS campaign: {(error.stderr or '').strip() or error}\n")
    except (OSError, ValueError, KeyError, csv.Error) as error:
        parser.exit(1, f"iOS campaign: {error}\n")


if __name__ == "__main__":
    main()
