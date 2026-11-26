. Developmental test 3: Pass 1 errors
. Expected errors:
.   line 10 duplicate label 'LOOP'
.   line 11 invalid operation 'LDZ'
.   line 12 '+' (format 4) is not allowed with COMPR
.   line 13 invalid RESW count 'ABC'
.   line 14 malformed BYTE constant X'F'
PROG    START   1000
LOOP    LDA     ZERO
LOOP    STA     ZERO
        LDZ     ZERO
        +COMPR  A,B
BUF     RESW    ABC
ODD     BYTE    X'F'
EOF     BYTE    C'EOF'
ZERO    WORD    0
        END     LOOP
