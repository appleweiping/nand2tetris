// File name: projects/04/numberspressed/NumbersPressed.asm
// Each time a digit key '0'..'9' (codes 48..57) is pressed, sets RAM[digit]=1,
// where digit = code-48. Values accumulate across presses (never cleared).

(LOOP)
    @KBD
    D=M
    @LOOP
    D;JEQ            // no key

    @48
    D=D-A            // D = code - 48
    @LOOP
    D;JLT            // < '0'
    @9
    D=D-A
    @LOOP
    D;JGT            // > '9'
    @9
    D=D+A            // D = digit (0..9) = RAM address

    @addr
    M=D
    A=M
    M=1              // RAM[digit] = 1
    @LOOP
    0;JMP
