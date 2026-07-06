// This file is inspired on the work done in www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Fábio Dias, IST.
// File name: projects/04/Array.asm

// Implements the following pseudo-code
// for (i=0; i<n-1; i++){
// 	arr[i] = i
// }
// Assuming arr = 200 and n = 10

    @200
    D=A
    @arr
    M=D          // arr = 200

    @10
    D=A
    @n
    M=D          // n = 10

    @i
    M=0          // i = 0

(LOOP)
    @i
    D=M
    @n
    D=D-M
    D=D+1        // D = i - (n-1) = i - n + 1
    @END
    D;JGE        // if i >= n-1, stop

    @arr
    D=M
    @i
    D=D+M        // D = arr + i (address)
    @addr
    M=D
    @i
    D=M          // D = i (value to store)
    @addr
    A=M
    M=D          // arr[i] = i

    @i
    M=M+1
    @LOOP
    0;JMP

(END)
    @END
    0;JMP
