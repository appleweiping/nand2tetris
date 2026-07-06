#!/usr/bin/env python3
"""Hack VM translator — translates VM stack-machine code (.vm) into Hack
assembly (.asm). Implements the Nand2Tetris Project 7 (stack arithmetic +
memory access) and Project 8 (branching + functions + bootstrap).

Usage:
    python vm_translator.py Prog.vm      # -> Prog.asm  (no bootstrap)
    python vm_translator.py DirOfVm/     # -> DirOfVm/DirOfVm.asm (with bootstrap)

A directory input is translated into a single .asm named after the directory,
with the standard bootstrap (SP=256; call Sys.init) prepended. A single-file
input emits no bootstrap, matching how the course's single-file .tst scripts
initialise the stack pointer themselves.
"""
from __future__ import annotations

import sys
from pathlib import Path


# Base RAM addresses of the pointer segments.
SEG_BASE = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
# temp occupies RAM[5..12]; pointer 0/1 map to THIS/THAT (RAM[3..4]).
TEMP_BASE = 5

ARITH_BINARY = {
    "add": "M=D+M",
    "sub": "M=M-D",
    "and": "M=D&M",
    "or":  "M=D|M",
}
ARITH_UNARY = {
    "neg": "M=-M",
    "not": "M=!M",
}
ARITH_CMP = {"eq": "JEQ", "gt": "JGT", "lt": "JLT"}


class VMError(ValueError):
    """Raised on malformed VM code."""


class Parser:
    """Cleans a .vm source and yields (command, arg1, arg2) tuples."""

    ARITHMETIC = set(ARITH_BINARY) | set(ARITH_UNARY) | set(ARITH_CMP)

    def __init__(self, text: str):
        self.commands = []
        for raw in text.splitlines():
            line = raw.split("//", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            op = parts[0]
            arg1 = parts[1] if len(parts) > 1 else None
            arg2 = int(parts[2]) if len(parts) > 2 else None
            self.commands.append((op, arg1, arg2))


class CodeWriter:
    """Emits Hack assembly for VM commands."""

    def __init__(self):
        self.out: list[str] = []
        self.file = "Static"      # current .vm file stem (for static vars)
        self.func = "null"        # current function (for label scoping)
        self._label_id = 0

    # -- helpers ------------------------------------------------------------
    def _emit(self, *lines: str):
        self.out.extend(lines)

    def _uid(self) -> int:
        self._label_id += 1
        return self._label_id

    def _push_d(self):
        """Push D onto the stack: *SP = D; SP++."""
        self._emit("@SP", "A=M", "M=D", "@SP", "M=M+1")

    def _pop_d(self):
        """Pop the top of stack into D: SP--; D = *SP."""
        self._emit("@SP", "AM=M-1", "D=M")

    # -- public API ---------------------------------------------------------
    def set_file(self, stem: str):
        self.file = stem

    def write_bootstrap(self):
        self._emit("// bootstrap: SP=256; call Sys.init 0")
        self._emit("@256", "D=A", "@SP", "M=D")
        self.write_call("Sys.init", 0)

    def write_arithmetic(self, op: str):
        self._emit(f"// {op}")
        if op in ARITH_BINARY:
            # pop y into D, then operate on x (now top) in place.
            self._emit("@SP", "AM=M-1", "D=M", "@SP", "A=M-1", ARITH_BINARY[op])
        elif op in ARITH_UNARY:
            self._emit("@SP", "A=M-1", ARITH_UNARY[op])
        elif op in ARITH_CMP:
            n = self._uid()
            jump = ARITH_CMP[op]
            true_lbl, end_lbl = f"CMP_TRUE_{n}", f"CMP_END_{n}"
            self._emit(
                "@SP", "AM=M-1", "D=M",       # D = y
                "@SP", "A=M-1", "D=M-D",      # D = x - y
                f"@{true_lbl}", f"D;{jump}",  # if condition holds -> true
                "@SP", "A=M-1", "M=0",        # false -> 0x0000
                f"@{end_lbl}", "0;JMP",
                f"({true_lbl})",
                "@SP", "A=M-1", "M=-1",       # true -> 0xFFFF
                f"({end_lbl})",
            )
        else:
            raise VMError(f"unknown arithmetic op: {op}")

    def write_push(self, segment: str, index: int):
        self._emit(f"// push {segment} {index}")
        if segment == "constant":
            self._emit(f"@{index}", "D=A")
            self._push_d()
        elif segment in SEG_BASE:
            base = SEG_BASE[segment]
            self._emit(f"@{index}", "D=A", f"@{base}", "A=D+M", "D=M")
            self._push_d()
        elif segment == "temp":
            self._emit(f"@{TEMP_BASE + index}", "D=M")
            self._push_d()
        elif segment == "pointer":
            self._emit(f"@{'THIS' if index == 0 else 'THAT'}", "D=M")
            self._push_d()
        elif segment == "static":
            self._emit(f"@{self.file}.{index}", "D=M")
            self._push_d()
        else:
            raise VMError(f"unknown push segment: {segment}")

    def write_pop(self, segment: str, index: int):
        self._emit(f"// pop {segment} {index}")
        if segment in SEG_BASE:
            base = SEG_BASE[segment]
            # addr = base + index (stashed in R13), then *addr = popped value.
            self._emit(
                f"@{index}", "D=A", f"@{base}", "D=D+M", "@R13", "M=D",
            )
            self._pop_d()
            self._emit("@R13", "A=M", "M=D")
        elif segment == "temp":
            self._pop_d()
            self._emit(f"@{TEMP_BASE + index}", "M=D")
        elif segment == "pointer":
            self._pop_d()
            self._emit(f"@{'THIS' if index == 0 else 'THAT'}", "M=D")
        elif segment == "static":
            self._pop_d()
            self._emit(f"@{self.file}.{index}", "M=D")
        elif segment == "constant":
            raise VMError("cannot pop to constant")
        else:
            raise VMError(f"unknown pop segment: {segment}")

    # -- branching (Project 8) ---------------------------------------------
    def _scoped(self, label: str) -> str:
        return f"{self.func}${label}"

    def write_label(self, label: str):
        self._emit(f"// label {label}", f"({self._scoped(label)})")

    def write_goto(self, label: str):
        self._emit(f"// goto {label}", f"@{self._scoped(label)}", "0;JMP")

    def write_if(self, label: str):
        self._emit(f"// if-goto {label}")
        self._pop_d()
        self._emit(f"@{self._scoped(label)}", "D;JNE")

    # -- functions (Project 8) ---------------------------------------------
    def write_function(self, name: str, nlocals: int):
        self.func = name
        self._emit(f"// function {name} {nlocals}", f"({name})")
        # Initialise nlocals locals to 0 by pushing 0 that many times.
        for _ in range(nlocals):
            self._emit("@SP", "A=M", "M=0", "@SP", "M=M+1")

    def write_call(self, name: str, nargs: int):
        ret = f"{name}$ret.{self._uid()}"
        self._emit(f"// call {name} {nargs}")
        # push return address
        self._emit(f"@{ret}", "D=A")
        self._push_d()
        # push LCL, ARG, THIS, THAT
        for base in ("LCL", "ARG", "THIS", "THAT"):
            self._emit(f"@{base}", "D=M")
            self._push_d()
        # ARG = SP - nargs - 5
        self._emit("@SP", "D=M", f"@{nargs + 5}", "D=D-A", "@ARG", "M=D")
        # LCL = SP
        self._emit("@SP", "D=M", "@LCL", "M=D")
        # goto function; declare return label
        self._emit(f"@{name}", "0;JMP", f"({ret})")

    def write_return(self):
        self._emit("// return")
        # frame (R13) = LCL ; retAddr (R14) = *(frame-5)
        self._emit("@LCL", "D=M", "@R13", "M=D")
        self._emit("@5", "A=D-A", "D=M", "@R14", "M=D")
        # *ARG = pop()  (put return value where the caller expects it)
        self._pop_d()
        self._emit("@ARG", "A=M", "M=D")
        # SP = ARG + 1
        self._emit("@ARG", "D=M+1", "@SP", "M=D")
        # restore THAT, THIS, ARG, LCL from the saved frame
        for i, base in enumerate(("THAT", "THIS", "ARG", "LCL"), start=1):
            self._emit("@R13", "D=M", f"@{i}", "A=D-A", "D=M", f"@{base}", "M=D")
        # goto retAddr
        self._emit("@R14", "A=M", "0;JMP")

    def code(self) -> str:
        return "\n".join(self.out) + "\n"


def translate_command(cw: CodeWriter, op: str, a1, a2):
    if op in Parser.ARITHMETIC:
        cw.write_arithmetic(op)
    elif op == "push":
        cw.write_push(a1, a2)
    elif op == "pop":
        cw.write_pop(a1, a2)
    elif op == "label":
        cw.write_label(a1)
    elif op == "goto":
        cw.write_goto(a1)
    elif op == "if-goto":
        cw.write_if(a1)
    elif op == "function":
        cw.write_function(a1, a2)
    elif op == "call":
        cw.write_call(a1, a2)
    elif op == "return":
        cw.write_return()
    else:
        raise VMError(f"unknown VM command: {op}")


def translate(source: Path, bootstrap: bool = True) -> Path:
    """Translate a .vm file or a directory of .vm files into one .asm file.

    `bootstrap` only applies to directory input; when True the standard
    SP=256; call Sys.init prologue is emitted. Single-file input never emits
    bootstrap (the single-file .tst scripts initialise SP themselves).
    """
    source = Path(source)
    cw = CodeWriter()

    if source.is_dir():
        vm_files = sorted(source.glob("*.vm"))
        if not vm_files:
            raise VMError(f"no .vm files in {source}")
        out_path = source / (source.name + ".asm")
        if bootstrap:
            cw.write_bootstrap()
        for vm in vm_files:
            cw.set_file(vm.stem)
            for op, a1, a2 in Parser(vm.read_text(encoding="utf-8")).commands:
                translate_command(cw, op, a1, a2)
    else:
        out_path = source.with_suffix(".asm")
        cw.set_file(source.stem)
        for op, a1, a2 in Parser(source.read_text(encoding="utf-8")).commands:
            translate_command(cw, op, a1, a2)

    out_path.write_text(cw.code(), encoding="utf-8")
    return out_path


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    args = list(argv)
    bootstrap = True
    if "--no-bootstrap" in args:
        bootstrap = False
        args.remove("--no-bootstrap")
    out = translate(Path(args[0]), bootstrap=bootstrap)
    print(f"translated {args[0]} -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
