"""Unit tests for the Hack VM translator's code generation.

These check the structural invariants of the emitted assembly (stack discipline,
segment addressing, label scoping, call/return protocol). Full behavioural
verification is done end-to-end by scripts/verify_vm.sh, which runs the emitted
.asm through the official CPUEmulator against the course's .cmp files.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from vm_translator import CodeWriter, Parser, translate_command  # noqa: E402


def gen(*vm_lines: str) -> str:
    cw = CodeWriter()
    cw.set_file("Test")
    for op, a1, a2 in Parser("\n".join(vm_lines)).commands:
        translate_command(cw, op, a1, a2)
    return cw.code()


def test_push_constant_pushes_and_bumps_sp():
    asm = gen("push constant 7")
    # value into D, then *SP=D and SP++
    assert "@7" in asm and "D=A" in asm
    assert "@SP\nA=M\nM=D\n@SP\nM=M+1" in asm


def test_add_pops_two_pushes_one():
    asm = gen("add")
    # pop y, then in-place x = x + y on the new top
    assert "@SP\nAM=M-1\nD=M" in asm      # pop y into D
    assert "M=D+M" in asm                  # x = x + y


def test_eq_emits_true_false_branches():
    asm = gen("eq")
    assert "D;JEQ" in asm
    assert "M=-1" in asm and "M=0" in asm  # true=0xFFFF, false=0x0000


def test_pointer_maps_to_this_that():
    assert "@THIS" in gen("push pointer 0")
    assert "@THAT" in gen("pop pointer 1")


def test_static_uses_filename_scope():
    assert "@Test.3" in gen("push static 3")


def test_temp_addresses_from_ram5():
    assert "@5" in gen("push temp 0")
    assert "@12" in gen("pop temp 7")


def test_local_segment_indexes_off_lcl():
    asm = gen("push local 2")
    assert "@LCL" in asm and "A=D+M" in asm


def test_labels_are_function_scoped():
    cw = CodeWriter()
    cw.set_file("Test")
    for op, a1, a2 in Parser("function Foo.bar 0\nlabel LOOP\ngoto LOOP").commands:
        translate_command(cw, op, a1, a2)
    asm = cw.code()
    assert "(Foo.bar$LOOP)" in asm
    assert "@Foo.bar$LOOP\n0;JMP" in asm


def test_call_sets_arg_and_lcl_and_saves_frame():
    asm = gen("call Sys.init 0")
    # saves 5 frame words then repositions ARG and LCL
    assert asm.count("@SP\nA=M\nM=D\n@SP\nM=M+1") >= 5   # ret + LCL/ARG/THIS/THAT
    assert "@ARG\nM=D" in asm
    assert "@LCL\nM=D" in asm
    assert "@Sys.init\n0;JMP" in asm


def test_return_restores_segments_and_jumps():
    asm = gen("return")
    for seg in ("THAT", "THIS", "ARG", "LCL"):
        assert f"@{seg}\nM=D" in asm
    assert "@R14\nA=M\n0;JMP" in asm       # jump to saved return address
