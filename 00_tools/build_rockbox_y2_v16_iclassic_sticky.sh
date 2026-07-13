#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "wsl bash '$SCRIPT_DIR/build_rockbox_y2_v16_iclassic_sticky_wsl.sh'"
