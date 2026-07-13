#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

# The Android Rockbox tree contains scripts that need Linux line endings and
# the Linux NDK host tools. Delegate to the WSL workflow that stages a normalized
# source copy before configuring/building.
exec "$ROOT/00_tools/build_rockbox_y2_v13_display_wsl.sh"
