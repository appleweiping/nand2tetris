// This file is inspired on the work done in www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// File name: projects/04/fillupanddown/FillUpAndDown.asm
//
// Reacts to the keyboard:
//   up   key (131) -> TOP half of the screen black, bottom white
//   down key (133) -> BOTTOM half of the screen black, top white
//   any other key  -> WHOLE screen black
//   no key         -> WHOLE screen white
//
// Each pass rewrites EVERY screen word to its target colour (black/white) so
// the steady state is stable no matter when the test samples the screen.
// Screen = 8192 words, SCREEN..SCREEN+8191. Halfway word = SCREEN + 4096.

(MAIN)
    @SCREEN
    D=A
    @addr
    M=D              // addr = SCREEN

(SCAN)
    // stop when addr reaches KBD (one past the last screen word)
    @KBD
    D=A
    @addr
    D=D-M
    @MAIN
    D;JLE            // whole screen written -> restart

    // Determine this word's colour based on the current key.
    @KBD
    D=M
    @WHITEWORD
    D;JEQ            // no key -> white

    // up key (131)?
    @131
    D=D-A
    @UPWORD
    D;JEQ

    @KBD
    D=M
    @133
    D=D-A
    @DOWNWORD
    D;JEQ

    // any other key -> black
    @BLACKWORD
    0;JMP

(UPWORD)
    // black if addr is in the top half (addr < SCREEN+4096), else white
    @SCREEN
    D=A
    @4096
    D=D+A            // D = SCREEN + 4096 (first word of bottom half)
    @addr
    D=D-M            // D = (SCREEN+4096) - addr
    @BLACKWORD
    D;JGT            // addr < SCREEN+4096 -> top half -> black
    @WHITEWORD
    0;JMP

(DOWNWORD)
    // black if addr is in the bottom half (addr >= SCREEN+4096), else white
    @SCREEN
    D=A
    @4096
    D=D+A            // D = SCREEN + 4096
    @addr
    D=D-M            // D = (SCREEN+4096) - addr
    @BLACKWORD
    D;JLE            // addr >= SCREEN+4096 -> bottom half -> black
    @WHITEWORD
    0;JMP

(BLACKWORD)
    @addr
    A=M
    M=-1
    @NEXT
    0;JMP

(WHITEWORD)
    @addr
    A=M
    M=0

(NEXT)
    @addr
    M=M+1
    @SCAN
    0;JMP
