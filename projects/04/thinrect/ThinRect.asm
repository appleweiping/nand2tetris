// This file is inspired on the work done in www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Daniel Pacheco, IST.
// File name: projects/04/thinrect/ThinRect.asm

// Draws a thin rectangle on the left side of the screen:
// 8 pixels wide (value 255 = 0000000011111111 in a screen word),
// and RAM[0] pixels high, starting at the top-left corner.
//
//   addr = SCREEN
//   n    = RAM[0]
//   repeat n rows: screen[addr] = 255; addr += 32

    @R0
    D=M
    @n
    M=D              // n = RAM[0]

    @SCREEN
    D=A
    @addr
    M=D              // addr = SCREEN

    @i
    M=0

(LOOP)
    @i
    D=M
    @n
    D=D-M
    @END
    D;JGE            // i >= n -> done

    @255
    D=A
    @addr
    A=M
    M=D              // screen[addr] = 255 (left-most 8 pixels)

    @32
    D=A
    @addr
    M=D+M            // addr += 32

    @i
    M=M+1
    @LOOP
    0;JMP

(END)
    @END
    0;JMP
