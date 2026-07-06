"""VM code writer — Nand2Tetris Project 11. Emits Hack VM commands."""
from __future__ import annotations


ARITH = {
    "+": "add", "-": "sub", "&": "and", "|": "or",
    "<": "lt", ">": "gt", "=": "eq",
}
UNARY = {"-": "neg", "~": "not"}


class VMWriter:
    def __init__(self):
        self.lines: list[str] = []

    def write_push(self, segment: str, index: int):
        self.lines.append(f"push {segment} {index}")

    def write_pop(self, segment: str, index: int):
        self.lines.append(f"pop {segment} {index}")

    def write_arithmetic(self, command: str):
        self.lines.append(command)

    def write_label(self, label: str):
        self.lines.append(f"label {label}")

    def write_goto(self, label: str):
        self.lines.append(f"goto {label}")

    def write_if(self, label: str):
        self.lines.append(f"if-goto {label}")

    def write_call(self, name: str, n_args: int):
        self.lines.append(f"call {name} {n_args}")

    def write_function(self, name: str, n_locals: int):
        self.lines.append(f"function {name} {n_locals}")

    def write_return(self):
        self.lines.append("return")

    def code(self) -> str:
        return "\n".join(self.lines) + "\n"
