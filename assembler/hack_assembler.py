#!/usr/bin/env python3
"""Hack assembler — translates Hack assembly (.asm) into 16-bit binary (.hack).

Implements the Nand2Tetris Project 6 specification: a full two-pass assembler
with symbol resolution for labels and variables.

Usage:
    python hack_assembler.py Prog.asm            # writes Prog.hack next to it
    python hack_assembler.py Prog.asm -o out.hack

The Hack instruction set:
  * A-instruction  @value        ->  0vvvvvvvvvvvvvvv        (15-bit value)
  * C-instruction  dest=comp;jump ->  111 a c1..c6 d1d2d3 j1j2j3
"""
from __future__ import annotations

import sys
from pathlib import Path


# --- comp / dest / jump binary translation tables --------------------------

COMP = {
    # a == 0 (the ALU operates on A)
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "!D":  "0001101",
    "!A":  "0110001", "-D":  "0001111", "-A":  "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    # a == 1 (the ALU operates on M = RAM[A])
    "M":   "1110000", "!M":  "1110001", "-M":  "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101",
}

# dest is any subset of {A, D, M}; accept the operands in any written order.
_DEST_BITS = {"A": "100", "D": "010", "M": "001"}

JUMP = {
    None:  "000", "":    "000", "JGT": "001", "JEQ": "010",
    "JGE": "011", "JLT": "100", "JNE": "101", "JLE": "110",
    "JMP": "111",
}

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576,
    **{f"R{i}": i for i in range(16)},
}

VAR_BASE = 16  # variables are allocated from RAM[16] upward


class AssemblerError(ValueError):
    """Raised on malformed Hack assembly."""


def _strip(line: str) -> str:
    """Remove any inline `//` comment and surrounding whitespace."""
    idx = line.find("//")
    if idx != -1:
        line = line[:idx]
    return line.strip()


def _dest_bits(dest: str | None) -> str:
    """Return the 3-bit dest field for a destination like 'M', 'MD', 'AMD'."""
    if not dest:
        return "000"
    a = d = m = 0
    for ch in dest:
        if ch == "A":
            a = 1
        elif ch == "D":
            d = 1
        elif ch == "M":
            m = 1
        else:
            raise AssemblerError(f"unknown dest register {ch!r} in {dest!r}")
    return f"{a}{d}{m}"


def _c_instruction(line: str) -> str:
    """Translate one C-instruction `dest=comp;jump` to a 16-bit binary string."""
    dest, comp, jump = None, line, None
    if "=" in comp:
        dest, comp = comp.split("=", 1)
        dest = dest.strip()
    if ";" in comp:
        comp, jump = comp.split(";", 1)
        jump = jump.strip()
    comp = comp.strip()

    if comp not in COMP:
        raise AssemblerError(f"unknown comp {comp!r} in {line!r}")
    if jump not in JUMP:
        raise AssemblerError(f"unknown jump {jump!r} in {line!r}")
    return "111" + COMP[comp] + _dest_bits(dest) + JUMP[jump]


def assemble(text: str) -> list[str]:
    """Assemble Hack assembly source into a list of 16-bit binary strings."""
    lines = [s for s in (_strip(l) for l in text.splitlines()) if s]
    symbols = dict(PREDEFINED)

    # Pass 1: bind each label (Xxx) to the ROM address of the following instr.
    rom_addr = 0
    for line in lines:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1].strip()
            if not label:
                raise AssemblerError("empty label ()")
            if label in symbols and label not in PREDEFINED and symbols[label] != rom_addr:
                raise AssemblerError(f"duplicate label {label!r}")
            symbols[label] = rom_addr
        else:
            rom_addr += 1

    # Pass 2: emit binary, allocating new variables from RAM[16] upward.
    out: list[str] = []
    next_var = VAR_BASE
    for line in lines:
        if line.startswith("(") and line.endswith(")"):
            continue  # label declaration emits no code
        if line.startswith("@"):
            sym = line[1:].strip()
            if sym.isdigit():
                value = int(sym)
            elif sym in symbols:
                value = symbols[sym]
            else:
                symbols[sym] = next_var
                value = next_var
                next_var += 1
            if not 0 <= value < 32768:
                raise AssemblerError(f"A-instruction value out of range: {sym}")
            out.append(f"0{value:015b}")
        else:
            out.append(_c_instruction(line))
    return out


def assemble_file(src: Path, dst: Path | None = None) -> Path:
    src = Path(src)
    dst = Path(dst) if dst else src.with_suffix(".hack")
    binary = assemble(src.read_text(encoding="utf-8"))
    dst.write_text("\n".join(binary) + "\n", encoding="utf-8")
    return dst


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    src = argv[0]
    dst = argv[2] if len(argv) >= 3 and argv[1] == "-o" else None
    out = assemble_file(src, dst)
    print(f"assembled {src} -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
