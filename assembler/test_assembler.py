"""Unit tests for the Hack assembler.

Runs the assembler on the Project 6 sample programs and checks the produced
binary against the official Nand2Tetris Assembler's output (generated on the
fly via the Java tool), plus some focused instruction-encoding checks.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from hack_assembler import assemble, _c_instruction, AssemblerError  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
P6 = REPO / "projects" / "06"
TOOLS = REPO / "tools"

PROGRAMS = [
    P6 / "add" / "Add.asm",
    P6 / "max" / "Max.asm",
    P6 / "max" / "MaxL.asm",
    P6 / "rect" / "Rect.asm",
    P6 / "rect" / "RectL.asm",
    P6 / "pong" / "Pong.asm",
    P6 / "pong" / "PongL.asm",
]


def _official_hack(asm: Path, tmp_path: Path) -> list[str] | None:
    """Assemble `asm` with the official Java Assembler; None if tools missing."""
    jars = list((TOOLS / "bin" / "lib").glob("*.jar"))
    if not jars:
        return None
    sep = ";" if sys.platform.startswith("win") else ":"
    cp = sep.join([str(TOOLS / "bin" / "classes")] + [str(j) for j in jars])
    out = tmp_path / (asm.stem + ".hack")
    # The official tool writes <name>.hack next to the source; copy source in.
    work = tmp_path / asm.name
    work.write_text(asm.read_text(encoding="utf-8"), encoding="utf-8")
    subprocess.run(
        ["java", "-classpath", cp, "HackAssemblerMain", str(work)],
        check=True, capture_output=True,
    )
    produced = tmp_path / (asm.stem + ".hack")
    return produced.read_text(encoding="utf-8").split()


# --- instruction-encoding unit checks --------------------------------------

def test_a_instruction_constant():
    assert assemble("@0\n@5\n@32767") == [
        "0000000000000000", "0000000000000101", "0111111111111111"
    ]


def test_c_instruction_encodings():
    assert _c_instruction("D=A") == "1110110000010000"
    assert _c_instruction("D=D+A") == "1110000010010000"
    assert _c_instruction("M=D") == "1110001100001000"
    assert _c_instruction("0;JMP") == "1110101010000111"
    assert _c_instruction("D;JGT") == "1110001100000001"
    assert _c_instruction("MD=D-1") == "1110001110011000"
    assert _c_instruction("AMD=M+1") == "1111110111111000"


def test_dest_order_insensitive():
    assert _c_instruction("MD=D") == _c_instruction("DM=D")


def test_predefined_and_variables():
    # R0..R15, SCREEN, KBD predefined; new symbols start at RAM[16].
    out = assemble("@R0\n@SCREEN\n@KBD\n@i\n@j\n@i")
    assert out[0] == "0000000000000000"       # R0 = 0
    assert out[1] == "0100000000000000"       # SCREEN = 16384
    assert out[2] == "0110000000000000"       # KBD = 24576
    assert out[3] == "0000000000010000"       # i -> 16
    assert out[4] == "0000000000010001"       # j -> 17
    assert out[5] == "0000000000010000"       # i reused -> 16


def test_labels_resolve_to_rom_address():
    src = "(LOOP)\n@LOOP\n@END\n(END)\n@LOOP"
    out = assemble(src)
    assert out == [
        "0000000000000000",  # @LOOP -> 0
        "0000000000000010",  # @END  -> 2
        "0000000000000000",  # @LOOP -> 0
    ]


def test_bad_comp_raises():
    with pytest.raises(AssemblerError):
        _c_instruction("D=Q+7")


# --- end-to-end parity with the official assembler -------------------------

@pytest.mark.parametrize("asm", PROGRAMS, ids=[p.stem for p in PROGRAMS])
def test_matches_official_assembler(asm, tmp_path):
    reference = _official_hack(asm, tmp_path)
    if reference is None:
        pytest.skip("official Assembler jars not downloaded (run scripts/get_tools.sh)")
    mine = assemble(asm.read_text(encoding="utf-8"))
    assert mine == reference
