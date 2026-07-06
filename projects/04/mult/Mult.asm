// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/04/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)
//
// Algorithm: R2 = 0; repeat R1 times { R2 += R0 }.
// Adds R0 to the running sum R1 times (grade-school repeated addition).

    @R2
    M=0          // R2 = 0  (product accumulator)

    @i
    M=0          // i = 0   (loop counter)

(LOOP)
    @i
    D=M          // D = i
    @R1
    D=D-M        // D = i - R1
    @END
    D;JGE        // if i >= R1, done

    @R0
    D=M          // D = R0
    @R2
    M=D+M        // R2 = R2 + R0

    @i
    M=M+1        // i = i + 1
    @LOOP
    0;JMP

(END)
    @END
    0;JMP        // infinite loop (halt)
