# Nand2Tetris — Building a Modern Computer from NAND Gates Up

> A complete, from-scratch build of the Hack computer and its software stack —
> logic gates → ALU → CPU → assembler → VM translator → Jack compiler → OS — an
> independent implementation of **The Elements of Computing Systems (nand2tetris)**
> by Noam Nisan and Shimon Schocken, part of a [csdiy.wiki](https://csdiy.wiki/)
> full-catalog build.

![status](https://img.shields.io/badge/status-complete-brightgreen)
![projects](https://img.shields.io/badge/projects-12%2F12-brightgreen)
![HDL](https://img.shields.io/badge/HDL-informational)
![Python](https://img.shields.io/badge/Python-3.11-informational)
![Jack](https://img.shields.io/badge/Jack-OS-informational)
![license](https://img.shields.io/badge/license-MIT-blue)

## Overview

Nand2Tetris builds a working general-purpose computer, the **Hack** platform,
starting from a single primitive — the NAND gate — and climbing all the way to a
running operating system and high-level language. This repository contains real,
verified implementations of **all 12 projects**:

- **Hardware (P1–P5):** every chip described in HDL — logic gates, adders and the
  ALU, sequential memory (registers, RAM, program counter), and finally the CPU,
  memory system, and complete Computer, all wired from the gates built in earlier
  projects.
- **Software (P6–P8):** a two-pass Hack **assembler** and a full **VM translator**
  (stack arithmetic, memory segments, branching, functions), both in Python.
- **Compiler (P9–P11):** an original Jack program plus a complete **Jack compiler**
  — tokenizer, recursive-descent parser (P10 syntax analyzer → XML) and code
  generator (P11 → VM code).
- **OS (P12):** the entire **Hack operating system** written in Jack — `Memory`,
  `Math`, `Array`, `String`, `Sys`, `Screen`, `Keyboard`, `Output`.

Every project is verified with the course's **own test scripts** run headlessly
through the official `HardwareSimulator`, `CPUEmulator` and `VMEmulator`; each
comparison ends in "Comparison ended successfully". Captured logs live in
[`results/`](results/).

## Results (measured on this machine — Windows 11, JDK 21, CPU only)

| # | Project | What it implements | Verified result |
|---|---|---|---|
| 1 | Boolean Logic | Not, And, Or, Xor, Mux/DMux, multi-way & 16-bit variants | **15/15** `.tst` pass (HardwareSimulator) |
| 2 | Boolean Arithmetic | HalfAdder, FullAdder, Add16, Inc16, **ALU** | **7/7** `.tst` pass |
| 3 | Sequential Logic | Bit, Register, PC, RAM8…RAM16K | **8/8** `.tst` pass |
| 4 | Machine Language | Mult, Fill and 10 more Hack asm programs | **12/12** `.tst` pass (CPUEmulator) |
| 5 | Computer Architecture | **CPU**, Memory, Computer | **11/11** `.tst` pass (1 interactive keyboard test skipped) |
| 6 | Assembler | Two-pass Hack assembler (Python) | **13/13** pytest; assembles Add…Pong **byte-for-byte** identical to the official assembler |
| 7 | VM I | Stack arithmetic + memory access | **5/5** VMEmulator `.tst` pass |
| 8 | VM II | Program flow + function calls | **6/6** VMEmulator `.tst` pass |
| 9 | High-Level Language | Original Jack app: prime sieve | VMEmulator: RAM[8000..8004] = 25,1,0,1,0 ✓ |
| 10 | Compiler I (Syntax Analyzer) | Tokenizer + parser → parse-tree XML | **14/14** TextComparer matches reference XML |
| 11 | Compiler II (Code Gen) | Jack → VM code generator | 6/6 official programs compile; `CompilerTest` RAM[8000..8009] all correct ✓ |
| 12 | Operating System | 8 OS classes in Jack | **4/4** automated OS tests pass (Array, Memory, Math, String) |

**Total: 12/12 projects, ~110 official test scripts / unit tests passing.**

Sample of the deterministic evidence — the Project-12 `MathTest`, run against
**our** `Math.jack` compiled by **our** own compiler, in the official VMEmulator:

```
|RAM[8000]|RAM[8001]|RAM[8002]|RAM[8003]|RAM[8004]|RAM[8005]|RAM[8006]|RAM[8007]|RAM[8008]|RAM[8009]|RAM[8010]|RAM[8011]|RAM[8012]|RAM[8013]|
|       6 |    -180 |  -18000 |  -18000 |       0 |       3 |   -3000 |       0 |       3 |     181 |     123 |     123 |      27 |   32767 |
End of script - Comparison ended successfully
```

(6, −180, −18000, … verify multiply; 3, −3000, 0 verify divide; 3, 181 verify
`sqrt`; 123, 123, 27, 32767 verify min/max/abs.)

## Implemented assignments

- [x] **Project 1 — Boolean Logic** — 15 combinational chips from NAND up.
- [x] **Project 2 — Boolean Arithmetic** — adders and the 18-function ALU.
- [x] **Project 3 — Sequential Logic** — flip-flop, registers, RAM hierarchy, PC.
- [x] **Project 4 — Machine Language** — Mult, Fill and 10 more Hack asm programs.
- [x] **Project 5 — Computer Architecture** — CPU, Memory map, full Computer.
- [x] **Project 6 — Assembler** — two-pass Hack assembler (Python), symbol table.
- [x] **Project 7 — VM Translator I** — stack arithmetic + memory-segment access.
- [x] **Project 8 — VM Translator II** — branching, functions, bootstrap, statics.
- [x] **Project 9 — High-Level Language** — original Jack app (prime sieve).
- [x] **Project 10 — Compiler I** — tokenizer + recursive-descent parser → XML.
- [x] **Project 11 — Compiler II** — Jack → VM code generation with symbol tables.
- [x] **Project 12 — Operating System** — Memory, Math, Array, String, Sys, Screen,
      Keyboard, Output, all in Jack.

## Project structure

```
nand2tetris/
├── projects/            # P0–P13 — HDL chips, asm/VM programs, Jack sources & OS
│   ├── 01..05/          #   HDL implementations (*.hdl)
│   ├── 04/, 06/         #   Hack machine-language programs
│   ├── 07/, 08/         #   VM test programs (*.vm) + generated *.asm
│   ├── 09/, 11/         #   Jack programs (compiled to *.vm on demand)
│   ├── 10/              #   Jack analyzer test sets + reference XML
│   └── 12/              #   The Hack OS (8 *.jack classes) + tests
├── assembler/           # P6  — Hack assembler (Python) + pytest suite
├── vm_translator/       # P7/8 — VM-to-Hack translator (Python) + pytest suite
├── jack_compiler/       # P10/11 — tokenizer, parser, code generator (Python)
├── scripts/             # headless test runners + per-project verifiers
├── tools/               # official simulator launchers (jars downloaded on demand)
└── results/             # captured pass logs, one per project
```

## How to run

The Java tool suite (simulators) is **not** redistributed here. Download it once:

```bash
bash scripts/get_tools.sh          # fetches the official nand2tetris tools into tools/
```

Then verify any project (JDK 21 on PATH; Python 3.11 for the P6/7/10/11/12 drivers):

```bash
# Hardware / asm / VM projects — auto-selects the right simulator per .tst:
bash scripts/run_project.sh projects/01     # 15/15
bash scripts/run_project.sh projects/05     # 11/11

# Software projects (Python):
python -m pytest assembler/       -q         # P6  — 13 passed
python -m pytest vm_translator/   -q         # P7/8 unit tests

# Compiler & OS (use the shared csdiy venv, Python 3.11):
#   D:\Project\_csdiy\.venv-ml\Scripts\python.exe
bash scripts/verify_p10.sh                   # P10 — 14/14 XML match reference
bash scripts/verify_p11.sh                   # P11 — programs compile + RAM check
bash scripts/verify_p12.sh                   # P12 — 4/4 OS tests

# Compile any Jack program with the compiler:
python jack_compiler/jack_compiler.py projects/11/Square     # -> *.vm
python jack_compiler/jack_compiler.py projects/10/Square/Main.jack --xml
```

## Verification

- **P1–P5 (hardware):** each chip's official `.tst` script is loaded into
  `HardwareSimulator`/`CPUEmulator` and compared against the shipped `.cmp` golden
  file. Interactive keyboard/manual tests (which spin on real input) are skipped
  and marked as such. Logs: `results/project01..05_*.txt`.
- **P6 (assembler):** `pytest` — encoding unit tests plus a golden test asserting
  our output is **byte-for-byte identical** to the official assembler for all 7
  supplied programs (Add, Max, MaxL, Rect, RectL, Pong ≈27 k instructions, PongL).
- **P7/P8 (VM):** the 11 official VM `.tst` scripts run in the `VMEmulator`, all
  "ended successfully". Log: `results/project07_08_vm_translator.txt`.
- **P9:** an original prime-sieve Jack app, compiled and checked headlessly
  (RAM[8000..8004] = 25,1,0,1,0). Log: `results/project09_jack_program.txt`.
- **P10:** our tokenizer/parser output is diffed with the official `TextComparer`
  against the reference `*T.xml`/`*.xml` for all three test sets — 14/14 match.
- **P11:** all six official programs compile; an original `CompilerTest` harness
  exercises arithmetic, arrays, objects/methods, static vars, `String`, bitwise
  ops and nested calls, poking results into `RAM[8000..8009]` that the VMEmulator
  verifies. Log: `results/project11_jack_compiler.txt`.
- **P12:** our full OS stack (all 8 classes) is compiled by **our** compiler and
  run together in the VMEmulator against the official `ArrayTest`, `MemoryTest`,
  `MathTest` and an original `StringVerify` harness — 4/4 "ended successfully".
  The GUI-only visual tests (Output/Screen/Keyboard rendering) compile cleanly and
  are listed as such. Log: `results/project12_hack_os.txt`.

## Tech stack

- **HDL** — the nand2tetris hardware description language (Projects 1–5).
- **Hack assembly & VM code** — the platform's low-level languages (Projects 4–8).
- **Python 3.11** — the assembler, VM translator, and Jack compiler tooling.
- **Jack** — the platform's high-level OO language (Projects 9–12, incl. the OS).
- **Java (JDK 21)** — runs the official HardwareSimulator / CPUEmulator / VMEmulator.

## Key ideas / what I learned

- How a CPU is literally *built* from a single NAND gate: multiplexing, two's
  complement arithmetic, and an ALU whose 18 functions fall out of six control bits.
- The fetch-decode-execute cycle realized in HDL — instruction decoding, the
  A/D registers, jump logic, and a memory map that unifies RAM, screen and keyboard.
- Compilation as a pipeline: assembler (symbolic → binary) → VM translator (stack
  machine → assembly) → Jack compiler (OO language → stack VM), each layer a clean
  contract for the next.
- Writing a compiler by hand: tokenizing, recursive-descent parsing to a grammar,
  a two-scope symbol table, and code generation for expressions, arrays, method
  dispatch, `this`, and object construction/destruction.
- Implementing an OS from nothing: a heap allocator with a free list, software
  multiply/divide/sqrt, a bitmap font renderer, and line/circle rasterization.

## Credits & license

Based on the projects of **Nand2Tetris — The Elements of Computing Systems** by
Noam Nisan and Shimon Schocken (nand2tetris.org, MIT Press). This repository is an
independent educational reimplementation; all course materials, skeleton files,
test scripts, and the tool suite belong to their original authors and are used
here for learning. Original code in this repo is released under the
[MIT License](LICENSE).
