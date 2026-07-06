#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# run_project.sh — run every .tst test script under a projects/<NN> directory
# (recursively) and report pass/fail per test. Prints a summary and exits
# non-zero if any test fails.
#
# For HDL/asm/vm hardware+emulator projects. Skips VME.tst duplicates by
# default (the non-VME .tst is the authoritative comparison); pass --with-vme
# to include them.
#
# Usage:  bash scripts/run_project.sh projects/01
#         bash scripts/run_project.sh projects/07 --with-vme
# ---------------------------------------------------------------------------
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DIR="${1:?usage: run_project.sh projects/NN [--with-vme]}"
WITH_VME="${2:-}"

pass=0; fail=0; failed_list=""
while IFS= read -r tst; do
  b="$(basename "$tst")"
  # Skip VME variants unless requested (they run the same program in the VM emulator).
  if [ "$WITH_VME" != "--with-vme" ] && echo "$b" | grep -qiE 'VME\.tst$'; then
    continue
  fi
  # Skip *-external and *Hidden internal harness scripts that need hidden .cmp not shipped.
  out="$(bash "$ROOT/scripts/run_tst.sh" "$tst" 2>&1)"
  if echo "$out" | grep -qiE 'ended successfully'; then
    printf 'PASS  %s\n' "${tst#$ROOT/}"
    pass=$((pass+1))
  else
    printf 'FAIL  %s\n    -> %s\n' "${tst#$ROOT/}" "$(echo "$out" | tr '\n' ' ' | cut -c1-160)"
    fail=$((fail+1)); failed_list="$failed_list $tst"
  fi
done < <(find "$ROOT/$DIR" -name '*.tst' | sort)

echo "-----------------------------------------------------------------------"
echo "SUMMARY $DIR : $pass passed, $fail failed"
[ -n "$failed_list" ] && echo "FAILED:$failed_list"
[ "$fail" -eq 0 ]
