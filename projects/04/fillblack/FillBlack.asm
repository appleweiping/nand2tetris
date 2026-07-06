// Program: FillBlack.asm
// Description: The screen stays black 
// Puts the whole screen black (writes -1 to every word of the screen map),
// then halts in an infinite loop.

    @SCREEN
    D=A
    @addr
    M=D          // addr = SCREEN

(FILL)
    @KBD
    D=A
    @addr
    D=D-M        // D = KBD - addr
    @END
    D;JLE        // painted the whole screen -> stop

    @addr
    A=M
    M=-1         // screen[addr] = black
    @addr
    M=M+1
    @FILL
    0;JMP

(END)
    @END
    0;JMP
