. Developmental test 7: object records with a nonzero START
. Worked out by hand:
.   T^001000^0A^032004^0F101010^000005      (gap after it: RESB 6)
.   T^001010^06^000000^001010
.   LONG is 36 bytes, so it is split into 30 + 6 bytes:
.   T^001016^1E^...   and   T^001034^06^...
.   M^000004^05  (+STA BETA)     M^000013^06  (WORD BETA)
.   E^001000, program length 00003A
REC     START   1000
FIRST   LDA     ALPHA
        +STA    BETA
ALPHA   WORD    5
GAP     RESB    6
BETA    WORD    0
PTR     WORD    BETA
LONG    BYTE    C'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        END     FIRST
