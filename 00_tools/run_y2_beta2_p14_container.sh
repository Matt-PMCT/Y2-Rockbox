#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${Y2_DOCKER_IMAGE:-y2-legacy-android:20260804}"
ENTRYPOINT="$ROOT/00_tools/docker/y2-legacy-android/container-entrypoint.sh"
P12_ANDROID="$ROOT/../P05-volume-long-press-skip/build-intermediates/rockbox-android-y2-beta2-p12-volume-longpress-v5"
LOCKED_INPUTS="$ROOT/../integration-main/local-inputs"

docker image inspect "$IMAGE" >/dev/null 2>&1 || {
    echo "Missing Docker image $IMAGE" >&2
    exit 2
}
test -d "$P12_ANDROID" || {
    echo "Missing accepted P12 Android input: $P12_ANDROID" >&2
    exit 2
}
test -d "$LOCKED_INPUTS" || {
    echo "Missing locked build inputs: $LOCKED_INPUTS" >&2
    exit 2
}

mkdir -p "$ROOT/.toolchains/container-home"
docker run --rm --platform linux/amd64 \
    -e HOME=/workspace/y2-rbox/.toolchains/container-home \
    -e Y2_PROJECT_ROOT=/workspace/y2-rbox \
    -v "$ROOT:/workspace/y2-rbox" \
    -v "$LOCKED_INPUTS:/workspace/y2-rbox/local-inputs:ro" \
    -v "$P12_ANDROID:/workspace/accepted-p12:ro" \
    -w /workspace/y2-rbox \
    "$IMAGE" bash /workspace/y2-rbox/${ENTRYPOINT#"$ROOT/"} \
    "${1:-build-beta2-p14-boot-presentation-v1-apk}"
