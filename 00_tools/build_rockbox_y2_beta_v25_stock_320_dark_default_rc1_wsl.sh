#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
Y2_P14_VARIANT=v25darkrc1 exec bash \
    "$ROOT/00_tools/build_rockbox_y2_beta2_p14_boot_presentation_v1_wsl.sh"
