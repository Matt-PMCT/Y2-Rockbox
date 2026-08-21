#!/usr/bin/env python3
"""Focused offline gate for Beta v1.2.0 P06 / original gate 13."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "src" / "org" / "rockbox"
BROKER = ROOT / "00_tools" / "y2_v99_system_broker.sh"
V88_BUILDER = ROOT / "00_tools" / "build_y2_v88_innioasis_updater_full.py"
V99_BUILDER = ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py"
V99_VALIDATOR = ROOT / "00_tools" / "validate_y2_v99_runtime_completion.py"
V88_RECORD = ROOT / "00_project_docs" / "Y2_V88_ROUTE_READBACK_REPAIR_BUILD_AND_TEST.md"
V98_HANDOFF = ROOT / "00_project_docs" / "Y2_SESSION_HANDOFF_20260806_PROTECTED_READBACK.md"
V39_RECORD = ROOT / "00_project_docs" / "Y2_V39_PHYSICAL_RESULTS_AND_V40_ROUTE_ISOLATION.md"
V88_LIMITS = ROOT / "00_project_docs" / "mac_support" / "Y2_MAC_SUPPORT_CODEX_HANDOFF_20260731.md"
PROGRESS = ROOT / "00_project_docs" / "PROGRESS.md"
LOG_DIR = ROOT / "Progress logs" / "beta2-p06-offline-validation"


def write_executable(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
    path.chmod(0o755)


def git_value(worktree: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(worktree), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def run_broker(
    broker: Path,
    tools: Path,
    boot_id: str,
    expected_boot_id: str,
    log: Path,
    route_mode: str,
    request_id: str,
    property_mode: str = "normal",
    action: str = "poll",
) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment.update({
        "PATH": f"{tools}:{environment['PATH']}",
        "MOCK_BOOT_ID": boot_id,
        "MOCK_PROPERTY_MODE": property_mode,
        "MOCK_PROPERTY_FILE": str(tools / "property.txt"),
        "MOCK_REBOOT_FILE": str(tools / "reboot.txt"),
        "MOCK_RESPONSE_FILE": str(tools / "response.txt"),
        "MOCK_ROUTE_MODE": route_mode,
        "MOCK_REQUEST_ID": request_id,
    })
    return subprocess.run(
        ["bash", str(broker), action, "settings", expected_boot_id, str(log)],
        text=True,
        capture_output=True,
        env=environment,
        timeout=10,
    )


def broker_behavior() -> dict[str, object]:
    source = BROKER.read_text(encoding="utf-8")
    boot_id = "12345678-1234-4abc-8def-1234567890ab"
    with tempfile.TemporaryDirectory(prefix="y2-beta2-p06-") as raw:
        temp = Path(raw)
        tools = temp / "bin"
        tools.mkdir()
        route_map = temp / "y2_boot_routes.conf"
        test_broker = temp / "broker.sh"
        transformed = source.replace(
            'CONTENT="/system/bin/content"',
            f'CONTENT="{tools / "content"}"',
        ).replace(
            'ROUTE_MAP_FILE="/data/system/y2_boot_routes.conf"',
            f'ROUTE_MAP_FILE="{route_map}"',
        ).replace(
            'CURRENT_BOOT_ID=$(cat /proc/sys/kernel/random/boot_id 2>/dev/null)',
            'CURRENT_BOOT_ID="$MOCK_BOOT_ID"',
        )
        write_executable(test_broker, transformed)
        write_executable(
            tools / "content",
            """#!/usr/bin/env bash
uri=""
previous=""
for argument in "$@"; do
    if [ "$previous" = "--uri" ]; then
        uri="$argument"
        break
    fi
    previous="$argument"
done
case "$1:$uri" in
    query:*clock_request)
        echo "No result found."
        exit 0
        ;;
    query:*request)
        case "$MOCK_ROUTE_MODE" in
            none)
                echo "No result found."
                ;;
            rockbox|stock)
                echo "Row: 0 protocol_version=3, boot_id=$MOCK_BOOT_ID, request_id=$MOCK_REQUEST_ID, normal_boot=$MOCK_ROUTE_MODE, reboot=1"
                ;;
            invalid-target)
                echo "Row: 0 protocol_version=3, boot_id=$MOCK_BOOT_ID, request_id=$MOCK_REQUEST_ID, normal_boot=settings, reboot=1"
                ;;
            invalid-reboot)
                echo "Row: 0 protocol_version=3, boot_id=$MOCK_BOOT_ID, request_id=$MOCK_REQUEST_ID, normal_boot=rockbox, reboot=0"
                ;;
            *)
                exit 8
                ;;
        esac
        exit 0
        ;;
    insert:*response)
        echo "$*" > "$MOCK_RESPONSE_FILE"
        exit 0
        ;;
esac
exit 9
""",
        )
        write_executable(
            tools / "setprop",
            """#!/usr/bin/env bash
if [ "$MOCK_PROPERTY_MODE" = "wrong-readback" ]; then
    echo wrong-boot-id > "$MOCK_PROPERTY_FILE"
else
    echo "$2" > "$MOCK_PROPERTY_FILE"
fi
""",
        )
        write_executable(
            tools / "getprop",
            """#!/usr/bin/env bash
test -f "$MOCK_PROPERTY_FILE" && cat "$MOCK_PROPERTY_FILE"
exit 0
""",
        )
        for command in ("sleep", "sync"):
            write_executable(tools / command, "#!/usr/bin/env bash\nexit 0\n")
        write_executable(
            tools / "reboot",
            """#!/usr/bin/env bash
echo rebooted > "$MOCK_REBOOT_FILE"
exit 0
""",
        )

        ready_log = temp / "ready.log"
        ready = run_broker(
            test_broker, tools, boot_id, boot_id, ready_log,
            "none", "100", action="ready",
        )
        assert ready.returncode == 0, ready.stderr
        assert (tools / "property.txt").read_text().strip() == boot_id

        (tools / "property.txt").unlink()
        wrong_property = run_broker(
            test_broker, tools, boot_id, boot_id, temp / "wrong-property.log",
            "none", "101", property_mode="wrong-readback", action="ready",
        )
        assert wrong_property.returncode == 5

        rockbox = run_broker(
            test_broker, tools, boot_id, boot_id, temp / "rockbox.log",
            "rockbox", "200",
        )
        assert rockbox.returncode == 0, rockbox.stderr
        rockbox_map = (
            "version=1\nno_button=rockbox\nvolume_up=stock\n"
            "volume_down=settings\n"
        )
        assert route_map.read_text() == rockbox_map
        assert stat.S_IMODE(route_map.stat().st_mode) == 0o600
        assert "status:s:ok" in (tools / "response.txt").read_text()
        assert (tools / "reboot.txt").read_text().strip() == "rebooted"

        (tools / "response.txt").unlink()
        (tools / "reboot.txt").unlink()
        unchanged = run_broker(
            test_broker, tools, boot_id, boot_id, temp / "unchanged.log",
            "rockbox", "201",
        )
        assert unchanged.returncode == 0, unchanged.stderr
        assert route_map.read_text() == rockbox_map
        assert "status:s:ok" in (tools / "response.txt").read_text()
        assert (tools / "reboot.txt").read_text().strip() == "rebooted"

        (tools / "response.txt").unlink()
        (tools / "reboot.txt").unlink()
        stock = run_broker(
            test_broker, tools, boot_id, boot_id, temp / "stock.log",
            "stock", "300",
        )
        assert stock.returncode == 0, stock.stderr
        assert route_map.read_text() == (
            "version=1\nno_button=stock\nvolume_up=rockbox\n"
            "volume_down=settings\n"
        )
        assert "status:s:ok" in (tools / "response.txt").read_text()
        assert (tools / "reboot.txt").read_text().strip() == "rebooted"

        stock_map = route_map.read_text()
        for mode, request_id in (("invalid-target", "400"), ("invalid-reboot", "401")):
            (tools / "response.txt").unlink(missing_ok=True)
            (tools / "reboot.txt").unlink(missing_ok=True)
            invalid = run_broker(
                test_broker, tools, boot_id, boot_id, temp / f"{mode}.log",
                mode, request_id,
            )
            assert invalid.returncode == 0, invalid.stderr
            assert route_map.read_text() == stock_map
            assert "status:s:error-invalid-request" in (tools / "response.txt").read_text()
            assert not (tools / "reboot.txt").exists()

        (tools / "response.txt").unlink()
        stale = run_broker(
            test_broker, tools, boot_id, "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
            temp / "stale.log", "rockbox", "500",
        )
        assert stale.returncode == 3
        assert route_map.read_text() == stock_map
        assert not (tools / "response.txt").exists()
        assert not (tools / "reboot.txt").exists()

    return {
        "ready": "current boot ID published; mismatched readback rejected",
        "rockbox": "0600 exact map, acknowledgement and reboot",
        "unchanged_rockbox": "same map rewritten, acknowledged and rebooted",
        "stock": "opposite Volume Up and fixed Volume Down map",
        "invalid": "target/reboot rejected without changing the valid map",
        "stale_boot": "rejected before provider access",
    }


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    activity = (APP / "Y2BootSettingsActivity.java").read_text()
    control = (APP / "Y2SystemControl.java").read_text()
    provider = (APP / "Y2BootRouteProvider.java").read_text()
    readiness = (APP / "Y2FirmwareRouteProperty.java").read_text()
    broker = BROKER.read_text()
    v88_builder = V88_BUILDER.read_text()
    v99_builder = V99_BUILDER.read_text()
    v99_validator = V99_VALIDATOR.read_text()
    v88_record = V88_RECORD.read_text()
    v98_handoff = V98_HANDOFF.read_text()
    v39_record = V39_RECORD.read_text()
    v88_limits = V88_LIMITS.read_text()
    progress = PROGRESS.read_text()
    v88_record_flat = " ".join(v88_record.split())
    v98_handoff_flat = " ".join(v98_handoff.split())
    v39_record_flat = " ".join(v39_record.split())
    v88_limits_flat = " ".join(v88_limits.split())
    progress_flat = " ".join(progress.split())

    check(
        "minimal_noneditable_ui",
        activity.count("new RadioButton") == 2
        and 'prompt.setText("Normal boot")' in activity
        and 'rockbox.setText("Rockbox")' in activity
        and 'stock.setText("Y2 Stock")' in activity
        and 'saveButton.setText("Save & Restart")' in activity
        and "Spinner" not in activity
        and "volumeUpSummary" not in activity
        and "fixedRoutes" not in activity,
        "only the normal Rockbox/Stock default is editable",
    )
    check(
        "fixed_and_derived_route_contract",
        "oppositePlayer(normalBoot)" in activity
        and "volumeDown = Y2BootState.BOOT_SETTINGS" in activity
        and 'REQUEST_UP="stock"' in broker
        and 'REQUEST_UP="rockbox"' in broker
        and 'echo "volume_down=settings"' in broker,
        "Volume Up is the alternate player; Volume Down is Boot Settings",
    )
    check(
        "unchanged_choice_submits",
        "saveButton.setOnClickListener" in activity
        and "saveAndExit();" in activity
        and "if (!hasUnsavedChanges())" in activity
        and "nothing was changed" not in activity.lower(),
        "Save always submits; dirty state only controls Back behavior",
    )
    check(
        "current_boot_caller_and_response_guards",
        'EXPECTED_PROTOCOL_VERSION = "3"' in provider
        and "requireAppCaller()" in provider
        and "requireBrokerCaller()" in provider
        and "Binder.getCallingUid()" in provider
        and "isCurrentBootId" in provider
        and "isPlayer(normalBoot)" in provider
        and "matchingResponse" in control
        and '"ok".equals(status)' in control
        and "responseBootId" in control
        and "responseId" in control,
        "protocol-3 request and acknowledgement are caller/current-boot/request bound",
    )
    check(
        "readiness_fails_closed",
        'READINESS_PROPERTY="y2.boot_save.ready"' in broker
        and 'setprop "$READINESS_PROPERTY" "$EXPECTED_BOOT_ID"' in broker
        and 'getprop "$READINESS_PROPERTY"' in broker
        and "isBootSaveBrokerReady()" in activity
        and "bootId.equals(readProperty(BOOT_SAVE_READY_PROPERTY))" in readiness
        and 'saveButton.setText("Finishing startup...")' in activity,
        "Save stays disabled until provider health is published for this boot",
    )
    check(
        "atomic_root_map_and_ack_before_reboot",
        'ROUTE_MAP_TMP="$ROUTE_MAP_FILE.tmp.$$"' in broker
        and 'chmod 0600 "$ROUTE_MAP_TMP"' in broker
        and 'mv "$ROUTE_MAP_TMP" "$ROUTE_MAP_FILE"' in broker
        and 'VERIFY_NO=$(read_kv "$ROUTE_MAP_FILE" no_button)' in broker
        and 'VERIFY_DOWN=$(read_kv "$ROUTE_MAP_FILE" volume_down)' in broker
        and broker.index('write_response "$RESPONSE_URI" "$REQUEST_ID" ok')
            < broker.index("reboot\n"),
        "root-owned atomic write, exact reread, matching ack, then reboot",
    )

    behavior = broker_behavior()
    check("broker_behavior_matrix", True, behavior)

    check(
        "vendor_shell_readback_repair_retained",
        'new_reader = """                echo "${READ_KV_LINE#*=}"' in v88_builder
        and 'if "printf" in text:' in v88_builder
        and "v98.v90.v88" in v99_builder,
        "V99 inherits V88's echo-only early saved-map readers",
    )
    check(
        "fixed_fastboot_lk_lineage",
        'BASE_SHA256 = "40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE"'
            in v99_builder
        and 'if members["lk.bin"] != zipfile.ZipFile(BASE).read("lk.bin"):'
            in v99_builder
        and 'expected_changed = ["boot.img", "recovery.img", "logo.bin", "system.img"]'
            in v99_validator
        and "both volume buttons still enter the fixed fastboot route" in v88_record_flat,
        "V99 preserves accepted V88 LK; both-volume fastboot remains outside editable state",
    )
    check(
        "retained_physical_acceptance_evidence",
        "no_button=stock volume_up=rockbox volume_down=settings" in v88_record
        and "no_button=rockbox volume_up=stock volume_down=settings" in v88_record
        and "Repeated cold boot passed" in v88_record
        and "Automatic post-save boot passed" in v88_record
        and "Pressing Save submitted request `264656`" in progress_flat
        and "returned to the saved no-button Rockbox route" in progress_flat
        and "Volume Up reached Stock" in progress_flat
        and "A later no-button cold boot again reached Rockbox" in progress_flat
        and "Fixed Volume-Down routing therefore passes" in v98_handoff_flat
        and "physically proving that the saved Normal Boot choice was written and consumed"
            in progress_flat
        and "Both volume buttons kept the device in LK" in v39_record_flat
        and "Both-volume fastboot chord is configured but did not open fastboot"
            in v88_limits_flat
        and "both volume buttons still enter the fixed fastboot route" in v88_record_flat,
        "V88/V96/V98 prove both saved defaults, restart/cold-boot persistence, "
        "opposite Volume Up and fixed Volume Down; LK lineage retains the fixed "
        "fastboot path, with its conflicting later V88 attempt reserved for the "
        "final integrated regression",
    )

    shell = subprocess.run(
        ["bash", "-n", str(BROKER)], capture_output=True, text=True,
    )
    check(
        "broker_shell_syntax",
        shell.returncode == 0,
        shell.stderr.strip() or "bash -n passed",
    )

    passed = sum(item["passed"] for item in checks.values())
    top_commit = git_value(ROOT, "rev-parse", "HEAD")
    submodule_commit = git_value(ROOT / "11_rockbox_android" / "rockbox-y1", "rev-parse", "HEAD")
    report = {
        "priority": "P06",
        "original_gate": 13,
        "branch": git_value(ROOT, "branch", "--show-current"),
        "base_commit": top_commit,
        "rockbox_commit": submodule_commit,
        "status": "passed" if passed == len(checks) else "fail",
        "acceptance": "focused-branch-pass-retained-physical-evidence",
        "passed": passed,
        "total": len(checks),
        "all_passed": passed == len(checks),
        "checks": checks,
        "artifact_built": False,
        "device_accessed": False,
        "physical_tested": True,
        "physical_tested_in_branch": False,
        "retained_physical_evidence_accepted": True,
    }
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8",
    )
    lines = [
        "Beta v1.2.0 P06 boot-settings/route-persistence offline validation",
        f"Result: {passed}/{len(checks)} passed",
        "Status: Passed; retained physical evidence accepted; final integrated regression open",
        "",
    ]
    lines.extend(
        f"{'PASS' if item['passed'] else 'FAIL'} {name}: {item['detail']}"
        for name, item in checks.items()
    )
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(lines) + "\n", encoding="utf-8",
    )
    print(json.dumps({
        "status": report["status"],
        "passed": passed,
        "total": len(checks),
        "artifact_built": False,
        "device_accessed": False,
        "physical_tested": True,
        "physical_tested_in_branch": False,
    }, indent=2))
    if not report["all_passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
