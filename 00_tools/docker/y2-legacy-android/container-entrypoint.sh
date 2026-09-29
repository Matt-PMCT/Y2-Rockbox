#!/usr/bin/env bash
set -euo pipefail

ROOT="${Y2_PROJECT_ROOT:-/workspace/y2-rbox}"
WORK_ROOT="$HOME/work/y2-rockbox"
SRC_COPY="$WORK_ROOT/11_rockbox_android/rockbox-y1"
BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v29"
V95_BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v95-480x360"
V96_BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v96-480x360"
V97_BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v97-480x360"
V98_BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v98-480x360"
V99_BUILD_DIR="$WORK_ROOT/12_build_outputs/rockbox-android-y2-build-v99-480x360"
SIGNING_KEY="$ROOT/local-inputs/toolchains/y2-android-debug.keystore"
SIGNING_KEY_SHA256="94da319b65c2514e84daaa6315eef0fac8eaec33ed8ee4d4d330d0ff09f4d232"

prepare_build_tree() {
    mkdir -p "$WORK_ROOT/11_rockbox_android" "$BUILD_DIR" \
        "$HOME/.android" "$HOME/android"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    install -m 0600 "$SIGNING_KEY" "$HOME/.android/debug.keystore"
    ln -sfn "$ANDROID_SDK_PATH" "$HOME/android/android-sdk"
    ln -sfn "$ANDROID_NDK_PATH" "$HOME/android/android-ndk-r10e"
    if ! test -f "$BUILD_DIR/Makefile"; then
        rsync -a --delete --exclude '.git/' \
            "$ROOT/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
        find "$SRC_COPY" -type f \
            \( -name '*.sh' -o -name configure -o -name '*.mk' \
               -o -name '*.make' -o -name '*.pl' -o -name '*.pm' \) \
            -print0 | xargs -0 dos2unix -q || true
        sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \
            "$SRC_COPY/tools/configure"
        (
            cd "$BUILD_DIR"
            printf '201\n800\n480\n' | "$SRC_COPY/tools/configure"
        )
    fi

}

prepare_v95_build_tree() {
    mkdir -p "$WORK_ROOT/11_rockbox_android" "$V95_BUILD_DIR" \
        "$HOME/.android" "$HOME/android"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    install -m 0600 "$SIGNING_KEY" "$HOME/.android/debug.keystore"
    ln -sfn "$ANDROID_SDK_PATH" "$HOME/android/android-sdk"
    ln -sfn "$ANDROID_NDK_PATH" "$HOME/android/android-ndk-r10e"
    if ! test -f "$V95_BUILD_DIR/Makefile"; then
        rsync -a --delete --exclude '.git/' \
            "$ROOT/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
        find "$SRC_COPY" -type f \
            \( -name '*.sh' -o -name configure -o -name '*.mk' \
               -o -name '*.make' -o -name '*.pl' -o -name '*.pm' \) \
            -print0 | xargs -0 dos2unix -q || true
        sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \
            "$SRC_COPY/tools/configure"
        (
            cd "$V95_BUILD_DIR"
            printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"
        )
    fi
    grep -Eq '^#define LCD_WIDTH[[:space:]]+480$' \
        "$V95_BUILD_DIR/autoconf.h"
    grep -Eq '^#define LCD_HEIGHT[[:space:]]+360$' \
        "$V95_BUILD_DIR/autoconf.h"
}

prepare_v96_build_tree() {
    mkdir -p "$WORK_ROOT/11_rockbox_android" "$V96_BUILD_DIR" \
        "$HOME/.android" "$HOME/android"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    install -m 0600 "$SIGNING_KEY" "$HOME/.android/debug.keystore"
    ln -sfn "$ANDROID_SDK_PATH" "$HOME/android/android-sdk"
    ln -sfn "$ANDROID_NDK_PATH" "$HOME/android/android-ndk-r10e"
    if ! test -f "$V96_BUILD_DIR/Makefile"; then
        rsync -a --delete --exclude '.git/' \
            "$ROOT/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
        find "$SRC_COPY" -type f \
            \( -name '*.sh' -o -name configure -o -name '*.mk' \
               -o -name '*.make' -o -name '*.pl' -o -name '*.pm' \) \
            -print0 | xargs -0 dos2unix -q || true
        sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \
            "$SRC_COPY/tools/configure"
        (
            cd "$V96_BUILD_DIR"
            printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"
        )
    fi
    grep -Eq '^#define LCD_WIDTH[[:space:]]+480$' \
        "$V96_BUILD_DIR/autoconf.h"
    grep -Eq '^#define LCD_HEIGHT[[:space:]]+360$' \
        "$V96_BUILD_DIR/autoconf.h"
}

prepare_v97_build_tree() {
    mkdir -p "$WORK_ROOT/11_rockbox_android" "$V97_BUILD_DIR" \
        "$HOME/.android" "$HOME/android"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    install -m 0600 "$SIGNING_KEY" "$HOME/.android/debug.keystore"
    ln -sfn "$ANDROID_SDK_PATH" "$HOME/android/android-sdk"
    ln -sfn "$ANDROID_NDK_PATH" "$HOME/android/android-ndk-r10e"
    if ! test -f "$V97_BUILD_DIR/Makefile"; then
        rsync -a --delete --exclude '.git/' \
            "$ROOT/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
        find "$SRC_COPY" -type f \
            \( -name '*.sh' -o -name configure -o -name '*.mk' \
               -o -name '*.make' -o -name '*.pl' -o -name '*.pm' \) \
            -print0 | xargs -0 dos2unix -q || true
        sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \
            "$SRC_COPY/tools/configure"
        (
            cd "$V97_BUILD_DIR"
            printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"
        )
    fi
    grep -Eq '^#define LCD_WIDTH[[:space:]]+480$' \
        "$V97_BUILD_DIR/autoconf.h"
    grep -Eq '^#define LCD_HEIGHT[[:space:]]+360$' \
        "$V97_BUILD_DIR/autoconf.h"
}

prepare_v98_build_tree() {
    mkdir -p "$WORK_ROOT/11_rockbox_android" "$V98_BUILD_DIR" \
        "$HOME/.android" "$HOME/android"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    install -m 0600 "$SIGNING_KEY" "$HOME/.android/debug.keystore"
    ln -sfn "$ANDROID_SDK_PATH" "$HOME/android/android-sdk"
    ln -sfn "$ANDROID_NDK_PATH" "$HOME/android/android-ndk-r10e"
    if ! test -f "$V98_BUILD_DIR/Makefile"; then
        rsync -a --delete --exclude '.git/' \
            "$ROOT/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
        find "$SRC_COPY" -type f \
            \( -name '*.sh' -o -name configure -o -name '*.mk' \
               -o -name '*.make' -o -name '*.pl' -o -name '*.pm' \) \
            -print0 | xargs -0 dos2unix -q || true
        sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \
            "$SRC_COPY/tools/configure"
        (
            cd "$V98_BUILD_DIR"
            printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"
        )
    fi
    grep -Eq '^#define LCD_WIDTH[[:space:]]+480$' \
        "$V98_BUILD_DIR/autoconf.h"
    grep -Eq '^#define LCD_HEIGHT[[:space:]]+360$' \
        "$V98_BUILD_DIR/autoconf.h"
}

prepare_v99_build_tree() {
    mkdir -p "$WORK_ROOT/11_rockbox_android" "$V99_BUILD_DIR" \
        "$HOME/.android" "$HOME/android"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    install -m 0600 "$SIGNING_KEY" "$HOME/.android/debug.keystore"
    ln -sfn "$ANDROID_SDK_PATH" "$HOME/android/android-sdk"
    ln -sfn "$ANDROID_NDK_PATH" "$HOME/android/android-ndk-r10e"
    if ! test -f "$V99_BUILD_DIR/Makefile"; then
        rsync -a --delete --exclude '.git/' \
            "$ROOT/11_rockbox_android/rockbox-y1/" "$SRC_COPY/"
        find "$SRC_COPY" -type f \
            \( -name '*.sh' -o -name configure -o -name '*.mk' \
               -o -name '*.make' -o -name '*.pl' -o -name '*.pm' \) \
            -print0 | xargs -0 dos2unix -q || true
        sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' \
            "$SRC_COPY/tools/configure"
        (
            cd "$V99_BUILD_DIR"
            printf '201\n480\n360\n' | "$SRC_COPY/tools/configure"
        )
    fi
    grep -Eq '^#define LCD_WIDTH[[:space:]]+480$' \
        "$V99_BUILD_DIR/autoconf.h"
    grep -Eq '^#define LCD_HEIGHT[[:space:]]+360$' \
        "$V99_BUILD_DIR/autoconf.h"
}

preflight() {
    test -f "$ROOT/local-inputs/firmware/released-v88/Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip"
    test "$(sha256sum "$SIGNING_KEY" | awk '{print $1}')" = \
        "$SIGNING_KEY_SHA256"
    test -x "$ANDROID_NDK_PATH/build/tools/make-standalone-toolchain.sh"
    test -f "$ANDROID_SDK_PATH/platforms/android-19/android.jar"
    test -x "$ANDROID_SDK_PATH/build-tools/19.1.0/aapt"
    command -v debugfs e2fsck simg2img img2simg java javac jarsigner >/dev/null
    java -version 2>&1 | head -1
    echo "NDK: $(tr -d '\r\n' < "$ANDROID_NDK_PATH/RELEASE.TXT")"
    echo "SDK platform: android-19"
    echo "Build tools: 19.1.0"
    echo "Y2 legacy container preflight passed"
}

build_v93() {
    prepare_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v93_runtime_fixes_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v93_system.sh"
    python3 "$ROOT/00_tools/build_y2_v93_innioasis_updater_full.py"
    python3 "$ROOT/00_tools/validate_y2_v93_runtime_fixes.py"
}

build_v94() {
    prepare_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v94_boot_settings_readiness_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v94_system.sh"
    python3 "$ROOT/00_tools/build_y2_v94_innioasis_updater_full.py"
    python3 "$ROOT/00_tools/validate_y2_v94_boot_settings_readiness.py"
}

build_v95() {
    prepare_v95_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v95_native_geometry_repair_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v95_system.sh"
    python3 "$ROOT/00_tools/build_y2_v95_innioasis_updater_full.py"
    python3 "$ROOT/00_tools/validate_y2_v95_native_geometry_repair.py"
}

build_v96_binaries() {
    prepare_v96_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v96_save_readiness_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v96_system.sh"
    python3 "$ROOT/00_tools/validate_y2_v96_save_readiness.py"
}

validate_v96_binaries() {
    preflight
    python3 "$ROOT/00_tools/validate_y2_v96_save_readiness.py"
}

build_v96_package() {
    preflight
    python3 "$ROOT/00_tools/build_y2_v96_innioasis_updater_full.py"
    python3 "$ROOT/00_tools/validate_y2_v96_full_package.py"
}

build_v97_binaries() {
    prepare_v97_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v97_integrated_fixes_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v97_system.sh"
}

validate_v97_binaries() {
    preflight
    python3 "$ROOT/00_tools/validate_y2_v97_integrated_fixes.py"
}

build_v97_package() {
    preflight
    python3 "$ROOT/00_tools/build_y2_v97_innioasis_updater_full.py"
    python3 "$ROOT/00_tools/validate_y2_v97_full_package.py"
}

build_v98_binaries() {
    prepare_v98_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v98_boot_presentation_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v98_system.sh"
}

build_v99_binaries() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_v99_runtime_completion_wsl.sh"
    bash "$ROOT/00_tools/build_y2_rockbox_v99_system.sh"
}

build_beta2_boot_v4_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_boot_v4_wsl.sh"
}

build_beta2_boot_v5_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_boot_v5_wsl.sh"
}

build_beta2_time_date_v2_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_time_date_v2_wsl.sh"
}

build_beta2_wheel_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_wheel_v1_wsl.sh"
}

build_beta2_wheel_v2_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_wheel_v2_wsl.sh"
}

build_beta2_bluetooth_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_bluetooth_v1_wsl.sh"
}

build_beta2_bluetooth_v2_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_bluetooth_v2_wsl.sh"
}

build_beta2_pictureflow_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_pictureflow_v1_wsl.sh"
}

build_beta2_pictureflow_v6_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_pictureflow_v6_wsl.sh"
}

build_beta2_pictureflow_v7_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_pictureflow_v7_wsl.sh"
}

build_beta2_pictureflow_v8_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_pictureflow_v8_wsl.sh"
}

build_beta2_p12_volume_longpress_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p12_volume_longpress_v1_wsl.sh"
}

build_beta2_p12_volume_longpress_v2_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p12_volume_longpress_v2_wsl.sh"
}

build_beta2_p12_volume_longpress_v3_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p12_volume_longpress_v3_wsl.sh"
}

build_beta2_p12_volume_longpress_v4_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p12_volume_longpress_v4_wsl.sh"
}

build_beta2_p12_volume_longpress_v5_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p12_volume_longpress_v5_wsl.sh"
}

build_beta2_p14_boot_presentation_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p14_boot_presentation_v2_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v2_wsl.sh"
}

build_beta2_p14_boot_presentation_v3_apk() {
    prepare_v99_build_tree
    Y2_P14_VARIANT=v3 bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p14_boot_presentation_v4_apk() {
    prepare_v99_build_tree
    Y2_P14_VARIANT=v4 bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p14_boot_presentation_v5_apk() {
    prepare_v99_build_tree
    Y2_P14_VARIANT=v5 bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p14_boot_presentation_v6_apk() {
    prepare_v99_build_tree
    Y2_P14_VARIANT=v6 bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p14_boot_presentation_v7_apk() {
    prepare_v99_build_tree
    Y2_P14_VARIANT=v7 bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p14_boot_presentation_v8_apk() {
    prepare_v99_build_tree
    Y2_P14_VARIANT=v8 bash "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
}

build_beta2_p17_centre_context_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_p17_centre_context_v1_wsl.sh"
}

build_beta_v25_stock_320_dark_default_rc1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_stock_320_dark_default_rc1_wsl.sh"
}

build_beta_v25_fm_stock_v1_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v1_wsl.sh"
}

build_beta_v25_fm_stock_v2_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v2_wsl.sh"
}

build_beta_v25_fm_stock_v3_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v3_wsl.sh"
}

build_beta_v25_fm_stock_v4_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v4_wsl.sh"
}

build_beta_v25_fm_stock_v5_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v5_wsl.sh"
}

build_beta_v25_fm_stock_v6_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v6_wsl.sh"
}

build_beta_v25_fm_stock_v7_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v7_wsl.sh"
}

build_beta_v25_fm_stock_v8_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta_v25_fm_stock_v8_wsl.sh"
}

build_beta2_wheel_v3_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_beta2_wheel_v3_wsl.sh"
}

build_integrity_v3_apk() {
    prepare_v99_build_tree
    bash "$ROOT/00_tools/build_rockbox_y2_integrity_v3_wsl.sh"
}

validate_v96_package() {
    preflight
    python3 "$ROOT/00_tools/validate_y2_v96_full_package.py"
}

case "${1:-preflight}" in
    preflight)
        preflight
        ;;
    prepare)
        preflight
        prepare_build_tree
        ;;
    build-v93)
        preflight
        build_v93
        ;;
    build-v94)
        preflight
        build_v94
        ;;
    build-v95)
        preflight
        build_v95
        ;;
    build-v96-binaries)
        preflight
        build_v96_binaries
        ;;
    validate-v96-binaries)
        validate_v96_binaries
        ;;
    build-v96-package)
        build_v96_package
        ;;
    build-v97-binaries)
        preflight
        build_v97_binaries
        ;;
    validate-v97-binaries)
        validate_v97_binaries
        ;;
    build-v97-package)
        build_v97_package
        ;;
    build-v98-binaries)
        preflight
        build_v98_binaries
        ;;
    build-v99-binaries)
        preflight
        build_v99_binaries
        ;;
    build-beta2-boot-v4-apk)
        preflight
        build_beta2_boot_v4_apk
        ;;
    build-beta2-boot-v5-apk)
        preflight
        build_beta2_boot_v5_apk
        ;;
    build-beta2-time-date-v2-apk)
        preflight
        build_beta2_time_date_v2_apk
        ;;
    build-beta2-wheel-v1-apk)
        preflight
        build_beta2_wheel_v1_apk
        ;;
    build-beta2-wheel-v2-apk)
        preflight
        build_beta2_wheel_v2_apk
        ;;
    build-beta2-bluetooth-v1-apk)
        preflight
        build_beta2_bluetooth_v1_apk
        ;;
    build-beta2-bluetooth-v2-apk)
        preflight
        build_beta2_bluetooth_v2_apk
        ;;
    build-beta2-pictureflow-v1-apk)
        preflight
        build_beta2_pictureflow_v1_apk
        ;;
    build-beta2-pictureflow-v6-apk)
        preflight
        build_beta2_pictureflow_v6_apk
        ;;
    build-beta2-pictureflow-v7-apk)
        preflight
        build_beta2_pictureflow_v7_apk
        ;;
    build-beta2-pictureflow-v8-apk)
        preflight
        build_beta2_pictureflow_v8_apk
        ;;
    build-beta2-p12-volume-longpress-v1-apk)
        preflight
        build_beta2_p12_volume_longpress_v1_apk
        ;;
    build-beta2-p12-volume-longpress-v2-apk)
        preflight
        build_beta2_p12_volume_longpress_v2_apk
        ;;
    build-beta2-p12-volume-longpress-v3-apk)
        preflight
        build_beta2_p12_volume_longpress_v3_apk
        ;;
    build-beta2-p12-volume-longpress-v4-apk)
        preflight
        build_beta2_p12_volume_longpress_v4_apk
        ;;
    build-beta2-p12-volume-longpress-v5-apk)
        preflight
        build_beta2_p12_volume_longpress_v5_apk
        ;;
    build-beta2-p14-boot-presentation-v1-apk)
        preflight
        build_beta2_p14_boot_presentation_v1_apk
        ;;
    build-beta2-p14-boot-presentation-v2-apk)
        preflight
        build_beta2_p14_boot_presentation_v2_apk
        ;;
    build-beta2-p14-boot-presentation-v3-apk)
        preflight
        build_beta2_p14_boot_presentation_v3_apk
        ;;
    build-beta2-p14-boot-presentation-v4-apk)
        preflight
        build_beta2_p14_boot_presentation_v4_apk
        ;;
    build-beta2-p14-boot-presentation-v5-apk)
        preflight
        build_beta2_p14_boot_presentation_v5_apk
        ;;
    build-beta2-p14-boot-presentation-v6-apk)
        preflight
        build_beta2_p14_boot_presentation_v6_apk
        ;;
    build-beta2-p14-boot-presentation-v7-apk)
        preflight
        build_beta2_p14_boot_presentation_v7_apk
        ;;
    build-beta2-p14-boot-presentation-v8-apk)
        preflight
        build_beta2_p14_boot_presentation_v8_apk
        ;;
    build-beta2-p17-centre-context-v1-apk)
        preflight
        build_beta2_p17_centre_context_v1_apk
        ;;
    build-beta-v2-5-stock-320-dark-default-rc1-apk)
        preflight
        build_beta_v25_stock_320_dark_default_rc1_apk
        ;;
    build-beta-v2-5-fm-stock-v1-apk)
        preflight
        build_beta_v25_fm_stock_v1_apk
        ;;
    build-beta-v2-5-fm-stock-v2-apk)
        preflight
        build_beta_v25_fm_stock_v2_apk
        ;;
    build-beta-v2-5-fm-stock-v3-apk)
        preflight
        build_beta_v25_fm_stock_v3_apk
        ;;
    build-beta-v2-5-fm-stock-v4-apk)
        preflight
        build_beta_v25_fm_stock_v4_apk
        ;;
    build-beta-v2-5-fm-stock-v5-apk)
        preflight
        build_beta_v25_fm_stock_v5_apk
        ;;
    build-beta-v2-5-fm-stock-v6-apk)
        preflight
        build_beta_v25_fm_stock_v6_apk
        ;;
    build-beta-v2-5-fm-stock-v7-apk)
        preflight
        build_beta_v25_fm_stock_v7_apk
        ;;
    build-beta-v2-5-fm-stock-v8-apk)
        preflight
        build_beta_v25_fm_stock_v8_apk
        ;;
    build-beta2-wheel-v3-apk)
        preflight
        build_beta2_wheel_v3_apk
        ;;
    build-integrity-v3-apk)
        preflight
        build_integrity_v3_apk
        ;;
    validate-v96-package)
        validate_v96_package
        ;;
    shell)
        exec bash
        ;;
    *)
        echo "Usage: $0 {preflight|prepare|build-v93|build-v94|build-v95|build-v96-binaries|validate-v96-binaries|build-v96-package|validate-v96-package|build-v97-binaries|validate-v97-binaries|build-v97-package|build-v98-binaries|build-v99-binaries|build-beta2-boot-v4-apk|build-beta2-boot-v5-apk|build-beta2-time-date-v2-apk|build-beta2-wheel-v1-apk|build-beta2-wheel-v2-apk|build-beta2-wheel-v3-apk|build-beta2-bluetooth-v1-apk|build-beta2-bluetooth-v2-apk|build-beta2-pictureflow-v1-apk|build-beta2-pictureflow-v6-apk|build-beta2-pictureflow-v7-apk|build-beta2-pictureflow-v8-apk|build-beta2-p12-volume-longpress-v1-apk|build-beta2-p12-volume-longpress-v2-apk|build-beta2-p12-volume-longpress-v3-apk|build-beta2-p12-volume-longpress-v4-apk|build-beta2-p12-volume-longpress-v5-apk|build-beta2-p14-boot-presentation-v1-apk|build-beta2-p14-boot-presentation-v7-apk|build-beta2-p14-boot-presentation-v8-apk|build-beta2-p17-centre-context-v1-apk|build-integrity-v3-apk|shell}" >&2
        exit 2
        ;;
esac
