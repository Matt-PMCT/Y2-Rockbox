#!/bin/zsh
set -euo pipefail

SCRIPT_DIR="${0:A:h}"
PROJECT_ROOT="${SCRIPT_DIR:h}"
WORKSPACE_ROOT="${PROJECT_ROOT:h:h}"
PYTHON="$WORKSPACE_ROOT/y2-rbox-toolchains/innioasis-readback-venv/bin/python"
SCRIPT="$SCRIPT_DIR/run_y2_beta_v25_mac_class_a_guarded_flash.py"
PACKAGE="$PROJECT_ROOT/build-intermediates/beta-v2.5-class-a-candidate-rc5/Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip"
RAW="$PROJECT_ROOT/build-intermediates/beta-v2.5-stock-3.2.0-baseline-v2/system/system.raw.img"
MANIFEST="$PROJECT_ROOT/config/y2-beta-v2.5-mac-class-a-rc5-writer-manifest.json"
EXPECTED_SCRIPT_SHA256="1ad4885a1ee08759830b674f0900721d92ec4c21492a5e412d112dbbc9cb0b00"
EXPECTED_PACKAGE_SHA256="7711d46a9ae259bf2d3960fdaabeb2c4e69fb7f450594391969028f3f9de3cf8"
EXPECTED_RAW_SHA256="bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1"
EXPECTED_MANIFEST_SHA256="ebb8537697ed790e573a93c5e3d70d0227d1824164fc919d223fab4402b901b6"
APPROVAL_TOKEN="Y2-BETA-V2.5-MAC-CLASS-A-7711D46A"

export PYTHONDONTWRITEBYTECODE=1

[[ -x "$PYTHON" ]] || { print -u2 "Missing dedicated Python environment: $PYTHON"; exit 1; }
for required in "$SCRIPT" "$PACKAGE" "$RAW" "$MANIFEST"; do
  [[ -f "$required" ]] || { print -u2 "Missing locked input: $required"; exit 1; }
done

verify_hash() {
  local target_file="$1"
  local expected="$2"
  local actual
  actual="$(/usr/bin/shasum -a 256 "$target_file" | /usr/bin/awk '{print $1}')"
  [[ "$actual" == "$expected" ]] || {
    print -u2 "Hash mismatch: $target_file"
    print -u2 "Expected: $expected"
    print -u2 "Actual:   $actual"
    exit 1
  }
}

verify_hash "$SCRIPT" "$EXPECTED_SCRIPT_SHA256"
verify_hash "$PACKAGE" "$EXPECTED_PACKAGE_SHA256"
verify_hash "$RAW" "$EXPECTED_RAW_SHA256"
verify_hash "$MANIFEST" "$EXPECTED_MANIFEST_SHA256"

if pgrep -f 'InnioasisUpdater|SP.?Flash|flash_tool|run_y2_.*guarded_flash' >/dev/null; then
  print -u2 "Another updater or guarded writer is already running. Close it first."
  exit 1
fi
if /usr/sbin/ioreg -p IOUSB -l -w 0 | grep -Eiq 'mediatek|mt65|0x0e8d'; then
  print -u2 "A MediaTek USB device is already attached. Disconnect it first."
  exit 1
fi

"$PYTHON" -B "$SCRIPT" --offline

print
print "BETA V2.5 MAC CLASS A OFFLINE PREFLIGHT PASSED."
print "Exactly five partitions: UBOOT, BOOTIMG, RECOVERY, LOGO, ANDROID."
print "No preloader, MBR/EBR, cache, userdata, auxiliary cleanup, format, or retry."
print "All five targets receive a complete post-write readback."
print "Package SHA-256: $EXPECTED_PACKAGE_SHA256"
read "answer?Arm this exact five-partition writer? [Y/N] "
case "${answer:l}" in
  y|yes) ;;
  *) print "Stopped without device access."; exit 0 ;;
esac

read "phrase?Type FLASH BETA V2.5 MAC to confirm: "
if [[ "$phrase" != "FLASH BETA V2.5 MAC" ]]; then
  print "Confirmation did not match. Stopped without device access."
  exit 0
fi

"$PYTHON" -B "$SCRIPT" --execute --approval-token "$APPROVAL_TOKEN"
print
print "Beta V2.5 Mac Class A flash and full readback completed successfully."
read "?Press Return to close..."
