// This file is inspired on the work done in www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Daniel Pacheco, IST.
// File name: projects/04/adder/Adder.asm
//
// Reads two digit key presses and puts their numeric sum in RAM[0].
//  1. wait until a key is pressed  -> first  = code-48
//  2. wait until the keyboard is released
//  3. wait until a key is pressed  -> RAM[0] = first + (code-48)
// The test presses '3' then '7', expecting RAM[0] = 10.

// --- Phase 1: wait for the first key press ---
(WAIT1)
    @KBD
    D=M
    @WAIT1
    D;JEQ            // no key yet
    @48
    D=D-A            // D = value of first digit (code - 48)
    @first
    M=D              // first = value

// --- Phase 2: wait for release ---
(WAITREL)
    @KBD
    D=M
    @WAITREL
    D;JNE            // still pressed -> wait

// --- Phase 3: wait for the second key press ---
(WAIT2)
    @KBD
    D=M
    @WAIT2
    D;JEQ            // no key yet
    @48
    D=D-A            // D = value of second digit
    @first
    D=D+M            // D = first + second
    @R0
    M=D              // RAM[0] = sum

(END)
    @END
    0;JMP
