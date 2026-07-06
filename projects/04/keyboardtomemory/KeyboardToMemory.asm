// File name: projects/04/keyboardtomemory/KeyboardToMemory.asm
// Continuously copies the keyboard code into RAM[0], but only when a key is
// actually pressed (KBD != 0). When no key is pressed RAM[0] keeps its value,
// so RAM[0] always holds the most recently pressed key.

(LOOP)
    @KBD
    D=M              // D = keyboard code
    @LOOP
    D;JEQ            // nothing pressed -> keep old RAM[0]
    @R0
    M=D              // RAM[0] = key code
    @LOOP
    0;JMP
