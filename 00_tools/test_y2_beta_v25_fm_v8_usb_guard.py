#!/usr/bin/env python3
"""Host matrix for the V8 authenticated FM exception in the USB guard."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / (
    "build-intermediates/Y2-Rockbox-Beta-v0.2.5-"
    "beta-v2.5-fm-stock-3.2.0-v8-TEST.zip")
spec = importlib.util.spec_from_file_location(
    "v8_builder", ROOT / "00_tools/build_y2_beta_v25_fm_stock_v8.py")
builder = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(builder)


def main() -> None:
    with zipfile.ZipFile(PACKAGE) as archive:
        _parts, _header, entries = builder.BASE.parse_ramdisk(
            archive.read("boot.img"))
    guard = next(entry["data"].decode("ascii") for entry in entries
                 if entry["name"] == "sbin/y2v39usbguard.sh")
    read_kv = guard[guard.index("read_kv() {"):guard.index("\nmkdir -p")]
    policy = guard[guard.index("fm_session_allows_stock() {"):
                   guard.index("\nsuppress_hidden_stock() {")]
    results = []
    boot_id = "12345678-1234-1234-1234-123456789abc"
    component = "com.innioasis.y2/com.innioasis.y1.fm.FMMainActivity"
    with tempfile.TemporaryDirectory(prefix="y2-v8-usb-guard-") as temp_name:
        temp = Path(temp_name)
        session = temp / f"fm-session-{boot_id}.txt"
        harness = temp / "guard-policy.sh"
        harness.write_text(
            "#!/bin/sh\n" + read_kv + "\n" + policy + f'''\n
DATA_ROOT="{temp}"
BOOT_ID="{boot_id}"
FM_ACTIVITY="{component}"
ls() {{ echo "${{TEST_META:--rw------- 0 0 150 2026-09-08 session}}"; }}
cat() {{ echo "${{TEST_UPTIME:-101.50}} 0.00"; }}
dumpsys() {{
    case "${{TEST_ACTIVITY:-focused}}" in
        focused) echo "  mFocusedActivity: ActivityRecord{{41d81ac0 u0 $FM_ACTIVITY t4}}" ;;
        history) echo "  realActivity=$FM_ACTIVITY" ;;
        suffix) echo "  mFocusedActivity: ActivityRecord{{41d81ac0 u0 ${{FM_ACTIVITY}}Other t4}}" ;;
    esac
}}
fm_session_allows_stock
''', encoding="ascii")
        harness.chmod(0o755)

        def run(body: str, **values: str) -> subprocess.CompletedProcess[str]:
            session.write_text(body, encoding="ascii")
            return subprocess.run(
                ["sh", str(harness)], text=True, capture_output=True,
                env=dict(os.environ, **values))

        def record(name: str, expected: int, body: str, **values: str) -> None:
            result = run(body, **values)
            results.append({"name": name, "passed": result.returncode == expected,
                            "exit": result.returncode, "stderr": result.stderr})

        base = (f"version=1\nboot_id={boot_id}\nrequest_id=101000\n"
                f"state=launched\ncomponent={component}\n")
        record("launched exact live FM activity allowed", 0, base)
        record("launched session without FM task rejected", 1, base,
               TEST_ACTIVITY="none")
        record("historical FM task is not foreground", 1, base,
               TEST_ACTIVITY="history")
        record("component suffix cannot impersonate FM", 1, base,
               TEST_ACTIVITY="suffix")
        record("wrong boot rejected", 1, base.replace(boot_id, "other", 1))
        record("wrong component rejected", 1,
               base.replace(component, "com.innioasis.y2/Other"))
        record("non-root owner rejected", 1, base,
               TEST_META="-rw------- 2000 2000 150 date session")
        record("non-0600 mode rejected", 1, base,
               TEST_META="-rw-r--r-- 0 0 150 date session")
        intent = base.replace("state=launched", "state=launch-intent")
        record("fresh launch intent allowed", 0, intent, TEST_UPTIME="101.50")
        record("expired launch intent rejected", 1, intent, TEST_UPTIME="200.00")
        record("leading-zero request rejected without arithmetic", 1,
               intent.replace("request_id=101000", "request_id=08"))
        record("nonnumeric request rejected", 1,
               intent.replace("request_id=101000", "request_id=12oops"))
        record("zero request rejected", 1,
               intent.replace("request_id=101000", "request_id=0"))
        record("cleaned session rejected", 1,
               base.replace("state=launched", "state=cleaned"))
    report = {"all_passed": all(item["passed"] for item in results),
              "passed": sum(item["passed"] for item in results),
              "total": len(results), "checks": results}
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
