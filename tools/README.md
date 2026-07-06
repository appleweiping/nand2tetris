# Nand2Tetris tool suite

This directory holds the official **Nand2Tetris Software Suite** launchers and
built-in chip / OS declarations. The *binary* parts (the Java `.jar` files and
compiled `.class` built-ins under `bin/`, `builtInChips/`, `builtInVMCode/`) are
**not** committed to git — they belong to nand2tetris.org and are excluded via
`.gitignore`.

## Get the binaries

From the repository root:

```bash
bash scripts/get_tools.sh
```

This downloads the unmodified official suite and drops the jars + compiled
built-ins into place. It needs `curl`, `unzip`, and a JDK (`java` on PATH).

Alternatively, download the suite manually from
<https://www.nand2tetris.org/software> and copy its `tools/bin`,
`tools/builtInChips/*.class` and `tools/builtInVMCode/*.class` here.

## Run a test script headlessly

```bash
bash scripts/run_tst.sh projects/01/And.tst
# -> End of script - Comparison ended successfully
```

`run_tst.sh` picks the right simulator (HardwareSimulator / CPUEmulator /
VMEmulator) from the `.tst` and runs it in batch mode, printing the pass/fail
line. The official `HardwareSimulator.sh/.bat`, `CPUEmulator.*`, `VMEmulator.*`,
`Assembler.*`, `JackCompiler.*` launchers are also present for interactive use.

The suite is distributed by Nisan & Schocken under the terms in
`NAND2TETRIS-LICENSE.txt`; it is referenced here for course use only.
