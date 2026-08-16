#!/usr/bin/env python3
"""Focused offline source and behavior gate for the V96 save-readiness repair."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
APP = (
    ROOT / "11_rockbox_android" / "rockbox-y1" / "android" / "src"
    / "org" / "rockbox"
)
BROKER = ROOT / "00_tools" / "y2_v96_boot_save_broker.sh"
V87_BROKER = ROOT / "00_tools" / "y2_v87_boot_save_broker.sh"
LOG_DIR = ROOT / "Progress logs" / "v96-offline-validation"
APK = (
    ROOT / "build-intermediates" / "rockbox-android-y2-v96-save-readiness"
    / "rockbox-y2-v96-save-readiness.apk"
)
SYSTEM_OUT = (
    ROOT / "build-intermediates"
    / "y2-rockbox-system-prototype-v96-save-readiness"
)
AUTOCONF = (
    ROOT / ".toolchains" / "container-home" / "work" / "y2-rockbox"
    / "12_build_outputs" / "rockbox-android-y2-build-v96-480x360"
    / "autoconf.h"
)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def write_executable(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
    path.chmod(0o755)


def normalize_v96_broker(text: str) -> str:
    text = text.replace(
        'BUILD="y2-v96-save-readiness"',
        'BUILD="y2-v87-vendor-shell-save"',
        1,
    )
    text = text.replace('READINESS_PROPERTY="y2.boot_save.ready"\n', "", 1)
    readiness_function = '''publish_readiness() {
    setprop "$READINESS_PROPERTY" "$EXPECTED_BOOT_ID"
    PUBLISHED_BOOT_ID=$(getprop "$READINESS_PROPERTY" 2>/dev/null)
    [ "$PUBLISHED_BOOT_ID" = "$EXPECTED_BOOT_ID" ]
}

'''
    if text.count(readiness_function) != 1:
        raise AssertionError("V96 readiness function drifted")
    text = text.replace(readiness_function, "", 1)
    v96_ready = '''        if ! publish_readiness; then
            log_event "save_broker=health-failed reason=readiness-property-write-failed property=$READINESS_PROPERTY expected=$EXPECTED_BOOT_ID actual=$PUBLISHED_BOOT_ID"
            exit 5
        fi
        log_event "save_broker=ready health=provider-query-ok protocol=$PROTOCOL_VERSION boot_id=$EXPECTED_BOOT_ID route=$ROUTE request_waiting=$QUERY_HAS_REQUEST readiness_property=$READINESS_PROPERTY"
'''
    v87_ready = '''        log_event "save_broker=ready health=provider-query-ok protocol=$PROTOCOL_VERSION boot_id=$EXPECTED_BOOT_ID route=$ROUTE request_waiting=$QUERY_HAS_REQUEST"
'''
    if text.count(v96_ready) != 1:
        raise AssertionError("V96 ready action drifted")
    return text.replace(v96_ready, v87_ready, 1)


def run_broker(
    broker: Path,
    tools: Path,
    boot_id: str,
    log: Path,
    content_mode: str,
    property_mode: str,
    action: str,
) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment.update({
        "PATH": f"{tools}:{environment['PATH']}",
        "MOCK_CONTENT_MODE": content_mode,
        "MOCK_BOOT_ID": boot_id,
        "MOCK_PROPERTY_MODE": property_mode,
        "MOCK_PROPERTY_FILE": str(tools / "property.txt"),
        "MOCK_RESPONSE_FILE": str(tools / "response.txt"),
        "MOCK_REBOOT_FILE": str(tools / "reboot.txt"),
    })
    return subprocess.run(
        ["bash", str(broker), action, "settings", boot_id, str(log)],
        text=True,
        capture_output=True,
        env=environment,
        timeout=10,
    )


def broker_behavior() -> dict[str, object]:
    source = BROKER.read_text(encoding="utf-8")
    boot_id = "12345678-1234-4abc-8def-1234567890ab"
    with tempfile.TemporaryDirectory(prefix="y2-v96-readiness-") as raw:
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
case "$1:$MOCK_CONTENT_MODE" in
    query:no-result)
        echo "No result found."
        exit 0
        ;;
    query:request-rockbox)
        echo "Row: 0 protocol_version=3, boot_id=$MOCK_BOOT_ID, request_id=12345, normal_boot=rockbox, reboot=1"
        exit 0
        ;;
    query:request-stock)
        echo "Row: 0 protocol_version=3, boot_id=$MOCK_BOOT_ID, request_id=67890, normal_boot=stock, reboot=1"
        exit 0
        ;;
    query:java-error)
        echo "Error while accessing provider:org.rockbox.y2.bootroutes" >&2
        echo "java.lang.IllegalArgumentException: before system ready" >&2
        exit 0
        ;;
    insert:*)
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
            test_broker, tools, boot_id, ready_log,
            "no-result", "normal", "ready")
        assert ready.returncode == 0, ready.stderr
        assert (tools / "property.txt").read_text().strip() == boot_id
        assert "health=provider-query-ok" in ready_log.read_text()
        assert "readiness_property=y2.boot_save.ready" in ready_log.read_text()

        (tools / "property.txt").unlink()
        provider_error_log = temp / "provider-error.log"
        provider_error = run_broker(
            test_broker, tools, boot_id, provider_error_log,
            "java-error", "normal", "ready")
        assert provider_error.returncode == 4
        assert not (tools / "property.txt").exists()

        property_error_log = temp / "property-error.log"
        property_error = run_broker(
            test_broker, tools, boot_id, property_error_log,
            "no-result", "wrong-readback", "ready")
        assert property_error.returncode == 5
        assert "readiness-property-write-failed" in property_error_log.read_text()

        (tools / "property.txt").unlink()
        rockbox_log = temp / "rockbox.log"
        rockbox = run_broker(
            test_broker, tools, boot_id, rockbox_log,
            "request-rockbox", "normal", "poll")
        assert rockbox.returncode == 0, rockbox.stderr
        assert not (tools / "property.txt").exists()
        assert route_map.read_text() == (
            "version=1\nno_button=rockbox\nvolume_up=stock\n"
            "volume_down=settings\n"
        )
        assert "status:s:ok" in (tools / "response.txt").read_text()
        assert (tools / "reboot.txt").read_text().strip() == "rebooted"

        (tools / "response.txt").unlink()
        (tools / "reboot.txt").unlink()
        stock_log = temp / "stock.log"
        stock = run_broker(
            test_broker, tools, boot_id, stock_log,
            "request-stock", "normal", "poll")
        assert stock.returncode == 0, stock.stderr
        assert route_map.read_text() == (
            "version=1\nno_button=stock\nvolume_up=rockbox\n"
            "volume_down=settings\n"
        )
        assert "status:s:ok" in (tools / "response.txt").read_text()
        assert (tools / "reboot.txt").read_text().strip() == "rebooted"

    return {
        "ready": "exact current boot ID published",
        "provider_error": "readiness withheld",
        "property_readback_error": "readiness rejected",
        "rockbox": "write/readback/ack/reboot passed",
        "stock": "write/readback/ack/reboot passed",
    }


def validate_binary_artifacts() -> dict[str, object]:
    required = (
        APK,
        AUTOCONF,
        SYSTEM_OUT / "system.img",
        SYSTEM_OUT / "Rockbox.v96.apk",
        SYSTEM_OUT / "Rockbox.dump.apk",
        SYSTEM_OUT / "libmisc.dump.so",
        SYSTEM_OUT / "librockbox.dump.so",
        SYSTEM_OUT / "broker.dump.sh",
        SYSTEM_OUT / "e2fsck.txt",
        SYSTEM_OUT / "sparse_analysis.txt",
        SYSTEM_OUT / "system.img.sha256.txt",
    )
    missing = [str(path.relative_to(ROOT)) for path in required if not path.is_file()]
    if missing:
        raise AssertionError("missing V96 binary artifacts: " + ", ".join(missing))

    with zipfile.ZipFile(APK) as archive:
        bad_member = archive.testzip()
        if bad_member is not None:
            raise AssertionError(f"APK CRC failed at {bad_member}")
        dex = archive.read("classes.dex")
        binary_manifest = archive.read("AndroidManifest.xml")
        apk_libmisc = archive.read("lib/armeabi/libmisc.so")
        apk_librockbox = archive.read("lib/armeabi/librockbox.so")

    dex_tokens = (
        b"y2_rockbox_v96_save_readiness_marker.txt",
        b"96-save-readiness",
        b"Finishing startup...",
        b"Save & Restart",
        b"y2.boot_save.ready",
        b"NativeCore:ready build=96 versionCode=96",
        b"content://org.rockbox.y2.bootroutes/request",
        b"content://org.rockbox.y2.bootroutes/response",
    )
    missing_dex = [token.decode() for token in dex_tokens if token not in dex]
    if missing_dex:
        raise AssertionError("compiled DEX tokens absent: " + ", ".join(missing_dex))

    manifest_tokens = (
        "android.intent.category.HOME",
        "org.rockbox.y2.bootroutes",
        "Y2BootRouteProvider",
    )
    missing_manifest = [
        token for token in manifest_tokens
        if token.encode("utf-16le") not in binary_manifest
    ]
    if missing_manifest:
        raise AssertionError(
            "binary manifest tokens absent: " + ", ".join(missing_manifest))

    badging_path = SYSTEM_OUT / "apk-badging.txt"
    sdk = os.environ.get("ANDROID_SDK_PATH")
    aapt = Path(sdk) / "build-tools" / "19.1.0" / "aapt" if sdk else None
    if aapt is not None and aapt.is_file():
        badging_process = subprocess.run(
            [str(aapt), "dump", "badging", str(APK)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if badging_process.returncode != 0:
            raise AssertionError("aapt badging failed: " + badging_process.stderr)
        badging_path.write_text(badging_process.stdout, encoding="utf-8")
    if not badging_path.is_file():
        raise AssertionError("exact binary manifest badging has not been recorded")
    badging = badging_path.read_text(encoding="utf-8")
    package_line = next(
        (line for line in badging.splitlines() if line.startswith("package: ")),
        "",
    )
    if (
        "name='org.rockbox'" not in package_line
        or "versionCode='96'" not in package_line
        or "versionName='1.0-v96'" not in package_line
    ):
        raise AssertionError("compiled APK identity is not exact V96: " + package_line)

    autoconf = AUTOCONF.read_text(encoding="utf-8")
    if "#define LCD_WIDTH 480" not in autoconf:
        raise AssertionError("compiled LCD width is not 480")
    if "#define LCD_HEIGHT 360" not in autoconf:
        raise AssertionError("compiled LCD height is not 360")

    apk_bytes = APK.read_bytes()
    if (SYSTEM_OUT / "Rockbox.v96.apk").read_bytes() != apk_bytes:
        raise AssertionError("system input APK differs from built V96 APK")
    if (SYSTEM_OUT / "Rockbox.dump.apk").read_bytes() != apk_bytes:
        raise AssertionError("APK extracted from system image differs from built V96 APK")
    if (SYSTEM_OUT / "libmisc.dump.so").read_bytes() != apk_libmisc:
        raise AssertionError("libmisc.so extracted from system image differs from APK")
    if (SYSTEM_OUT / "librockbox.dump.so").read_bytes() != apk_librockbox:
        raise AssertionError("librockbox.so extracted from system image differs from APK")
    broker_bytes = BROKER.read_bytes()
    if (SYSTEM_OUT / "y2_boot_route_broker.sh").read_bytes() != broker_bytes:
        raise AssertionError("system broker input differs from exact V96 broker")
    if (SYSTEM_OUT / "broker.dump.sh").read_bytes() != broker_bytes:
        raise AssertionError("broker extracted from system image differs from exact V96 broker")

    for stem in (
        "lib-libmisc.so",
        "lib-librockbox.so",
        "etc-y2_boot_route_broker.sh",
    ):
        stat = (SYSTEM_OUT / f"{stem}-stat.txt").read_text(encoding="utf-8")
        xattr = (SYSTEM_OUT / f"{stem}-xattr.txt").read_text(encoding="utf-8")
        if "Mode:  0644" not in stat:
            raise AssertionError(f"system mode check failed for {stem}")
        if "u:object_r:system_file:s0" not in xattr:
            raise AssertionError(f"SELinux label check failed for {stem}")

    e2fsck = (SYSTEM_OUT / "e2fsck.txt").read_text(encoding="utf-8")
    missing_passes = [
        str(number) for number in range(1, 6)
        if f"Pass {number}:" not in e2fsck
    ]
    if missing_passes:
        raise AssertionError("filesystem checks absent: " + ", ".join(missing_passes))
    if any(token in e2fsck.lower() for token in ("error", "corrupt", "inconsisten")):
        raise AssertionError("filesystem validation reported damage")

    system_image = SYSTEM_OUT / "system.img"
    system_sha = sha256(system_image)
    hash_record = (SYSTEM_OUT / "system.img.sha256.txt").read_text().split()[0].upper()
    if hash_record != system_sha:
        raise AssertionError("system image hash record does not match artifact")
    sparse = json.loads((SYSTEM_OUT / "sparse_analysis.txt").read_text())
    if sparse.get("sha256", "").upper() != system_sha:
        raise AssertionError("sparse analysis hash does not match artifact")
    if sparse.get("size") != system_image.stat().st_size:
        raise AssertionError("sparse analysis size does not match artifact")
    if sparse.get("has_fill_chunks") is not False:
        raise AssertionError("system image retains incompatible fill chunks")
    if sparse.get("header", {}).get("magic") != 0xED26FF3A:
        raise AssertionError("system image sparse magic is invalid")

    return {
        "apk_sha256": sha256(APK),
        "apk_size": APK.stat().st_size,
        "apk_identity": package_line,
        "native_geometry": "480x360",
        "system_img_sha256": system_sha,
        "system_img_size": system_image.stat().st_size,
        "embedded_apk": "byte-exact",
        "embedded_libraries": "byte-exact",
        "embedded_broker_sha256": sha256(SYSTEM_OUT / "broker.dump.sh"),
        "filesystem": "e2fsck passes 1-5",
        "sparse_image": "valid, no fill chunks",
    }


def main() -> None:
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    activity = (APP / "Y2BootSettingsActivity.java").read_text()
    route_property = (APP / "Y2FirmwareRouteProperty.java").read_text()
    marker = (APP / "Y2Marker.java").read_text()
    service = (APP / "RockboxService.java").read_text()
    manifest = (
        ROOT / "11_rockbox_android" / "rockbox-y1" / "android"
        / "AndroidManifest.xml"
    ).read_text()
    broker = BROKER.read_text()
    v87_broker = V87_BROKER.read_text()
    save_readiness_method = route_property.split(
        "public static boolean isBootSaveBrokerReady()", 1)[1].split(
            "private static String readProperty", 1)[0]

    check(
        "app_gate_is_current_boot_bound",
        'BOOT_SAVE_READY_PROPERTY =\n            "y2.boot_save.ready"'
            in route_property
        and "Y2BootState.currentBootId()" in route_property
        and "bootId.equals(readProperty(BOOT_SAVE_READY_PROPERTY))"
            in route_property,
        "property must equal the live Linux boot ID",
    )
    check(
        "save_disabled_until_ready",
        'saveButton.setText("Finishing startup...")' in activity
        and activity.count("saveButton.setEnabled(false)") >= 2
        and "Y2FirmwareRouteProperty.isBootSaveBrokerReady()" in activity
        and 'saveButton.setText("Save & Restart")' in activity
        and "saveButton.setEnabled(true)" in activity
        and "if (!saveBrokerReady)" in activity
        and "readinessHandler.removeCallbacks(readinessCheck)" in activity,
        "truthful disabled state, exact readiness enable, defensive click gate",
    )
    check(
        "early_settings_launch_preserved",
        "sys.boot_completed" not in activity
        and "sys.boot_completed" not in save_readiness_method,
        "save readiness does not restore the V93 settings-launch deadlock",
    )
    check(
        "broker_publishes_only_after_real_probe",
        broker.index("if ! query_request; then")
            < broker.index("if ! publish_readiness; then")
        and broker.index("if ! publish_readiness; then")
            < broker.index("save_broker=ready health=provider-query-ok")
        and 'setprop "$READINESS_PROPERTY" "$EXPECTED_BOOT_ID"' in broker
        and 'PUBLISHED_BOOT_ID=$(getprop "$READINESS_PROPERTY"' in broker,
        "probe, property write/readback, then ready log",
    )
    check(
        "v87_save_transaction_unchanged",
        normalize_v96_broker(broker) == v87_broker,
        "V96 delta is limited to build identity and ready-property publication",
    )
    syntax = subprocess.run(
        ["bash", "-n", str(BROKER)], capture_output=True, text=True)
    check("broker_shell_syntax", syntax.returncode == 0, syntax.stderr)
    behavior = broker_behavior()
    check("broker_behavior", True, behavior)
    check(
        "v96_identity",
        'android:versionCode="96"' in manifest
        and 'android:versionName="1.0-v96"' in manifest
        and 'BUILD_VERSION = "96-save-readiness"' in marker
        and "y2_rockbox_v96_save_readiness_marker.txt" in marker
        and "NativeCore:ready build=96 versionCode=96" in service,
        "distinct V96 APK and diagnostic identity",
    )

    android_build = (
        ROOT / "00_tools" / "build_rockbox_y2_v96_save_readiness_wsl.sh"
    ).read_text()
    system_build = (
        ROOT / "00_tools" / "build_y2_rockbox_v96_system.sh"
    ).read_text()
    check(
        "build_wiring",
        "build_rockbox_y2_v92_runtime_repair_wsl.sh" in android_build
        and "rockbox-android-y2-build-v96-480x360" in android_build
        and 'text.replace("v92", "v96")' in android_build
        and "build_y2_rockbox_v92_system.sh" in system_build
        and "y2_v96_boot_save_broker.sh" in system_build,
        "V95 geometry lineage plus exact V96 system broker",
    )

    binary_artifacts = validate_binary_artifacts()
    check(
        "compiled_binary_artifacts",
        True,
        binary_artifacts,
    )

    failed = [name for name, item in checks.items() if not item["passed"]]
    report = {
        "build": "y2-v96-save-readiness",
        "status": "pass" if not failed else "fail",
        "broker_sha256": sha256(BROKER),
        "binary_artifacts": binary_artifacts,
        "checks": checks,
        "failed": failed,
    }
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    (LOG_DIR / "validation.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8")
    summary = [
        f"Y2 V96 save-readiness focused validation: {report['status'].upper()}",
        f"Checks: {len(checks) - len(failed)}/{len(checks)} passed",
        f"Broker SHA-256: {report['broker_sha256']}",
        f"APK SHA-256: {binary_artifacts['apk_sha256']}",
        f"System image SHA-256: {binary_artifacts['system_img_sha256']}",
    ]
    if failed:
        summary.append("Failed: " + ", ".join(failed))
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
