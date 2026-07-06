// File name: projects/04/numberstomemory/NumbersToMemory.asm
// When a digit key ('0'..'9', codes 48..57) is pressed, stores its numeric
// value (code - 48) in RAM[0]. RAM[0] keeps its value when the key is released.

(LOOP)
    @KBD
    D=M
    @LOOP
    D;JEQ            // no key -> keep RAM[0]

    // D = code; check 48 <= code <= 57
    @48
    D=D-A            // D = code - 48
    @LOOP
    D;JLT            // code < 48 -> ignore
    @9
    D=D-A            // D = code - 48 - 9
    @LOOP
    D;JGT            // code > 57 -> ignore

    // D = code - 57; recover value = D + 9
    @9
    D=D+A            // D = code - 48  (the digit value)
    @R0
    M=D
    @LOOP
    0;JMP
