#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

wsl bash "$ROOT/00_tools/build_rockbox_y2_v14_landscape_wsl.sh"
