
. Final test 1: successful assembly
TESTPGM START 0
FIRST   LDA     #5
        STA     RESULT
        CLEAR   X
        COMPR   A,S
        FIX
        LDCH    BUFFER,X
        J       @PTR
        +JSUB   SUB1
        LDA     =C'EOF'
        LTORG
        BASE    PTR
MSG     BYTE    C'HELLO'
CODE    BYTE    X'F1A2'
NUM     WORD    123
RESULT  RESW    1
PTR     WORD    SUB1
BUFFER  RESB    10
SUB1    RSUB
        END     FIRST
