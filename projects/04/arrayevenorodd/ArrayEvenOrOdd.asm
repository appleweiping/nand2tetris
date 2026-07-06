// This file is inspired on the work done in www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Fábio Dias, IST.
// File name: projects/04/ArrayEvenOrOdd.asm

// for (i=0; i<n-1; i++){ if(i even) arr[i]=i else arr[i]=0 }
// Assuming arr = 200 and n = 10

    @200
    D=A
    @arr
    M=D
    @10
    D=A
    @n
    M=D
    @i
    M=0

(LOOP)
    @i
    D=M
    @n
    D=D-M
    D=D+1
    @END
    D;JGE            // i >= n-1 -> stop

    // compute address arr+i
    @arr
    D=M
    @i
    D=D+M
    @addr
    M=D

    // parity of i: subtract 2 until < 2
    @i
    D=M
    @par
    M=D              // par = i
(PARLOOP)
    @par
    D=M
    @2
    D=D-A            // D = par - 2
    @PARDONE
    D;JLT            // par < 2 -> done
    @par
    M=D              // par -= 2
    @PARLOOP
    0;JMP
(PARDONE)
    @par
    D=M              // D = i mod 2 (0 even, 1 odd)
    @STOREI
    D;JEQ            // even -> store i

    // odd: store 0
    @addr
    A=M
    M=0
    @NEXT
    0;JMP

(STOREI)
    @i
    D=M
    @addr
    A=M
    M=D              // arr[i] = i

(NEXT)
    @i
    M=M+1
    @LOOP
    0;JMP

(END)
    @END
    0;JMP
