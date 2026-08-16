#!/usr/bin/env python3
"""Offline validation for the V96 binding of the guarded Gate C writer."""

from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path
from types import SimpleNamespace


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = ROOT / "00_tools" / "run_y2_v96_guarded_writer_offline.py"
PACKAGE_VALIDATOR = ROOT / "00_tools" / "validate_y2_v96_full_package.py"
LOG_DIR = ROOT / "Progress logs" / "v96-guarded-writer-offline-validation"
REPORT_DIR = ROOT / "build-intermediates" / "y2-v96-guarded-writer"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


binding = load("y2_v96_writer_binding", BINDING_PATH)
writer = binding.writer
DEDICATED_PYTHON = (
    binding.TOOLCHAINS / "innioasis-readback-venv" / "bin" / "python"
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


class LogSignal:
    def __init__(self) -> None:
        self.values: list[str] = []

    def emit(self, value: object) -> None:
        self.values.append(str(value))


def fake_profile(is_brom: bool = True) -> SimpleNamespace:
    return SimpleNamespace(
        hwcode=0x6582,
        cpu="MT6582_MT6574_MT8382",
        flashmode="LEGACY",
        storage="emmc",
        is_brom=is_brom,
    )


def fake_mtk(cid: str | None = None, is_brom: bool = True) -> SimpleNamespace:
    cid_bytes = bytes.fromhex(cid or writer.EXPECTED_CID)
    cid_words = struct.unpack("<QQ", cid_bytes)
    emmc = SimpleNamespace(
        m_emmc_ua_size=writer.EXPECTED_USER_SIZE,
        m_emmc_boot1_size=writer.EXPECTED_BOOT_SIZE,
        m_emmc_boot2_size=writer.EXPECTED_BOOT_SIZE,
        m_emmc_cid=cid_words,
    )
    daconfig = SimpleNamespace(
        legacy_storage=SimpleNamespace(emmc=emmc),
        storage=SimpleNamespace(flashtype="emmc"),
    )
    return SimpleNamespace(
        config=SimpleNamespace(hwcode=0x6582, is_brom=is_brom),
        daloader=SimpleNamespace(flashmode=3, daconfig=daconfig),
    )


def image_files(order: tuple[str, ...]) -> list[tuple[str, Path]]:
    return [(name, Path(writer.EXPECTED_FILES[name])) for name in order]


def worker_class(
        reset_result: tuple[tuple[str, int, int], ...]
        = writer.EXPECTED_AUXILIARY_RESETS):
    class FakeWorker:
        def _do_flash(self):
            return "original-do-flash"

        def _build_write_strategy(self, profile, files):
            return SimpleNamespace(
                safe_full_flash=True,
                format_user_before_flash=False,
                format_skippable_partitions=False,
                legacy_preloader_last=True,
                force_segmented_user_writes=True,
                segmented_write_bytes=50 * 1024 * 1024,
            )

        def _scatter_runtime_reset_partitions(
                self, mtk, scatter_path, files, safe_full_flash,
                gpt_cache=None):
            return list(reset_result)

        def _flash_via_mtkclient_core(
                self, extract_dir, scatter_file, scatter_platform=""):
            self.fake_core_called = True
            return "fake-direct-core"

    writer.install_runtime_guards(FakeWorker)
    return FakeWorker


def configured_worker(
        cls, package_path: Path | None = None, cid: str | None = None,
        is_brom: bool = True):
    instance = cls()
    instance.package_path = str(package_path or binding.V96_PACKAGE)
    instance.log_message = LogSignal()
    instance._active_mtk = fake_mtk(cid=cid, is_brom=is_brom)
    instance._scatter_region_map = {"preloader": "EMMC_BOOT_1"}
    instance._scatter_user_addr_map = {
        name: (start, 1)
        for name, start in writer.EXPECTED_USER_STARTS.items()
    }
    return instance


def expect_guard(callable_object, contains: str) -> str:
    try:
        callable_object()
    except writer.GateCGuardError as exc:
        message = str(exc)
        if contains not in message:
            raise AssertionError(
                f"guard error did not contain {contains!r}: {message}")
        return message
    raise AssertionError(f"expected GateCGuardError containing {contains!r}")


def simulate_positive_contract() -> dict[str, object]:
    cls = worker_class()
    instance = configured_worker(cls)
    assert instance._do_flash() == "original-do-flash"
    strategy = instance._build_write_strategy(
        fake_profile(), image_files(writer.EXPECTED_SCATTER_ORDER))
    assert strategy.safe_full_flash is True

    with tempfile.TemporaryDirectory(prefix="y2-v96-writer-positive-") as raw:
        extract_dir = Path(raw)
        with zipfile.ZipFile(binding.V96_PACKAGE) as archive:
            archive.extractall(extract_dir)
        scatter = extract_dir / "MT6582_Android_scatter.txt"
        resets = instance._scatter_runtime_reset_partitions(
            instance._active_mtk,
            scatter,
            image_files(writer.EXPECTED_FINAL_ORDER),
            True,
            {},
        )
        assert resets == []
        result = instance._flash_via_mtkclient(extract_dir, scatter, "MT6582")
        assert result == "fake-direct-core"
        assert instance.fake_core_called is True

    return {
        "write_order": list(writer.EXPECTED_FINAL_ORDER),
        "write_count": len(writer.EXPECTED_FINAL_ORDER),
        "original_auxiliary_resets": [list(item) for item in writer.EXPECTED_AUXILIARY_RESETS],
        "guarded_auxiliary_resets": [],
        "whole_user_erase": False,
        "direct_core_called": True,
        "real_writer_called": False,
        "logs": instance.log_message.values,
    }


def negative_contracts() -> dict[str, str]:
    results: dict[str, str] = {}

    original_hash = writer.LOCKED_PACKAGE_SHA256
    try:
        writer.LOCKED_PACKAGE_SHA256 = "0" * 64
        results["wrong_package_hash"] = expect_guard(
            writer.validate_locked_package, "hash mismatch")
    finally:
        writer.LOCKED_PACKAGE_SHA256 = original_hash

    cls = worker_class()
    wrong_path = configured_worker(cls, package_path=ROOT / "wrong-package.zip")
    results["wrong_package_path"] = expect_guard(
        wrong_path._do_flash, "package path changed")

    cls = worker_class()
    unarmed = configured_worker(cls)
    results["unarmed_strategy"] = expect_guard(
        lambda: unarmed._build_write_strategy(
            fake_profile(), image_files(writer.EXPECTED_SCATTER_ORDER)),
        "guard was not armed",
    )

    cls = worker_class()
    wrong_order = configured_worker(cls)
    wrong_order._do_flash()
    results["wrong_order"] = expect_guard(
        lambda: wrong_order._build_write_strategy(
            fake_profile(), image_files(tuple(reversed(writer.EXPECTED_SCATTER_ORDER)))),
        "parsed write order changed",
    )

    cls = worker_class()
    wrong_cid = configured_worker(cls, cid="00" * 16)
    wrong_cid._do_flash()
    results["wrong_cid"] = expect_guard(
        lambda: wrong_cid._build_write_strategy(
            fake_profile(), image_files(writer.EXPECTED_SCATTER_ORDER)),
        "identity mismatch",
    )

    drifted_resets = writer.EXPECTED_AUXILIARY_RESETS[:-1]
    cls = worker_class(reset_result=drifted_resets)
    reset_drift = configured_worker(cls)
    reset_drift._do_flash()
    reset_drift._build_write_strategy(
        fake_profile(), image_files(writer.EXPECTED_SCATTER_ORDER))
    with tempfile.TemporaryDirectory(prefix="y2-v96-writer-reset-") as raw:
        extract_dir = Path(raw)
        with zipfile.ZipFile(binding.V96_PACKAGE) as archive:
            archive.extract("MT6582_Android_scatter.txt", extract_dir)
        scatter = extract_dir / "MT6582_Android_scatter.txt"
        results["reset_set_drift"] = expect_guard(
            lambda: reset_drift._scatter_runtime_reset_partitions(
                reset_drift._active_mtk,
                scatter,
                image_files(writer.EXPECTED_FINAL_ORDER),
                True,
                {},
            ),
            "original reset set changed",
        )

    cls = worker_class()
    tampered = configured_worker(cls)
    tampered._do_flash()
    with tempfile.TemporaryDirectory(prefix="y2-v96-writer-tamper-") as raw:
        extract_dir = Path(raw)
        with zipfile.ZipFile(binding.V96_PACKAGE) as archive:
            for name in set(writer.EXPECTED_FILES.values()) | {
                    "MT6582_Android_scatter.txt"}:
                archive.extract(name, extract_dir)
        mbr = extract_dir / "MBR"
        payload = bytearray(mbr.read_bytes())
        payload[0] ^= 0xFF
        mbr.write_bytes(payload)
        results["extracted_payload_tamper"] = expect_guard(
            lambda: tampered._flash_via_mtkclient(
                extract_dir,
                extract_dir / "MT6582_Android_scatter.txt",
                "MT6582",
            ),
            "hash mismatch",
        )

    return results


def main() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    checks: dict[str, dict[str, object]] = {}

    def check(name: str, passed: bool, detail: object) -> None:
        checks[name] = {"passed": bool(passed), "detail": detail}

    package_gate = subprocess.run(
        ["python3", str(PACKAGE_VALIDATOR)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    check(
        "v96_package_gate",
        package_gate.returncode == 0 and '"passed": 12' in package_gate.stdout,
        package_gate.stdout.strip(),
    )

    manifest = json.loads(binding.V96_MANIFEST.read_text(encoding="utf-8"))
    with zipfile.ZipFile(binding.V96_PACKAGE) as archive:
        members = [
            {
                "name": info.filename,
                "size": info.file_size,
                "sha256": hashlib.sha256(archive.read(info)).hexdigest(),
            }
            for info in archive.infolist()
        ]
    check(
        "exact_v96_package_binding",
        sha256(binding.V88_WRITER) == binding.V88_WRITER_SHA256
        and sha256(binding.V96_PACKAGE) == binding.V96_PACKAGE_SHA256
        and sha256(binding.V96_MANIFEST) == binding.V96_MANIFEST_SHA256
        and manifest == {
            "output": {
                "sha256": binding.V96_PACKAGE_SHA256,
                "member_count": len(members),
            },
            "members": members,
        },
        {
            "source_writer_sha256": sha256(binding.V88_WRITER),
            "package_sha256": sha256(binding.V96_PACKAGE),
            "manifest_sha256": sha256(binding.V96_MANIFEST),
            "members": len(members),
        },
    )

    source = BINDING_PATH.read_text(encoding="utf-8")
    check(
        "execution_is_not_enabled",
        "--execute" not in source
        and "run_execute" not in source
        and '"execution_enabled": False' in source
        and "--offline" in source,
        "offline-only CLI; no launcher and no execution branch",
    )

    offline_runs = [
        subprocess.run(
            [str(DEDICATED_PYTHON), "-B", str(BINDING_PATH), "--offline"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        for _ in range(2)
    ]
    offline_plans = [
        json.loads(result.stdout) if result.returncode == 0 else {}
        for result in offline_runs
    ]
    plan = offline_plans[0]
    check(
        "repeated_signed_offline_preflight",
        all(result.returncode == 0 for result in offline_runs)
        and offline_runs[0].stdout == offline_runs[1].stdout
        and plan.get("package_sha256") == binding.V96_PACKAGE_SHA256
        and plan.get("execution_enabled") is False
        and plan.get("device_accessed") is False
        and plan.get("signed_app_verified") is True
        and plan.get("write_count") == 12
        and plan.get("auxiliary_resets") == 0
        and plan.get("protected_range_overlaps") == 0,
        {
            "identical": offline_runs[0].stdout == offline_runs[1].stdout,
            "normalized_sha256": hashlib.sha256(
                offline_runs[0].stdout.encode("utf-8")).hexdigest(),
            "signed_app_verified": plan.get("signed_app_verified"),
        },
    )

    rejected_execute = subprocess.run(
        [str(DEDICATED_PYTHON), "-B", str(BINDING_PATH), "--execute"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    check(
        "execute_argument_rejected",
        rejected_execute.returncode != 0
        and (
            "unrecognized arguments: --execute" in rejected_execute.stderr
            or "the following arguments are required: --offline"
            in rejected_execute.stderr
        ),
        rejected_execute.stderr.strip().splitlines()[-1],
    )

    guard_source = inspect.getsource(writer.install_runtime_guards)
    check(
        "single_process_guard_logic_unchanged",
        "return self._flash_via_mtkclient_core(" in guard_source
        and "return []" in guard_source
        and "EXPECTED_AUXILIARY_RESETS" in guard_source
        and "EXPECTED_CID" in guard_source
        and sha256(binding.V88_WRITER) == binding.V88_WRITER_SHA256,
        "exact proven V88 writer source reused by hash",
    )

    positive = simulate_positive_contract()
    check(
        "positive_strategy_and_reset_simulation",
        positive["write_count"] == 12
        and positive["guarded_auxiliary_resets"] == []
        and positive["whole_user_erase"] is False
        and positive["direct_core_called"] is True
        and positive["real_writer_called"] is False,
        positive,
    )

    negative = negative_contracts()
    check(
        "fail_closed_negative_simulations",
        set(negative) == {
            "wrong_package_hash",
            "wrong_package_path",
            "unarmed_strategy",
            "wrong_order",
            "wrong_cid",
            "reset_set_drift",
            "extracted_payload_tamper",
        },
        negative,
    )

    usb_absent = not writer.mtk_usb_present()
    check(
        "device_and_writer_absent",
        usb_absent,
        {
            "mediatek_usb_present": not usb_absent,
            "writer_invoked": False,
            "updater_invoked": False,
        },
    )

    syntax = subprocess.run(
        [
            "python3", "-m", "py_compile",
            str(BINDING_PATH), str(Path(__file__)),
        ],
        capture_output=True,
        text=True,
    )
    check("binding_tools_parse", syntax.returncode == 0, syntax.stderr)

    passed = sum(item["passed"] for item in checks.values())
    total = len(checks)
    report = {
        "binding": "y2-v96-save-readiness",
        "status": "offline-pass-explicit-physical-approval-required"
        if passed == total else "fail",
        "passed": passed,
        "total": total,
        "execution_enabled": False,
        "device_accessed": False,
        "package_sha256": binding.V96_PACKAGE_SHA256,
        "source_writer_sha256": binding.V88_WRITER_SHA256,
        "binding_sha256": sha256(BINDING_PATH),
        "manifest_sha256": binding.V96_MANIFEST_SHA256,
        "offline_plan": plan,
        "checks": checks,
    }
    report_text = json.dumps(report, indent=2) + "\n"
    (REPORT_DIR / "offline-preflight.json").write_text(
        report_text, encoding="utf-8")
    (LOG_DIR / "validation.json").write_text(report_text, encoding="utf-8")
    summary = [
        "# V96 Guarded-Writer Offline Validation",
        "",
        f"Result: **{passed}/{total} checks passed**",
        f"Status: `{report['status']}`",
        f"Package SHA-256: `{binding.V96_PACKAGE_SHA256.upper()}`",
        f"Binding SHA-256: `{report['binding_sha256'].upper()}`",
        "Execution enabled: `false`",
        "Device accessed: `false`",
        "",
    ]
    for name, item in checks.items():
        mark = "x" if item["passed"] else " "
        summary.append(f"- [{mark}] `{name}`: {item['detail']}")
    (LOG_DIR / "validation-summary.txt").write_text(
        "\n".join(summary) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "passed": passed,
        "total": total,
        "execution_enabled": False,
        "device_accessed": False,
        "binding_sha256": report["binding_sha256"],
        "report": str(REPORT_DIR / "offline-preflight.json"),
    }, indent=2))
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
