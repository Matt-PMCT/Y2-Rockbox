#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-v5"
NDK_BIN="$ANDROID_NDK_PATH/toolchains/arm-linux-androideabi-4.9/prebuilt/linux-x86_64/bin"
SYSROOT="$ANDROID_NDK_PATH/platforms/android-19/arch-arm"
MONITOR="$OUT/y2_volume_hold"

P12_VERSION=v5 bash \
    "$ROOT/00_tools/build_rockbox_y2_beta2_p12_volume_longpress_v2_wsl.sh"

"$NDK_BIN/arm-linux-androideabi-gcc" \
    --sysroot="$SYSROOT" -march=armv7-a -mfloat-abi=softfp \
    -Os -fPIE -pie -Wall -Wextra -Werror \
    "$ROOT/00_tools/y2_volume_hold_monitor_v5.c" -o "$MONITOR"
"$NDK_BIN/arm-linux-androideabi-strip" "$MONITOR"
test "$(od -An -tx1 -N4 "$MONITOR" | tr -d ' \n')" = "7f454c46"
chmod 0755 "$MONITOR"
sha256sum "$MONITOR" >> "$OUT/SHA256SUMS.txt"
echo "Built P12 V5 explicit-receiver monitor: $MONITOR"
