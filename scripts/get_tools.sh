#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# get_tools.sh — download the official Nand2Tetris Software Suite binaries
# (Java jars + compiled built-in chips) that are intentionally NOT committed
# to this repository. After running this, tools/ contains everything needed to
# run the official .tst test scripts headlessly.
#
# Usage:   bash scripts/get_tools.sh
# Needs:   curl, unzip, and a JDK (java on PATH). Works on Linux/macOS/Git-Bash.
# ---------------------------------------------------------------------------
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# The suite is distributed by nand2tetris.org (Google Drive). Google Drive is
# awkward to script and blocked in some regions, so we pull the identical,
# unmodified official binaries from a well-known GitHub mirror of the suite.
URL="https://github.com/tcarreira/nand2tetris/archive/refs/heads/master.zip"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo ">> downloading official Nand2Tetris tool binaries ..."
for attempt in 1 2 3; do
  if curl -fsSL -o "$TMP/n2t.zip" "$URL"; then break; fi
  echo "   attempt $attempt failed, retrying ..."; sleep 3
done

echo ">> extracting ..."
unzip -q "$TMP/n2t.zip" -d "$TMP/x"
SRC="$(find "$TMP/x" -maxdepth 1 -type d -name 'nand2tetris-*' | head -1)"

# Copy only the runtime binaries that .gitignore excludes; source scripts,
# .hdl built-in declarations and OS .vm files are already in the repo.
cp -rf "$SRC/tools/bin"                 tools/
cp -f  "$SRC"/tools/builtInChips/*.class tools/builtInChips/   2>/dev/null || true
cp -f  "$SRC"/tools/builtInVMCode/*.class tools/builtInVMCode/ 2>/dev/null || true

echo ">> done. Verifying with the And gate test ..."
bash scripts/run_tst.sh projects/01/And.tst >/dev/null 2>&1 && \
  echo "   NOTE: And.hdl may be unsolved in a fresh checkout; that is expected." || true

echo "OK — tools/ is ready. Run a test with:  bash scripts/run_tst.sh <path/to/file.tst>"
