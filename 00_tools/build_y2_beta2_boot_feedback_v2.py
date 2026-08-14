#!/usr/bin/env python3
"""Build the offline-only Beta 2 boot-feedback v2 focused test package."""

from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import shutil
import struct
import subprocess
import tempfile
import zipfile
import zlib
from pathlib import Path

try:
    from PIL import Image
except ImportError as exc:
    raise SystemExit(
        "Pillow is required. Run this builder from a task-specific venv with "
        "`python -m pip install pillow`."
    ) from exc


ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build-intermediates"
BASE = WORK / "y2-v99-runtime-completion-innioasis-full.zip"
BASE_SHA256 = "259CFE66B178B90C405BF2408C4CEC92A90BDE8C6014E66E39139E27BE59EB81"
V99_RAW_SYSTEM = (
    WORK / "y2-rockbox-system-prototype-v99-runtime-completion" / "system.raw.img"
)
ASM_SOURCE = ROOT / "00_tools" / "y2_beta2_boot_v2_lk_patch.S"
IMAGE_WORK = WORK / "beta2-01-boot-feedback-v2-images"
OUT = WORK / "beta2-01-boot-feedback-v2-focused-test.zip"
OUT_SHA = WORK / "beta2-01-boot-feedback-v2-focused-test.zip.sha256.txt"
REPORT = WORK / "beta2-01-boot-feedback-v2-validation.json"
ZIP_TIMESTAMP = (2026, 8, 13, 22, 0, 0)
CPIO_MTIME = 1786608000

LK_SHA256 = "C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45"
LK_PATCH_OFFSET = 0x0836
LK_PATCH_END = 0x087C
LK_ROUTE_OFFSET = 0x1672
LK_ROUTE_END = 0x16A2
LK_PATCH_PREIMAGE = bytes.fromhex(
    "204608f0acfa0146564878441bf087f8002008f0a4fa044610f0cfff"
    "fff725fe204608f09cfa01464f4878441bf077f8484608f094fa0146"
    "4c48784403b0bde8f04f1bf06cb8"
)
LK_PATCH_EXPECTED = bytes.fromhex(
    "40f2445005210722052306f0f4ff40f24250012101220f2306f0edff"
    "10f0cdfffff723fe3c2008f0a6fa40f24250002101220f2306f0dfff"
    "03b0bde8f08f00bf00bf00bf00bf"
)

BOOTANIMATION_SHA256 = (
    "364BD717DFAA719CD0B00F57B97AB084D60123DEFD1931B3F41D5652FD3E1214"
)
WIDTH = 480
HEIGHT = 360
MTK_LOGO_MAGIC = 0x58881688
MTK_HEADER_SIZE = 0x200
ANDROID_EARLY_HAPTIC = r'''# Earliest safe haptic available after kernel/init has exposed the vibrator.
if [ -w /sys/class/timed_output/vibrator/enable ]; then
    echo 45 > /sys/class/timed_output/vibrator/enable
fi
'''.encode("ascii")


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v99 = load(
    "beta2_boot_v2_v99_base",
    ROOT / "00_tools" / "build_y2_v99_runtime_completion_full.py",
)
PATCHER = v99.PATCHER
ROUTE_SCRIPT = v99.ROUTE_SCRIPT


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def deterministic_zip(path: Path, members: dict[str, bytes]) -> None:
    if path.exists():
        path.unlink()
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            info = zipfile.ZipInfo(name, ZIP_TIMESTAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, members[name])
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("Focused-test ZIP failed CRC validation")


def tool(name: str, fallback: Path | None = None) -> str:
    found = shutil.which(name)
    if found:
        return found
    if fallback and fallback.is_file():
        return str(fallback)
    raise FileNotFoundError(f"Required tool not found: {name}")


def assemble_lk_patch() -> bytes:
    clang = tool("clang", Path("/usr/bin/clang"))
    objcopy = tool(
        "llvm-objcopy",
        Path("/opt/homebrew/opt/llvm/bin/llvm-objcopy"),
    )
    with tempfile.TemporaryDirectory(prefix="y2-beta2-boot-v2-asm-") as tmp:
        temp = Path(tmp)
        obj = temp / "patch.o"
        section = temp / "patch-section.bin"
        subprocess.run(
            [clang, "--target=armv7-none-eabi", "-mthumb", "-c",
             str(ASM_SOURCE), "-o", str(obj)],
            check=True,
        )
        subprocess.run(
            [objcopy, "-O", "binary", "--only-section=.text.boot_feedback_v2",
             str(obj), str(section)],
            check=True,
        )
        data = section.read_bytes()
    patch = data[LK_PATCH_OFFSET:]
    if patch != LK_PATCH_EXPECTED:
        raise RuntimeError(
            "Assembled LK patch drifted: "
            f"expected {LK_PATCH_EXPECTED.hex()}, got {patch.hex()}"
        )
    return patch


def patch_lk(data: bytes) -> tuple[bytes, dict[str, object]]:
    if sha256_bytes(data) != LK_SHA256:
        raise RuntimeError("V99/V88 LK preimage SHA-256 drifted")
    if data[LK_PATCH_OFFSET:LK_PATCH_END] != LK_PATCH_PREIMAGE:
        raise RuntimeError("LK platform-init patch preimage drifted")
    route_preimage = data[LK_ROUTE_OFFSET:LK_ROUTE_END]
    patch = assemble_lk_patch()
    output = bytearray(data)
    output[LK_PATCH_OFFSET:LK_PATCH_END] = patch
    output = bytes(output)
    differences = [index for index, pair in enumerate(zip(data, output))
                   if pair[0] != pair[1]]
    if not differences or min(differences) < LK_PATCH_OFFSET \
            or max(differences) >= LK_PATCH_END:
        raise RuntimeError("LK changes escaped the fixed platform-init range")
    if len(output) != len(data):
        raise RuntimeError("LK size changed")
    if output[LK_ROUTE_OFFSET:LK_ROUTE_END] != route_preimage:
        raise RuntimeError("Accepted V88 button-route patch changed")
    return output, {
        "preimage_sha256": sha256_bytes(data),
        "patched_sha256": sha256_bytes(output),
        "patch_offset": f"0x{LK_PATCH_OFFSET:04X}",
        "patch_end_exclusive": f"0x{LK_PATCH_END:04X}",
        "patch_bytes": len(patch),
        "changed_byte_count": len(differences),
        "file_size_unchanged": True,
        "button_route_range_preserved": (
            f"0x{LK_ROUTE_OFFSET:04X}..0x{LK_ROUTE_END - 1:04X}"
        ),
        "pmic_voltage": "DIGLDO_CON40 0x0544 value=5 mask=7 shift=5 (2.8 V)",
        "pmic_enable": "DIGLDO_CON39 0x0542 value=1/0 mask=1 shift=15",
        "pulse_ms": 60,
    }


def patch_boot_images(members: dict[str, bytes]) -> dict[str, object]:
    if IMAGE_WORK.resolve().parent != WORK.resolve():
        raise RuntimeError(f"Unsafe image work path: {IMAGE_WORK}")
    if IMAGE_WORK.exists():
        shutil.rmtree(IMAGE_WORK)
    IMAGE_WORK.mkdir(parents=True)
    PATCHER.OUT = IMAGE_WORK
    PATCHER.CPIO_MTIME = CPIO_MTIME
    reports: dict[str, object] = {}
    for name in ("boot.img", "recovery.img"):
        path = IMAGE_WORK / name
        path.write_bytes(members[name])
        entries, *_ = PATCHER.ramdisk(path.read_bytes())
        source = {entry["name"]: entry["data"] for entry in entries}
        route = source[ROUTE_SCRIPT]
        if route.count(ANDROID_EARLY_HAPTIC) != 1:
            raise RuntimeError(f"{name} V99 Android early-haptic preimage drifted")
        route = route.replace(ANDROID_EARLY_HAPTIC, b"", 1)
        reports[name] = PATCHER.patch_image(name, {ROUTE_SCRIPT: route})
        members[name] = path.read_bytes()
    return reports


def extract_bootanimation() -> bytes:
    debugfs = tool(
        "debugfs",
        Path("/opt/homebrew/opt/e2fsprogs/sbin/debugfs"),
    )
    with tempfile.TemporaryDirectory(prefix="y2-beta2-boot-v2-branding-") as tmp:
        output = Path(tmp) / "bootanimation.zip"
        subprocess.run(
            [debugfs, "-R", f"dump /media/bootanimation.zip {output}",
             str(V99_RAW_SYSTEM)],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        data = output.read_bytes()
    if sha256_bytes(data) != BOOTANIMATION_SHA256:
        raise RuntimeError("V99 bootanimation preimage drifted")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V99 bootanimation failed CRC")
    return data


def unpack_logo(data: bytes) -> tuple[bytes, list[bytes]]:
    magic, outer_size = struct.unpack_from("<II", data, 0)
    if magic != MTK_LOGO_MAGIC or outer_size != len(data) - MTK_HEADER_SIZE:
        raise RuntimeError("Unexpected MTK logo outer header")
    count, pack_size = struct.unpack_from("<II", data, MTK_HEADER_SIZE)
    if count != 39 or pack_size != outer_size:
        raise RuntimeError("Unexpected MTK logo pack header")
    offsets = list(struct.unpack_from(
        f"<{count}I", data, MTK_HEADER_SIZE + 8))
    if offsets[0] != 8 + count * 4 or offsets != sorted(offsets):
        raise RuntimeError("Invalid MTK logo offsets")
    pack = data[MTK_HEADER_SIZE:MTK_HEADER_SIZE + pack_size]
    limits = offsets[1:] + [pack_size]
    images = [zlib.decompress(pack[start:end])
              for start, end in zip(offsets, limits)]
    return data[:MTK_HEADER_SIZE], images


def rgb565_bytes(frame: Image.Image) -> bytes:
    if frame.size != (WIDTH, HEIGHT):
        raise RuntimeError(f"Unexpected first-frame geometry: {frame.size}")
    pixels = frame.convert("RGB").tobytes()
    output = bytearray(WIDTH * HEIGHT * 2)
    write = 0
    for read in range(0, len(pixels), 3):
        red, green, blue = pixels[read:read + 3]
        value = ((red >> 3) << 11) | ((green >> 2) << 5) | (blue >> 3)
        output[write] = value & 0xFF
        output[write + 1] = value >> 8
        write += 2
    return bytes(output)


def build_logo(base: bytes, bootanimation: bytes) -> tuple[bytes, dict[str, object]]:
    with zipfile.ZipFile(io.BytesIO(bootanimation)) as archive:
        frame_jpeg = archive.read("part0/SPYCE_00000.jpg")
    with Image.open(io.BytesIO(frame_jpeg)) as image:
        replacement = rgb565_bytes(image)
    prefix, images = unpack_logo(base)
    original = list(images)
    images[0] = replacement
    images[38] = replacement
    compressed = [zlib.compress(image, 9) for image in images]
    header_size = 8 + len(compressed) * 4
    offsets: list[int] = []
    cursor = header_size
    for blob in compressed:
        offsets.append(cursor)
        cursor += len(blob)
    pack = (struct.pack("<II", len(compressed), cursor)
            + struct.pack(f"<{len(offsets)}I", *offsets)
            + b"".join(compressed))
    final_prefix = bytearray(prefix)
    struct.pack_into("<II", final_prefix, 0, MTK_LOGO_MAGIC, len(pack))
    output = bytes(final_prefix) + pack
    _, verified = unpack_logo(output)
    if verified[0] != replacement or verified[38] != replacement:
        raise RuntimeError("SPYCE first-frame logo did not round-trip")
    if any(verified[index] != original[index] for index in range(1, 38)):
        raise RuntimeError("Charging/error logo slots changed")
    return output, {
        "source_bootanimation_sha256": sha256_bytes(bootanimation),
        "source_frame": "part0/SPYCE_00000.jpg",
        "source_frame_jpeg_sha256": sha256_bytes(frame_jpeg),
        "decoded_rgb565_sha256": sha256_bytes(replacement),
        "replaced_slots": [0, 38],
        "preserved_slots": "1..37 byte-exact after decompression",
        "base_logo_sha256": sha256_bytes(base),
        "patched_logo_sha256": sha256_bytes(output),
    }


def main() -> None:
    for path, label in (
        (BASE, "physically tested V99 package"),
        (V99_RAW_SYSTEM, "V99 raw system image"),
        (ASM_SOURCE, "auditable LK patch source"),
    ):
        if not path.is_file():
            raise RuntimeError(f"Missing {label}: {path}")
    if sha256(BASE) != BASE_SHA256:
        raise RuntimeError("V99 package SHA-256 drifted")

    with zipfile.ZipFile(BASE) as archive:
        if archive.testzip() is not None:
            raise RuntimeError("V99 package failed CRC")
        names = [name for name in archive.namelist()
                 if name not in {"V99-READ-ME-FIRST.txt",
                                 "y2-v99-runtime-completion-innioasis-full.json"}]
        members = {name: archive.read(name) for name in names}
    base_hashes = {name: sha256_bytes(data) for name, data in members.items()}

    boot_reports = patch_boot_images(members)
    members["lk.bin"], lk_report = patch_lk(members["lk.bin"])
    animation = extract_bootanimation()
    members["logo.bin"], logo_report = build_logo(members["logo.bin"], animation)

    changed = [name for name in names
               if sha256_bytes(members[name]) != base_hashes[name]]
    if changed != ["boot.img", "lk.bin", "logo.bin", "recovery.img"]:
        raise RuntimeError(f"Unexpected delta from V99: {changed}")
    manifest = {
        "package": "beta2-01-boot-feedback-v2-focused-test",
        "branch": "beta2/01-boot-feedback-presentation",
        "issue": "Beta 2 checklist issue 01",
        "iteration": "v2",
        "status": "offline focused-test candidate; not a Beta 2 release",
        "base": {
            "package": BASE.name,
            "sha256": BASE_SHA256,
            "physical_result": "v1 failed coordinated first-feedback gate",
        },
        "changes": [
            "restore decoded SPYCE animation frame 0 to MTK logo slots 0 and 38",
            "begin a bounded 60 ms LK haptic immediately before backlight enable",
            "remove V99's obsolete Android-init first haptic",
            "preserve destination-ready haptic behavior",
        ],
        "lk_patch": lk_report,
        "logo_patch": logo_report,
        "boot_image_patches": boot_reports,
        "changed_from_v99": changed,
        "preserved": [
            "preloader",
            "V88 Volume-Up/Volume-Down/both-volume route patch",
            "boot and recovery kernels",
            "system image and Android boot animation",
            "charging/error logo slots 1 through 37",
            "partition layout and guarded-writer policy",
        ],
        "known_scope_limit": (
            "LK presents the exact first Android animation frame immediately, "
            "but motion cannot continue while control transfers through the kernel; "
            "physical v2 testing must measure that static handoff interval."
        ),
        "release_policy": (
            "This is an internal focused-test artifact. Beta 2 remains blocked "
            "until every pending checklist item passes."
        ),
        "image_sha256": {
            name: sha256_bytes(data) for name, data in sorted(members.items())
            if name != "MT6582_Android_scatter.txt"
        },
        "device_action": "none",
    }
    members["BETA2-01-BOOT-V2-READ-ME-FIRST.txt"] = (
        "BETA 2 ISSUE 01 - BOOT FEEDBACK V2 FOCUSED TEST\n\n"
        "INTERNAL PHYSICAL-TEST ARTIFACT. THIS IS NOT A BETA 2 RELEASE.\n"
        "USE ONLY WITH THE VALIDATED GUARDED SINGLE-PROCESS WRITER.\n\n"
        "This candidate restores SPYCE frame 0 before the LK backlight event, "
        "adds a 60 ms LK haptic at that event, and removes V99's obsolete "
        "Android-init first haptic. All checklist items remain release-blocking.\n"
    ).encode("utf-8")
    manifest_name = "beta2-01-boot-feedback-v2-focused-test.json"
    members[manifest_name] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")

    deterministic_zip(OUT, members)
    manifest["package_sha256"] = sha256(OUT)
    manifest["package_bytes"] = OUT.stat().st_size
    REPORT.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    OUT_SHA.write_text(f"{sha256(OUT)} *{OUT.name}\n", encoding="ascii")
    print(json.dumps({
        "zip": str(OUT),
        "bytes": OUT.stat().st_size,
        "sha256": sha256(OUT),
        "changed_from_v99": changed,
        "lk_patch_range": "0x0836..0x087B",
        "device_action": "none",
    }, indent=2))


if __name__ == "__main__":
    main()
