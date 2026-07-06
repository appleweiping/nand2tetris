#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# verify_p12.sh — Project 12 (Hack OS) verification.
#
# For each OS test that ships a .tst/.cmp (ArrayTest, MathTest, MemoryTest):
#   1. compile ALL our OS .jack classes + that test's Main.jack with OUR
#      compiler into a scratch dir (so our classes are exercised end-to-end,
#      calling each other rather than the emulator's built-ins),
#   2. run the official .tst in the VMEmulator,
#   3. require "Comparison ended successfully".
#
# The visual tests (Keyboard/Output/Screen/String) have no .cmp — they compare
# a rendered screen bitmap and must be run by hand in the GUI; they are listed
# as compiled-OK here but not auto-graded.
#
# Usage: bash scripts/verify_p12.sh
# Exit 0 iff every automated OS comparison succeeds.
# ---------------------------------------------------------------------------
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/tools"
OSDIR="$ROOT/projects/12"
PY="D:/Project/_csdiy/.venv-ml/Scripts/python.exe"
COMP="$ROOT/jack_compiler/jack_compiler.py"

sep=':'
winpath() { command -v cygpath >/dev/null 2>&1 && cygpath -m "$1" || printf '%s' "$1"; }
case "$(uname -s)" in *CYGWIN*|*MINGW*|*MSYS*) sep=';';; esac
TW="$(winpath "$TOOLS")"; L="$TW/bin/lib"
CP="$TW/bin/classes${sep}$L/Hack.jar${sep}$L/HackGUI.jar${sep}$L/Simulators.jar${sep}$L/SimulatorsGUI.jar${sep}$L/Compilers.jar"

OS_CLASSES="Array Memory Math String Sys Screen Keyboard Output"

echo "=== compiling all 8 OS classes with OUR compiler ==="
for c in $OS_CLASSES; do
  "$PY" "$COMP" "$OSDIR/$c.jack" >/dev/null && printf 'OK    %s.jack -> %s.vm\n' "$c" "$c"
done
rm -f "$OSDIR"/*.vm

pass=0; fail=0; failed=""
run_test() {  # $1 = test dir name (e.g. MathTest)
  local t="$1" run
  run="$(mktemp -d)"
  # our full OS + this test's Main
  for c in $OS_CLASSES; do "$PY" "$COMP" "$OSDIR/$c.jack" >/dev/null; cp "$OSDIR/$c.vm" "$run/"; done
  rm -f "$OSDIR"/*.vm
  "$PY" "$COMP" "$OSDIR/$t/Main.jack" >/dev/null; cp "$OSDIR/$t/Main.vm" "$run/"; rm -f "$OSDIR/$t/Main.vm"
  cp "$OSDIR/$t/$t.tst" "$OSDIR/$t/$t.cmp" "$run/"
  sed -i "s#output-file .*#output-file $t.out,#" "$run/$t.tst"
  local out
  out="$( cd "$TOOLS" && java -classpath "$CP" VMEmulatorMain "$(winpath "$run/$t.tst")" 2>&1 )"
  if echo "$out" | grep -qiE 'ended successfully'; then
    printf 'PASS  projects/12/%s\n' "$t"; pass=$((pass+1))
  else
    printf 'FAIL  projects/12/%s -> %s\n' "$t" "$(echo "$out" | tr '\n' ' ')"; fail=$((fail+1)); failed="$failed $t"
  fi
  rm -rf "$run"
}

echo
echo "=== running automated OS tests (our full OS stack) in the VMEmulator ==="
run_test ArrayTest
run_test MemoryTest
run_test MathTest
run_test StringVerify

echo
echo "=== visual OS tests (compile-only; GUI screen comparison by hand) ==="
for t in StringTest OutputTest ScreenTest KeyboardTest SysTest; do
  "$PY" "$COMP" "$OSDIR/$t/Main.jack" >/dev/null 2>&1 && printf 'COMPILED  projects/12/%s/Main.jack\n' "$t"
  rm -f "$OSDIR/$t/Main.vm"
done

echo "-----------------------------------------------------------------------"
echo "SUMMARY projects/12 : $pass passed, $fail failed (automated)"
[ -n "$failed" ] && echo "FAILED:$failed"
[ "$fail" -eq 0 ]
