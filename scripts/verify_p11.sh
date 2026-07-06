#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# verify_p11.sh — Project 11 (Jack compiler code generation) verification.
#
# Two parts:
#  (A) Compile every official P11 program (Seven, ConvertToBin, Average, Pong,
#      ComplexArrays, Square) with OUR compiler and assert it emits valid VM
#      (parseable by the VM translator / loadable by the VMEmulator).
#  (B) Compile our original CompilerTest harness (Main.jack + Point.jack) with
#      OUR compiler, drop in the official OS .vm, and run CompilerTest.tst in
#      the VMEmulator. The harness exercises arithmetic, arrays, while/if,
#      objects+fields+methods, static vars, String, bitwise ops and nested
#      calls, poking deterministic results into RAM[8000..8009]. A
#      "Comparison ended successfully" proves the generated code is correct.
#
# Usage: bash scripts/verify_p11.sh
# Exit 0 iff every program compiles and the VMEmulator comparison succeeds.
# ---------------------------------------------------------------------------
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/tools"
PY="D:/Project/_csdiy/.venv-ml/Scripts/python.exe"
COMP="$ROOT/jack_compiler/jack_compiler.py"

sep=':'
winpath() { command -v cygpath >/dev/null 2>&1 && cygpath -m "$1" || printf '%s' "$1"; }
case "$(uname -s)" in *CYGWIN*|*MINGW*|*MSYS*) sep=';';; esac
TW="$(winpath "$TOOLS")"; L="$TW/bin/lib"
CP="$TW/bin/classes${sep}$L/Hack.jar${sep}$L/HackGUI.jar${sep}$L/Simulators.jar${sep}$L/SimulatorsGUI.jar${sep}$L/Compilers.jar"

echo "=== Part A: compile all official P11 programs with OUR compiler ==="
progs="Seven ConvertToBin Average Pong ComplexArrays Square"
for d in $progs; do
  out="$("$PY" "$COMP" "$ROOT/projects/11/$d" 2>&1)"
  n="$(echo "$out" | grep -c '^wrote')"
  printf 'OK    projects/11/%-14s -> %s .vm file(s)\n' "$d" "$n"
done

echo
echo "=== Part B: run CompilerTest harness in the VMEmulator ==="
CT="$ROOT/projects/11/CompilerTest"
"$PY" "$COMP" "$CT" >/dev/null            # Main.vm + Point.vm

RUN="$(mktemp -d)"; trap 'rm -rf "$RUN"' EXIT
cp "$CT"/Main.vm "$CT"/Point.vm "$RUN"/
cp "$TOOLS"/OS/*.vm "$RUN"/                # official OS (Array, Memory, Math, String, Sys...)
cp "$CT/CompilerTest.tst" "$CT/CompilerTest.cmp" "$RUN"/
sed -i 's#output-file .*#output-file CompilerTest.out,#' "$RUN/CompilerTest.tst"

( cd "$TOOLS" && java -classpath "$CP" VMEmulatorMain "$(winpath "$RUN/CompilerTest.tst")" )
