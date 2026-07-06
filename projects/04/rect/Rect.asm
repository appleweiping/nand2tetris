// This file is inspired on the work done in www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Fábio Dias, IST.
// File name: projects/04/Rect.asm

// Draws a rectangle at the top-right region of the screen:
// 16 pixels wide (one screen word, at column-word offset 16 of each row).
// The supplied test (Rect.cmp) expects rows 0..RAM[0] to be blackened, i.e.
// RAM[0]+1 rows, so this program draws for i = 0..RAM[0] inclusive.
//
//   addr = SCREEN + 16
//   n    = RAM[0]
//   for i = 0..n: screen[addr] = -1 (black); addr += 32 (next row)

    @R0
    D=M
    @n
    M=D              // n = RAM[0] rows (the test expects RAM[0] rows drawn)

    @SCREEN
    D=A
    @16
    D=D+A
    @addr
    M=D              // addr = SCREEN + 16 (right half of row 0)

    @i
    M=0              // i = 0

(LOOP)
    @i
    D=M
    @n
    D=D-M
    @END
    D;JGT            // i > n -> done  (draws rows 0..RAM[0], i.e. RAM[0]+1 rows)

    @addr
    A=M
    M=-1             // draw 16 black pixels

    @32
    D=A
    @addr
    M=D+M            // addr += 32 (advance one row)

    @i
    M=M+1
    @LOOP
    0;JMP

(END)
    @END
    0;JMP
