#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LABEL="com.spycemagic.y2-upstream-check"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
PYTHON="$(command -v python3)"
STATE="$ROOT/local-state/upstream-checks"

mkdir -p "$HOME/Library/LaunchAgents" "$STATE"

tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT
sed \
    -e "s|__LABEL__|$LABEL|g" \
    -e "s|__PYTHON__|$PYTHON|g" \
    -e "s|__SCRIPT__|$ROOT/00_tools/check_y2_upstreams.py|g" \
    -e "s|__STATE__|$STATE|g" \
    "$ROOT/config/launchd/com.spycemagic.y2-upstream-check.plist.in" > "$tmp"
plutil -lint "$tmp" >/dev/null
install -m 0644 "$tmp" "$PLIST"

launchctl bootout "gui/$(id -u)/$LABEL" >/dev/null 2>&1 || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
launchctl enable "gui/$(id -u)/$LABEL"

echo "Installed weekly report-only upstream check: $PLIST"
echo "Reports: $STATE"
