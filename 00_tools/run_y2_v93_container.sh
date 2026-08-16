#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
IMAGE="${Y2_DOCKER_IMAGE:-y2-legacy-android:20260804}"
ENTRYPOINT="$ROOT/00_tools/docker/y2-legacy-android/container-entrypoint.sh"

docker image inspect "$IMAGE" >/dev/null 2>&1 || {
    echo "Missing Docker image $IMAGE; run 00_tools/bootstrap_y2_mac_dev.sh" >&2
    exit 2
}

mkdir -p "$ROOT/.toolchains/container-home"
docker run --rm --platform linux/amd64 \
    -e HOME=/workspace/y2-rbox/.toolchains/container-home \
    -e Y2_PROJECT_ROOT=/workspace/y2-rbox \
    -v "$ROOT:/workspace/y2-rbox" \
    -w /workspace/y2-rbox \
    "$IMAGE" bash /workspace/y2-rbox/${ENTRYPOINT#"$ROOT/"} "${1:-preflight}"
