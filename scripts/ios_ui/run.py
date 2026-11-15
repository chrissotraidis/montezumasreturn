#!/usr/bin/env python3
"""Send native XCTest touches to an existing app on a Simulator or a device."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import signal
import subprocess
import time
import uuid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def run(argv, *, cwd=None, log=None):
    if log is None:
        subprocess.run(argv, cwd=cwd, check=True)
        return
    with log.open("w") as out:
        try:
            subprocess.run(argv, cwd=cwd, stdout=out, stderr=subprocess.STDOUT, check=True)
        except subprocess.CalledProcessError as error:
            raise ValueError(f"{argv[0]} failed ({error.returncode}); see {log}") from error


def configured_test_run(products, plan):
    manifests = list(products.glob("TouchDriver_*.xctestrun"))
    if len(manifests) != 1:
        raise ValueError(f"expected one UI test manifest in {products}")
    with manifests[0].open("rb") as file:
        manifest = plistlib.load(file)
    target = manifest.get("TouchDriver")
    if not target or not target.get("IsUITestBundle") or target.get("UITargetAppPath"):
        raise ValueError("expected an independent UI test target with no application to install")
    env = target.setdefault("EnvironmentVariables", {})
    env["MONTE_UI_PLAN"] = json.dumps(plan, separators=(",", ":"))
    configured = products / "TouchDriver-Plan.xctestrun"
    with configured.open("wb") as file:
        plistlib.dump(manifest, file)
    return configured, target["TestHostBundleIdentifier"]


def resume_test_runner(sim, runner_id, log):
    # Xcode 26.6 can leave its Simulator runner stopped if the device service
    # hub fails. Resume only the exact test executable on the selected UUID.
    if "DTServiceHubClient failed to bless service hub" not in log.read_text():
        return False
    app = subprocess.run(["xcrun", "simctl", "get_app_container", sim, runner_id, "app"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    if app.returncode:
        return False
    runner = Path(app.stdout.strip()) / "TouchDriver-Runner"
    if sim not in runner.parts:
        return False
    for row in subprocess.check_output(["ps", "-axo", "pid=,state=,comm="], text=True).splitlines():
        fields = row.split(maxsplit=2)
        if len(fields) == 3 and fields[1].startswith("T") and Path(fields[2]) == runner:
            try:
                os.kill(int(fields[0]), signal.SIGCONT)
            except ProcessLookupError:
                return False
            print(f"Resumed Xcode's stopped test runner on {sim}", flush=True)
            return True
    return False


def execute_test(argv, *, cwd, log, sim, runner_id, resume):
    if not resume:
        run(argv, cwd=cwd, log=log)
        return
    with log.open("w") as out, subprocess.Popen(
        argv, cwd=cwd, stdout=out, stderr=subprocess.STDOUT
    ) as test:
        started = time.monotonic()
        resumed = False
        while test.poll() is None:
            time.sleep(1)
            if not resumed and time.monotonic() - started > 15:
                resumed = resume_test_runner(sim, runner_id, log)
        if test.returncode:
            raise ValueError(f"{argv[0]} failed ({test.returncode}); see {log}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--udid", type=uuid.UUID, help="booted iOS Simulator UUID")
    target.add_argument("--device", help="connected, unlocked iPhone or iPad UDID")
    parser.add_argument("--team", default=os.environ.get("RECOMP_IOS_TEAM", ""),
                        help="development team that signs the test runner on a device")
    parser.add_argument("--plan", required=True, type=Path, help="JSON bundle ID and touch actions")
    parser.add_argument("--launch-env", action="append", default=[], metavar="NAME=VALUE",
                        help="add an environment variable to the test app's fresh launch")
    parser.add_argument("--resume-stalled-runner", action="store_true",
                        help="work around Xcode's Simulator service-hub failure")
    args = parser.parse_args()
    device = args.device
    sim = device or str(args.udid).upper()
    try:
        if device and not re.fullmatch(r"[A-Fa-f0-9-]{20,40}", device):
            raise ValueError("--device requires a device UDID")
        if device and not args.team:
            raise ValueError("--device requires --team or RECOMP_IOS_TEAM to sign the test runner")
        plan = json.loads(args.plan.read_text())
        bundle = plan.get("bundle_id") if isinstance(plan, dict) else None
        if not isinstance(bundle, str) or not re.fullmatch(r"[A-Za-z0-9.-]+", bundle):
            raise ValueError("plan requires a bundle_id")
        if not isinstance(plan.get("actions"), list) or not 1 <= len(plan["actions"]) <= 256:
            raise ValueError("plan requires 1–256 touch actions")
        if "launch_environment" in plan or args.launch_env:
            environment = plan.get("launch_environment", {})
            if plan.get("relaunch", True) is not True or not isinstance(environment, dict):
                raise ValueError("launch_environment requires a fresh app launch and a mapping of strings")
            for assignment in args.launch_env:
                name, delimiter, value = assignment.partition("=")
                if not delimiter:
                    raise ValueError("--launch-env requires NAME=VALUE")
                environment[name] = value
            if any(not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or
                   not isinstance(value, str) or "\0" in value for name, value in environment.items()):
                raise ValueError("invalid test app launch environment")
            plan["launch_environment"] = environment
        if not device:
            devices = json.loads(subprocess.check_output(["xcrun", "simctl", "list", "devices", "booted", "-j"]))
            ios_devices = [entry for runtime, entries in devices["devices"].items()
                           if runtime.startswith("com.apple.CoreSimulator.SimRuntime.iOS-")
                           for entry in entries]
            if not any(entry["udid"].upper() == sim and entry["state"] == "Booted" for entry in ios_devices):
                raise ValueError("the selected UUID is not a booted iOS Simulator")
            installed = subprocess.run(["xcrun", "simctl", "get_app_container", sim, bundle, "app"],
                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if installed.returncode:
                raise ValueError(f"{bundle} is not installed on {sim}")
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        output = ROOT / "build" / "mobile" / "ui-driver" / f"{timestamp}-{sim[:8]}"
        output.mkdir(parents=True)
        print(f"UI test artifacts: {output}", flush=True)
        for member in ("project.yml", "TouchDriver.swift", "TouchSynthesis.h", "TouchSynthesis.m"):
            shutil.copyfile(HERE / member, output / member)
        (output / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")
        derived = output / "DerivedData"
        destination = f"platform=iOS,id={device}" if device else f"platform=iOS Simulator,id={sim}"
        # A device runs the test runner only when it is signed for that device.
        signing = (["-allowProvisioningUpdates", f"DEVELOPMENT_TEAM={args.team}",
                    "CODE_SIGN_STYLE=Automatic"] if device else [])
        run(["xcodegen", "generate"], cwd=output, log=output / "generate.log")
        run(["xcodebuild", "build-for-testing", "-project", "MontezumaTouch.xcodeproj",
             "-scheme", "TouchDriver", "-destination", destination,
             "-derivedDataPath", str(derived), *signing], cwd=output, log=output / "build.log")
        manifest, runner_id = configured_test_run(derived / "Build" / "Products", plan)
        execute_test(["xcodebuild", "test-without-building", "-xctestrun", str(manifest),
                      "-destination", destination, "-parallel-testing-enabled", "NO",
                      "-resultBundlePath", str(output / "touches.xcresult"), *signing[:1]],
                     cwd=output, log=output / "test.log", sim=sim,
                     runner_id=runner_id, resume=args.resume_stalled_runner and not device)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"iOS touch driver: {error}\n")


if __name__ == "__main__":
    main()
