#!/usr/bin/env bash
# Compile the Project 9 PrimeSieve program and verify its algorithm headlessly.
#
# Compiles PrimeSieve/*.jack with the official JackCompiler, builds a temporary
# run directory containing the compiled .vm, the official OS .vm files, and a
# driver that calls SieveTest.main, then runs SieveTest.tst in the VMEmulator.
# Expected: RAM[8000..8004] = 25 1 0 1 0.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TOOLS="$ROOT/tools"
P9="$ROOT/projects/09/PrimeSieve"

# On Git-Bash/MSYS, $0-derived paths are Unix-style (/d/...) which the Windows
# JVM cannot read. Convert to Windows mixed form (D:/...) via cygpath.
sep=':'
winpath() { command -v cygpath >/dev/null 2>&1 && cygpath -m "$1" || printf '%s' "$1"; }
case "$(uname -s)" in *CYGWIN*|*MINGW*|*MSYS*) sep=';';; esac
TW="$(winpath "$TOOLS")"; L="$TW/bin/lib"
CP="$TW/bin/classes${sep}$L/Hack.jar${sep}$L/HackGUI.jar${sep}$L/Simulators.jar${sep}$L/SimulatorsGUI.jar${sep}$L/Compilers.jar"

echo ">> compiling PrimeSieve/*.jack ..."
java -classpath "$CP" Hack.Compiler.JackCompiler "$(winpath "$P9")"

RUN="$(mktemp -d)"; trap 'rm -rf "$RUN"' EXIT
cp "$P9"/Sieve.vm "$P9"/SieveTest.vm "$RUN"/
cp "$TOOLS"/OS/*.vm "$RUN"/                    # official OS (real Sys.error etc.)
# Driver: OS Sys.init calls Main.main; make Main.main run the test harness.
cat > "$RUN/Main.vm" <<'VM'
function Main.main 0
call SieveTest.main 0
pop temp 0
push constant 0
return
VM
cp "$P9/SieveTest.tst" "$P9/SieveTest.cmp" "$RUN"/
sed -i 's#output-file .*#output-file SieveTest.out,#' "$RUN/SieveTest.tst"

echo ">> running SieveTest.tst in the VMEmulator ..."
( cd "$TOOLS" && java -classpath "$CP" VMEmulatorMain "$(winpath "$RUN/SieveTest.tst")" )
