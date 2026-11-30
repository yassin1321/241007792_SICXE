. Final test 3: invalid inputs (one mistake per line)
BAD     START   0
FIRST   LDA     NOWHERE
FIRST   STA     ALPHA
        LDZ     ALPHA
        COMPR   A,Q
        SHIFTL  A,17
        +COMPR  A,S
        LDA     ALPHA+BETA
        LDA     #5000
        LDA     #ALPHA,X
        LDA     FAR
BADHEX  BYTE    X'F'
BADCNT  RESW    ABC
ALPHA   WORD    1
BETA    WORD    99999999
BUF     RESB    3000
FAR     WORD    0
BIG     RESB    1048576
        END     NOPE