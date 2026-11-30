. Final test 2: boundary cases
BOUND   START   0
FIRST   LDA     FAR1
GAP1    RESB    2047
FAR1    WORD    1
BACK    WORD    0
GAP2    RESB    2042
        J       BACK
        LDB     #TABLE
        BASE    TABLE
        LDA     LAST
TABLE   RESB    4095
LAST    WORD    7
        SHIFTL  T,16
        SVC     15
GAP3    RESB    1
W1      WORD    1
W2      WORD    2
W3      WORD    3
W4      WORD    4
W5      WORD    5
W6      WORD    6
W7      WORD    7
W8      WORD    8
W9      WORD    9
W10     WORD    10
        END     FIRST