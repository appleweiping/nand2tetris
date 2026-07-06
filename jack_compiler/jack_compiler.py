#!/usr/bin/env python3
"""Jack compiler CLI — Nand2Tetris Projects 10 & 11.

Compiles a Jack source file or a directory of them:
    python jack_compiler.py Prog.jack          # -> Prog.vm
    python jack_compiler.py MyDir/             # -> MyDir/*.vm
    python jack_compiler.py Prog.jack --xml    # -> Prog.xml (Project-10 parse tree)
    python jack_compiler.py Prog.jack --tokens # -> ProgT.xml (Project-10 tokens)
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tokenizer import tokens_to_xml
from compilation_engine import compile_to_xml, compile_to_vm


def _compile_one(jack: Path, mode: str) -> Path:
    src = jack.read_text(encoding="utf-8")
    if mode == "tokens":
        out = jack.with_name(jack.stem + "T.xml")
        out.write_text(tokens_to_xml(src), encoding="utf-8")
    elif mode == "xml":
        out = jack.with_suffix(".xml")
        out.write_text(compile_to_xml(src), encoding="utf-8")
    else:  # vm
        out = jack.with_suffix(".vm")
        out.write_text(compile_to_vm(src), encoding="utf-8")
    return out


def compile_path(path: Path, mode: str = "vm") -> list[Path]:
    path = Path(path)
    jacks = sorted(path.glob("*.jack")) if path.is_dir() else [path]
    if not jacks:
        raise SystemExit(f"no .jack files in {path}")
    return [_compile_one(j, mode) for j in jacks]


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    mode = "vm"
    args = list(argv)
    if "--xml" in args:
        mode = "xml"; args.remove("--xml")
    if "--tokens" in args:
        mode = "tokens"; args.remove("--tokens")
    outs = compile_path(Path(args[0]), mode)
    for o in outs:
        print(f"wrote {o}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
