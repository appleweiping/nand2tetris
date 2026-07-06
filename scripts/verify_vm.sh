#!/usr/bin/env bash
# Translate every Project 7/8 VM test with vm_translator.py, then run the
# course's own .tst script in the CPUEmulator and report pass/fail.
#
# Single-file tests (their .tst sets RAM[0] itself) are translated file-by-file
# with NO bootstrap. Directory/function tests that rely on `call Sys.init` are
# translated as a directory WITH bootstrap (SP=256; call Sys.init).
#
# Usage: bash scripts/verify_vm.sh 07     (or 08, or both with no arg)
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-D:/Project/_csdiy/.venv-ml/Scripts/python.exe}"
VMT="$ROOT/vm_translator/vm_translator.py"

# Directory-level tests that need the Sys.init bootstrap.
BOOTSTRAP_DIRS="FibonacciElement StaticsTest"

run_one() { # $1 = .tst path
  local tst="$1" dir base name out
  dir="$(dirname "$tst")"; base="$(basename "$tst" .tst)"
  case "$base" in *VME) return 0;; esac      # VME scripts run in the VM emulator
  name="$(grep -viE '^[[:space:]]*//' "$tst" | grep -oiE 'load[[:space:]]+[^,;]+\.asm' | head -1 | awk '{print $2}')"
  name="${name%.asm}"

  # Decide translation granularity.
  #  - FibonacciElement / StaticsTest: whole directory WITH Sys.init bootstrap.
  #  - NestedCall: whole directory but NO bootstrap (its .tst presets SP and a
  #    fake frame, then exercises the call/return protocol directly).
  #  - everything else: the single named .vm file, no bootstrap.
  local needboot=0
  for d in $BOOTSTRAP_DIRS; do [ "$(basename "$dir")" = "$d" ] && needboot=1; done

  if [ "$needboot" = 1 ]; then
    "$PY" "$VMT" "$dir" >/dev/null                       # dir + bootstrap
  elif [ "$(basename "$dir")" = "NestedCall" ]; then
    "$PY" "$VMT" "$dir" --no-bootstrap >/dev/null        # dir, no bootstrap
  else
    "$PY" "$VMT" "$dir/$name.vm" >/dev/null              # single file
  fi

  out="$(bash "$ROOT/scripts/run_tst.sh" "$tst" 2>&1)"
  if echo "$out" | grep -qiE 'ended successfully'; then
    printf 'PASS  %s\n' "${tst#$ROOT/}"
  else
    printf 'FAIL  %s\n    -> %s\n' "${tst#$ROOT/}" "$(echo "$out" | tr '\n' ' ' | cut -c1-160)"
  fi
}

PROJ="${1:-07 08}"
for p in $PROJ; do
  while IFS= read -r tst; do run_one "$tst"; done \
    < <(find "$ROOT/projects/$p" -name '*.tst' ! -name '*VME.tst' | sort)
done
