#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# run_tst.sh — run a single Nand2Tetris .tst script headlessly and print the
# tool's comparison result. Auto-selects the correct simulator from the .tst.
#
#   *.hdl  loaded  -> HardwareSimulator
#   *.asm  loaded  -> CPUEmulator
#   *.vm / dir     -> VMEmulator      (VME.tst scripts)
#   load ... ROM/.hack in CPU test    -> CPUEmulator
#
# Usage:  bash scripts/run_tst.sh projects/01/And.tst
# Exit 0 + "Comparison ended successfully"  => pass.
# ---------------------------------------------------------------------------
set -uo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/tools"
TST="$1"
[ -f "$TST" ] || { echo "no such .tst: $TST" >&2; exit 2; }
TST_ABS="$(cd "$(dirname "$TST")" && pwd)/$(basename "$TST")"

# Java uses ';' as the classpath separator on Windows, ':' elsewhere.
case "$(uname -s)" in
  *CYGWIN*|*MINGW*|*MSYS*|*Windows*) SEP=';' ;;
  *) SEP=':' ;;
esac
CP="$(printf '.%sbin/classes%sbin/lib/Hack.jar%sbin/lib/HackGUI.jar%sbin/lib/Simulators.jar%sbin/lib/SimulatorsGUI.jar%sbin/lib/Compilers.jar%sbin/lib/AssemblerGUI.jar%sbin/lib/TranslatorsGUI.jar' "$SEP" "$SEP" "$SEP" "$SEP" "$SEP" "$SEP" "$SEP" "$SEP")"

# Decide which tool to use.
base="$(basename "$TST")"
body="$(grep -viE '^\s*//' "$TST" || true)"
if echo "$body" | grep -qiE 'load[[:space:]]+[^;]*\.hdl'; then
  MAIN=HardwareSimulatorMain
elif echo "$base" | grep -qiE 'VME\.tst$'; then
  MAIN=VMEmulatorMain
elif echo "$body" | grep -qiE 'load[[:space:]]+[^;]*\.asm'; then
  MAIN=CPUEmulatorMain
elif echo "$body" | grep -qiE 'load[[:space:]]+[^;]*\.hack'; then
  MAIN=CPUEmulatorMain
elif echo "$body" | grep -qiE 'load[[:space:]]*[,;]'; then
  # bare `load,` => VM test whose directory holds the .vm files
  MAIN=VMEmulatorMain
else
  echo "cannot determine tool for $TST" >&2; exit 3
fi

cd "$TOOLS"
java -classpath "$CP" "$MAIN" "$TST_ABS"
