. Developmental test 5: literals, LTORG, BYTE, WORD and format 2
. Worked out by hand:
.   =C'EOF' is used twice but stored once (at 000009, after LTORG)
.   =X'05' is stored at 00000C, =X'0A' is placed by END at 000023
.   LDA =C'EOF' at 0 -> disp 9-3 = 6 -> 032006
.   WORD LEN-1 is relative (needs an M record), WORD -1 -> FFFFFF
LIT     START   0
BEGIN   LDA     =C'EOF'
        LDA     =X'05'
        LDA     =C'EOF'
        LTORG
        SHIFTL  T,4
        SVC     12
        RMO     A,X
        LDA     =X'0A'
NEG     WORD    -1
PTR     WORD    LEN-1
DIFF    WORD    LEN-NEG
LEN     BYTE    X'1F2E'
MSG     BYTE    C'HI'
        END     BEGIN
