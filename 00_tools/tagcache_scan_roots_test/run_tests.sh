#!/usr/bin/env bash
# Host-side test of the tagcache scan-root handling (Y2-Rockbox#13).
#
# Builds the Rockbox host "database" tool (apps/tagcache.c compiled with
# __PCTOOL__, android target so the APPLICATION code paths match the device)
# from a source tree, with a test-only patch that takes the scan roots from
# argv, then scans fake Y2 storage layouts and reports what was committed.
#
# usage: run_tests.sh <rockbox-source-dir> <work-dir>
#   e.g. run_tests.sh Y2-Rockbox/11_rockbox_android/rockbox-y1 /tmp/tc-test
#
# Needs: host gcc, ANDROID_SDK_PATH and ANDROID_NDK_PATH (NDK r10e) set as for
# the APK build, and sdl2-config on PATH (tools/configure insists on it even
# for the database tool; see BUILD_NOTES.md for a no-root way to get it).
# Run it once on the unfixed tree and once on the fixed tree and compare.
set -euo pipefail

: "${ANDROID_SDK_PATH:?set ANDROID_SDK_PATH (see BUILD_NOTES.md)}"
: "${ANDROID_NDK_PATH:?set ANDROID_NDK_PATH (see BUILD_NOTES.md)}"
command -v sdl2-config > /dev/null || { echo "sdl2-config not on PATH" >&2; exit 1; }

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC_IN="$(cd "$1" && pwd)"
WORK="$2"

mkdir -p "$WORK"
WORK="$(cd "$WORK" && pwd)"
SRC="$WORK/src"

rsync -a --delete --exclude .git/ "$SRC_IN/" "$SRC/"
sed -i 's/--system=windows-x86_64/--system=linux-x86_64/g' "$SRC/tools/configure"
patch -s -d "$SRC" -p1 < "$HERE/database-harness.patch"

build() { # $1 = build dir, $2 = extra GCCOPTS
    rm -rf "$1" && mkdir -p "$1" && cd "$1"
    # The android target's configure step sets up the NDK toolchain even for
    # the database tool, which itself is then built with the host compiler.
    "$SRC/tools/configure" --target=android --lcdwidth=480 \
        --lcdheight=360 --type=d < /dev/null > configure.log 2>&1
    if [ -n "$2" ]; then
        sed -i "s/^export GCCOPTS=\(.*\)\$/export GCCOPTS=\1 $2/" Makefile
    fi
    make -j"$(nproc)" > make.log 2>&1 || { tail -20 make.log; exit 1; }
}
build "$WORK/build" ""
# tagcache.c's logf() needs LOGF_CLAUSES as well, or it does not compile
build "$WORK/build-logf" "-DLOGF_ENABLE -DLOGF_CLAUSES"

DB="$WORK/build-logf/database.android"
QUIET="$WORK/build/database.android"
R="$WORK/runs"
run() { "$HERE/run_case.sh" "$@"; }

echo "## A all roots exist"
run "$DB" "$R/A" nocard /storage/sdcard0/Music /storage/sdcard0/Podcasts
echo "## B first root missing"
run "$DB" "$R/B" nocard /storage/sdcard1/Music /storage/sdcard0/Music
echo "## C middle root missing"
run "$DB" "$R/C" nocard /storage/sdcard0/Music /storage/sdcard1/Music /storage/sdcard0/Podcasts
echo "## D all roots missing"
run "$DB" "$R/D" nocard /storage/sdcard1/Music /nonexistent
echo "## E old Y2 default, no card"
run "$DB" "$R/E" nocard /storage/sdcard1/Music /storage/sdcard0/Music /sdcard/Music /sdcard
echo "## F old Y2 default, card present"
run "$DB" "$R/F" card /storage/sdcard1/Music /storage/sdcard0/Music /sdcard/Music /sdcard
echo "## G new Y2 default, no card"
run "$DB" "$R/G" nocard /storage/sdcard1/Music /storage/sdcard0
echo "## H new Y2 default, card present"
run "$DB" "$R/H" card /storage/sdcard1/Music /storage/sdcard0

# Byte-level output of the non-logging binary, for comparing two trees with
# "diff -r <work1>/ident <work2>/ident" (cases where every root exists).
run "$QUIET" "$WORK/ident/A" nocard /storage/sdcard0/Music /storage/sdcard0/Podcasts > /dev/null
run "$QUIET" "$WORK/ident/F" card /storage/sdcard1/Music /storage/sdcard0/Music /sdcard/Music /sdcard > /dev/null
run "$QUIET" "$WORK/ident/R" nocard / > /dev/null
