#!/usr/bin/env python3
"""Read-only live ADB capture for the V18 plugged-in diagnostic boot gate."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "build-intermediates/beta-v2.5-v18-live-boot"
PROPERTY_NAMES = (
    "sys.boot_completed",
    "dev.bootcomplete",
    "y2.firmware.route",
    "y2.firmware.effective_route",
    "y2.p14.route_dispatched",
    "y2.bootanim.titlegate",
    "y2.v25.stock_suppressed",
    "init.svc.bootanim",
    "init.svc.y2v36stockroute",
    "init.svc.y2v40routeguard",
    "init.svc.y2v39usbguard",
)


def adb(*args: str, timeout: float = 8.0) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["adb", *args], text=True, capture_output=True, timeout=timeout)


def shell(command: str, timeout: float = 8.0) -> str:
    result = adb("shell", command, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"adb shell failed: {result.returncode}")
    return result.stdout.replace("\r", "")


def parse_properties(text: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in text.splitlines():
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key] = value
    return values


def capture_file(out: Path, name: str, command: str, timeout: float = 30.0) -> None:
    try:
        data = shell(command, timeout=timeout)
    except Exception as exc:  # preserve the rest of the capture on one failed probe
        data = f"capture_error={type(exc).__name__}: {exc}\n"
    (out / name).write_text(data, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--wait-seconds", type=float, default=120.0)
    parser.add_argument("--max-seconds", type=float, default=110.0)
    parser.add_argument("--poll-seconds", type=float, default=0.25)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    print("Waiting read-only for Y2 ADB...")
    while time.monotonic() - started < args.wait_seconds:
        try:
            state = adb("get-state", timeout=2.0)
            if state.returncode == 0 and state.stdout.strip() == "device":
                break
        except (subprocess.TimeoutExpired, OSError):
            pass
        time.sleep(0.25)
    else:
        raise SystemExit("Y2 ADB did not become available before the wait bound")

    connected = time.monotonic()
    boot_id = shell("cat /proc/sys/kernel/random/boot_id").strip()
    prop_command = "; ".join(f'echo {name}=$(getprop {name} 2>/dev/null)' for name in PROPERTY_NAMES)
    prop_command = "echo uptime=$(cat /proc/uptime 2>/dev/null); " + prop_command
    samples: list[dict[str, object]] = []
    last_focus_at = -10.0
    success_stable = 0
    while time.monotonic() - connected <= args.max_seconds:
        sample_time = time.monotonic() - connected
        try:
            values = parse_properties(shell(prop_command, timeout=4.0))
        except Exception as exc:
            values = {"probe_error": f"{type(exc).__name__}: {exc}"}
        sample: dict[str, object] = {
            "host_elapsed_seconds": round(sample_time, 3),
            "host_time": dt.datetime.now(dt.timezone.utc).isoformat(),
            **values,
        }
        if sample_time - last_focus_at >= 2.0:
            try:
                sample["focus"] = " | ".join(
                    line.strip() for line in shell(
                        'dumpsys activity activities 2>/dev/null | grep -E "mResumedActivity|mFocusedActivity"',
                        timeout=5.0,
                    ).splitlines()
                )
            except Exception as exc:
                sample["focus_error"] = f"{type(exc).__name__}: {exc}"
            last_focus_at = sample_time
        samples.append(sample)
        print(json.dumps(sample, sort_keys=True), flush=True)
        if values.get("y2.bootanim.titlegate") == "1" and values.get("init.svc.bootanim") == "stopped":
            success_stable += 1
            if success_stable >= 4:
                break
        else:
            success_stable = 0
        time.sleep(args.poll_seconds)

    (out / "timeline.json").write_text(json.dumps({
        "boot_id": boot_id,
        "connected_host_time": dt.datetime.now(dt.timezone.utc).isoformat(),
        "samples": samples,
    }, indent=2) + "\n", encoding="utf-8")
    capture_file(out, "final-state.txt", f"id; cat /proc/uptime; getprop; cat /proc/sys/kernel/random/boot_id")
    capture_file(out, "activities.txt", "dumpsys activity activities")
    capture_file(out, "windows.txt", "dumpsys window windows")
    capture_file(out, "processes.txt", "ps")
    capture_file(out, "logcat.txt", "logcat -d -v time", timeout=60.0)
    capture_file(out, "route-files.txt",
                 f"for F in /data/local/tmp/Y2_V81_DEBUG/*{boot_id}*; do echo ===$F===; cat $F 2>/dev/null; done")
    final = samples[-1] if samples else {}
    passed = final.get("y2.bootanim.titlegate") == "1" and final.get("init.svc.bootanim") == "stopped"
    print(json.dumps({"output": str(out), "boot_id": boot_id, "live_gate_passed": passed}, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
