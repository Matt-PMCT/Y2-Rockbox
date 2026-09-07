#!/usr/bin/env python3
"""Host simulation for the corrected Beta V2.5 FM root broker."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BROKER = Path(os.environ.get(
    "Y2_FM_BROKER",
    ROOT / "build-intermediates/beta-v2.5-fm-stock-3.2.0-v8/system/"
           "payloads/y2_boot_route_broker-v25.sh",
))
BOOT_ID = "12345678-1234-1234-1234-123456789abc"


def executable(path: Path, body: str) -> None:
    path.write_text(body, encoding="utf-8")
    path.chmod(0o755)


def main() -> None:
    results = []
    with tempfile.TemporaryDirectory(prefix="y2-v25-fm-v2-") as temp_name:
        temp = Path(temp_name)
        bindir = temp / "bin"
        bindir.mkdir()
        request = temp / "request"
        responses = temp / "responses"
        am_log = temp / "am-log"
        prop = temp / "property"
        log = temp / "broker-log"
        broker = temp / "broker.sh"
        source = BROKER.read_text("ascii")
        source = source.replace('CONTENT="/system/bin/content"',
                                f'CONTENT="{bindir / "content"}"', 1)
        source = source.replace('/system/bin/toolbox sleep 0.1', 'sleep 0.01')
        source = source.replace(
            'CONTENT_OUTPUT="/data/local/tmp/.y2-content-$$.txt"',
            f'CONTENT_OUTPUT="{temp}/.y2-content-$$.txt"')
        source = source.replace(
            'CURRENT_BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)',
            f'CURRENT_BOOT_ID="{BOOT_ID}"', 1)
        source = source.replace(
            '[ -r /sys/class/switch/h2w/state ] || return 1', 'true', 1)
        source = source.replace(
            'FM_ANTENNA_STATE=$(cat /sys/class/switch/h2w/state 2>/dev/null)',
            'FM_ANTENNA_STATE=${TEST_ANTENNA_STATE:-1}', 1)
        source = source.replace(
            'FM_UPTIME=$(cat /proc/uptime 2>/dev/null)',
            'FM_UPTIME="${TEST_UPTIME:-101.50} 0.00"', 1)
        source = source.replace('[ -x /system/bin/ps ]',
                                f'[ -x "{bindir / "ps"}" ]', 1)
        source = source.replace('FM_PS_OUTPUT=$(/system/bin/ps 2>&1)',
                                f'FM_PS_OUTPUT=$("{bindir / "ps"}" 2>&1)', 1)
        broker.write_text(source, encoding="ascii")
        broker.chmod(0o755)

        executable(bindir / "content", f'''#!/bin/bash
case "$1" in
query) if [[ "${{3:-}}" == */fm_request && -s "{request}" ]]; then cat "{request}"; else echo "No result found."; fi ;;
delete) rm -f "{request}"; echo "Deleted 1 row." ;;
insert) echo "$*" >> "{responses}"; rm -f "{request}"; echo content://mock/inserted ;;
*) exit 2 ;;
esac
''')
        executable(bindir / "am", f'''#!/bin/bash
echo "$*" >> "{am_log}"
if [[ "${{1:-}}" == start ]]; then echo "Starting: Intent"; echo "Status: ok"; fi
exit 0
''')
        executable(bindir / "setprop", f'#!/bin/bash\necho "$2" > "{prop}"\n')
        executable(bindir / "getprop", f'#!/bin/bash\n[[ -f "{prop}" ]] && cat "{prop}"\n')
        executable(bindir / "ps", '''#!/bin/bash
if [[ "${TEST_PS_FAIL:-0}" == 1 ]]; then exit 7; fi
echo "${TEST_PS_HEADER:-USER PID PPID VSIZE RSS WCHAN PC NAME}"
[[ -n "${TEST_PS_ROW:-}" ]] && echo "$TEST_PS_ROW"
exit 0
''')
        environment = dict(os.environ, PATH=f"{bindir}:{os.environ['PATH']}")

        def run(state: str = "1", uptime: str = "101.50",
                ps_fail: str = "0", ps_header: str = "",
                ps_row: str = ""):
            env = dict(environment, TEST_ANTENNA_STATE=state,
                       TEST_UPTIME=uptime, TEST_PS_FAIL=ps_fail,
                       TEST_PS_HEADER=ps_header, TEST_PS_ROW=ps_row)
            return subprocess.run(
                ["bash", str(broker), "poll", "rockbox", BOOT_ID, str(log)],
                text=True, capture_output=True, env=env)

        def queue(request_id: str, operation: str) -> None:
            request.write_text(
                f"Row: 0 protocol_version=3, boot_id={BOOT_ID}, "
                f"request_id={request_id}, operation={operation}\n")

        queue("101000", "launch")
        launched = run()
        results.append(("fresh wired launch", launched.returncode == 0
                        and "start -f 0x34000000 -n com.innioasis.y2/"
                        "com.innioasis.y1.fm.FMMainActivity" in am_log.read_text()
                        and "status:s:ok" in responses.read_text()))

        launch_log = am_log.read_text()
        queue("101000", "launch")
        replay = run()
        results.append(("same-request replay does not relaunch",
                        replay.returncode == 0
                        and am_log.read_text() == launch_log
                        and "status:s:error-launch-cleaned"
                        in responses.read_text()))

        queue("101001", "stop")
        stopped = run()
        results.append(("package-scoped stop and verified process cleanup",
                        stopped.returncode == 0
                        and "broadcast --user 0 -a "
                        "com.mediatek.fm.STOP_FM -p com.innioasis.y2"
                        in am_log.read_text()))

        session = temp / f"fm-session-{BOOT_ID}.txt"
        session.write_text(
            "version=1\n"
            f"boot_id={BOOT_ID}\n"
            "request_id=101005\n"
            "state=launch-intent\n"
            "component=com.innioasis.y2/com.innioasis.y1.fm.FMMainActivity\n")
        before_uncertain = am_log.read_text()
        response_before_uncertain = responses.read_text()
        queue("101005", "launch")
        uncertain = run(ps_row=(
            "u0_a12 999999 1 1 1 ffffffff 00000000 com.innioasis.y2"))
        uncertain_response = responses.read_text()[
            len(response_before_uncertain):]
        results.append(("launch-intent replay never infers FM success from package PID",
                        uncertain.returncode == 0
                        and am_log.read_text() == before_uncertain
                        and "status:s:ok" not in uncertain_response
                        and "status:s:error-process-state-unknown"
                        in uncertain_response))
        session.unlink()

        response_before_failure = responses.read_text()
        queue("101003", "stop")
        unknown_process_state = run(ps_fail="1")
        response_after_failure = responses.read_text()[
            len(response_before_failure):]
        results.append(("process-enumeration failure is fail-closed",
                        unknown_process_state.returncode == 0
                        and "status:s:error-stop-fallback"
                        in response_after_failure
                        and "status:s:ok" not in response_after_failure))

        response_before_failure = responses.read_text()
        queue("101004", "stop")
        malformed_process_table = run(
            ps_header="PID USER NAME",
            ps_row="123 u0_a7 com.innioasis.y2")
        response_after_failure = responses.read_text()[
            len(response_before_failure):]
        results.append(("malformed process table is fail-closed",
                        malformed_process_table.returncode == 0
                        and "status:s:error-stop-fallback"
                        in response_after_failure
                        and "status:s:ok" not in response_after_failure))

        response_before_failure = responses.read_text()
        queue("101006", "stop")
        zero_pid = run(
            ps_header="USER PID PPID VSIZE RSS WCHAN PC S NAME",
            ps_row="u0_a7 0 1 1000 100 ffffffff 00000000 S com.innioasis.y2")
        response_after_failure = responses.read_text()[
            len(response_before_failure):]
        results.append(("PID zero process row is fail-closed",
                        zero_pid.returncode == 0
                        and "status:s:error-stop-fallback"
                        in response_after_failure
                        and "status:s:ok" not in response_after_failure))

        response_before_init = responses.read_text()
        queue("101007", "stop")
        valid_init = run(
            ps_header="USER PID PPID VSIZE RSS WCHAN PC S NAME",
            ps_row="root 1 0 1000 100 ffffffff 00000000 S /init")
        init_response = responses.read_text()[len(response_before_init):]
        results.append(("valid non-target PID one row permits confirmed absence",
                        valid_init.returncode == 0
                        and "status:s:ok" in init_response))

        before = am_log.read_text()
        queue("101002", "launch")
        no_antenna = run(state="0")
        results.append(("root-side antenna recheck",
                        no_antenna.returncode == 0
                        and am_log.read_text() == before
                        and "status:s:error-no-antenna"
                        in responses.read_text()))

        queue("1000", "launch")
        expired = run(state="1", uptime="101.50")
        results.append(("expired request rejected",
                        expired.returncode == 0 and am_log.read_text() == before
                        and "status:s:error-invalid-request"
                        in responses.read_text()))

        queue("100001", "launch")
        boundary = run(state="1", uptime="110.999")
        results.append(("10.998-second request rejected conservatively",
                        boundary.returncode == 0
                        and am_log.read_text() == before
                        and "status:s:error-invalid-request"
                        in responses.read_text()))

        for invalid_id, label in (("0", "zero"), ("08", "leading-zero"),
                                  ("12oops", "nonnumeric")):
            response_start = len(responses.read_text())
            queue(invalid_id, "launch")
            invalid = run(state="1", uptime="101.50")
            invalid_response = responses.read_text()[response_start:]
            results.append((f"{label} request ID rejected canonically",
                            invalid.returncode == 0
                            and am_log.read_text() == before
                            and "status:s:error-invalid-request"
                            in invalid_response))

        ready = subprocess.run(
            ["bash", str(broker), "ready", "rockbox", BOOT_ID, str(log)],
            text=True, capture_output=True, env=environment)
        results.append(("optional FM does not block readiness",
                        ready.returncode == 0 and prop.read_text().strip() == BOOT_ID))
        diagnostics = {
            "am": am_log.read_text() if am_log.exists() else "",
            "responses": responses.read_text() if responses.exists() else "",
            "broker_log": log.read_text() if log.exists() else "",
            "replay_stderr": replay.stderr,
        }

    report = {
        "all_passed": all(value for _name, value in results),
        "passed": sum(value for _name, value in results),
        "total": len(results),
        "checks": [{"name": name, "passed": value}
                   for name, value in results],
        "diagnostics": diagnostics,
    }
    print(json.dumps(report, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
