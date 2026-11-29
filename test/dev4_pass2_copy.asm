. Developmental test 4: Pass 2 encoding
. The COPY program from Chapter 2 of the textbook (Figure 2.5).
. Checks PC-relative, base-relative, immediate, indirect, indexed,
. format 2 (CLEAR, COMPR, TIXR) and format 4 (+JSUB, +LDT).
. Expected object code is the one printed in the textbook, e.g.
.   STL RETADR = 17202D   J CLOOP = 3F2FEC   STCH BUFFER,X = 57C003
.   +LDT #4096 = 75101000   STX LENGTH = 134000 (base-relative)
. Expected program length = 001077
COPY    START   0
FIRST   STL     RETADR
        LDB     #LENGTH
        BASE    LENGTH
CLOOP   +JSUB   RDREC
        LDA     LENGTH
        COMP    #0
        JEQ     ENDFIL
        +JSUB   WRREC
        J       CLOOP
ENDFIL  LDA     EOF
        STA     BUFFER
        LDA     #3
        STA     LENGTH
        +JSUB   WRREC
        J       @RETADR
EOF     BYTE    C'EOF'
RETADR  RESW    1
LENGTH  RESW    1
BUFFER  RESB    4096
.
.       SUBROUTINE TO READ RECORD INTO BUFFER
.
RDREC   CLEAR   X
        CLEAR   A
        CLEAR   S
        +LDT    #4096
RLOOP   TD      INPUT
        JEQ     RLOOP
        RD      INPUT
        COMPR   A,S
        JEQ     EXIT
        STCH    BUFFER,X
        TIXR    T
        JLT     RLOOP
EXIT    STX     LENGTH
        RSUB
INPUT   BYTE    X'F1'
.
.       SUBROUTINE TO WRITE RECORD FROM BUFFER
.
WRREC   CLEAR   X
        LDT     LENGTH
WLOOP   TD      OUTPUT
        JEQ     WLOOP
        LDCH    BUFFER,X
        WD      OUTPUT
        TIXR    T
        JLT     WLOOP
        RSUB
OUTPUT  BYTE    X'05'
        END     FIRST
