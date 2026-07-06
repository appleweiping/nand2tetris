// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/04/Fill.asm

// Runs an infinite loop that listens to the keyboard input.
// When a key is pressed (any key), the program blackens the screen;
// when no key is pressed, the program clears the screen.
//
// The screen memory map is 8192 words starting at SCREEN (16384).
// KBD (24576) is 0 when no key is pressed, non-zero otherwise.

(MAIN)
    @KBD
    D=M              // D = keyboard value
    @BLACK
    D;JNE            // key pressed -> paint black
    @color
    M=0              // color = 0000...0 (white)
    @PAINT
    0;JMP

(BLACK)
    @color
    M=-1             // color = 1111...1 (black)

(PAINT)
    @SCREEN
    D=A
    @addr
    M=D              // addr = SCREEN (start of screen map)

(FILL)
    @KBD
    D=A              // D = 24576 (one past last screen word)
    @addr
    D=D-M            // D = KBD - addr
    @MAIN
    D;JLE            // finished the whole screen -> re-check keyboard

    @color
    D=M              // D = color
    @addr
    A=M              // A = addr
    M=D              // screen[addr] = color

    @addr
    M=M+1            // addr = addr + 1
    @FILL
    0;JMP
