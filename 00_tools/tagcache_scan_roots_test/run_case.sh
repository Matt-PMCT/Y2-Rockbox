#!/bin/bash
# usage: run_case.sh <database-binary> <workdir> <layout: nocard|card> <root>...
# Runs the host database tool against a fresh fake Y2 layout and reports results.
DB="$1"; WD="$2"; LAYOUT="$3"; shift 3
rm -rf "$WD"; mkdir -p "$WD"
python3 -I "$(dirname "$0")/mklayout.py" "$WD" "$LAYOUT"
cd "$WD" && "$DB" "$@" > run.log 2>&1
rc=$?
idx=.rockbox/database_idx.tcd
if [ -f "$idx" ]; then
  # master header: magic, datasize, entry_count (int32 LE)
  n=$(python3 -I -c 'import struct,sys; print(struct.unpack("<3i", open(sys.argv[1],"rb").read(12))[2])' "$idx")
  echo "rc=$rc committed=yes entries=$n"
  echo "  filenames:"; strings -n 6 .rockbox/database_4.tcd | grep -E '\.wav$' | sed 's/^/    /'
else
  echo "rc=$rc committed=NO (no database_idx.tcd)"
fi
grep -iE 'aborted|skip|opendir|search root|built|nothing to commit' run.log | sed 's/^/  log: /'
