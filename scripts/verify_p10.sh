#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# verify_p10.sh — Project 10 (Jack syntax analyzer) verification.
#
# For every .jack file in the three official P10 test sets, run our compiler
# in --tokens and --xml modes into a temp dir, then use the official
# TextComparer to diff our output against the reference *T.xml / *.xml that
# ship with the course skeleton. TextComparer ignores whitespace, so a
# "Comparison ended successfully" means our parse tree is structurally
# identical to the reference.
#
# Usage: bash scripts/verify_p10.sh
# Exit 0 iff every comparison succeeds.
# ---------------------------------------------------------------------------
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="D:/Project/_csdiy/.venv-ml/Scripts/python.exe"
COMP="$ROOT/jack_compiler/jack_compiler.py"
TOOLS="$ROOT/tools"
CP=".;bin/classes"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

pass=0; fail=0; failed=""
compare() {  # $1 = our file, $2 = reference file, $3 = label
  local out
  out="$(cd "$TOOLS" && java -classpath "$CP" TextComparer "$1" "$2" 2>&1)"
  if echo "$out" | grep -qiE 'ended successfully'; then
    printf 'PASS  %s\n' "$3"; pass=$((pass+1))
  else
    printf 'FAIL  %s -> %s\n' "$3" "$(echo "$out" | tr '\n' ' ')"; fail=$((fail+1)); failed="$failed $3"
  fi
}

for set in ArrayTest ExpressionLessSquare Square; do
  d="$ROOT/projects/10/$set"
  for jack in "$d"/*.jack; do
    base="$(basename "$jack" .jack)"
    cp "$jack" "$TMP/"
    # token xml
    "$PY" "$COMP" "$TMP/$base.jack" --tokens >/dev/null
    compare "$TMP/${base}T.xml" "$d/${base}T.xml" "$set/${base}T.xml (tokens)"
    # parse-tree xml
    "$PY" "$COMP" "$TMP/$base.jack" --xml >/dev/null
    compare "$TMP/$base.xml" "$d/$base.xml" "$set/$base.xml (parse tree)"
    rm -f "$TMP/$base.jack" "$TMP/${base}T.xml" "$TMP/$base.xml"
  done
done

echo "-----------------------------------------------------------------------"
echo "SUMMARY projects/10 : $pass passed, $fail failed"
[ -n "$failed" ] && echo "FAILED:$failed"
[ "$fail" -eq 0 ]
