"""Jack symbol table — Nand2Tetris Project 11.

Two nested scopes: class-level (static / field) and subroutine-level
(argument / var). Each identifier maps to a (type, kind, index) triple; the
index counts per kind within its scope.
"""
from __future__ import annotations

from dataclasses import dataclass


# VM segment names per kind.
KIND_SEGMENT = {
    "static": "static",
    "field": "this",
    "arg": "argument",
    "var": "local",
}


@dataclass
class Symbol:
    type: str
    kind: str   # "static" | "field" | "arg" | "var"
    index: int


class SymbolTable:
    def __init__(self):
        self._class: dict[str, Symbol] = {}
        self._sub: dict[str, Symbol] = {}
        self._counts = {"static": 0, "field": 0, "arg": 0, "var": 0}

    def start_subroutine(self):
        self._sub = {}
        self._counts["arg"] = 0
        self._counts["var"] = 0

    def define(self, name: str, type_: str, kind: str):
        idx = self._counts[kind]
        self._counts[kind] += 1
        sym = Symbol(type_, kind, idx)
        if kind in ("static", "field"):
            self._class[name] = sym
        else:
            self._sub[name] = sym

    def var_count(self, kind: str) -> int:
        return self._counts[kind]

    def _lookup(self, name: str) -> Symbol | None:
        return self._sub.get(name) or self._class.get(name)

    def kind_of(self, name: str) -> str | None:
        s = self._lookup(name)
        return s.kind if s else None

    def type_of(self, name: str) -> str | None:
        s = self._lookup(name)
        return s.type if s else None

    def index_of(self, name: str) -> int | None:
        s = self._lookup(name)
        return s.index if s else None

    def segment_of(self, name: str) -> str | None:
        s = self._lookup(name)
        return KIND_SEGMENT[s.kind] if s else None

    def has(self, name: str) -> bool:
        return self._lookup(name) is not None
