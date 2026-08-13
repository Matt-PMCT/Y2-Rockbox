#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLCHAIN_ROOT="${Y2_TOOLCHAIN_ROOT:-$HOME/Developer/y2-rbox-toolchains}"
DOWNLOADS="$TOOLCHAIN_ROOT/downloads"
IMAGE="${Y2_DOCKER_IMAGE:-y2-legacy-android:20260804}"
DOCKERFILE="$ROOT/00_tools/docker/y2-legacy-android/Dockerfile"

for command_name in brew docker python3 git; do
    command -v "$command_name" >/dev/null || {
        echo "Missing required command: $command_name" >&2
        exit 2
    }
done

for archive in \
        "$DOWNLOADS/android-ndk-r10e-linux-x86_64.zip" \
        "$DOWNLOADS/commandlinetools-linux-11076708_latest.zip"; do
    test -s "$archive" || {
        echo "Missing cached legacy toolchain archive: $archive" >&2
        exit 2
    }
done

verify_sha256() {
    local expected="$1"
    local path="$2"
    local actual
    actual="$(shasum -a 256 "$path" | awk '{print $1}')"
    test "$actual" = "$expected" || {
        echo "SHA-256 mismatch for $path" >&2
        echo "expected: $expected" >&2
        echo "actual:   $actual" >&2
        exit 2
    }
}

verify_sha256 \
    ee5f405f3b57c4f5c3b3b8b5d495ae12b660e03d2112e4ed5c728d349f1e520c \
    "$DOWNLOADS/android-ndk-r10e-linux-x86_64.zip"
verify_sha256 \
    2d2d50857e4eb553af5a6dc3ad507a17adf43d115264b1afc116f95c92e5e258 \
    "$DOWNLOADS/commandlinetools-linux-11076708_latest.zip"

docker build --platform linux/amd64 -t "$IMAGE" -f "$DOCKERFILE" "$TOOLCHAIN_ROOT"
"$ROOT/00_tools/run_y2_v93_container.sh" preflight
