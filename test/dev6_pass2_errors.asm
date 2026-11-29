. Developmental test 6: Pass 2 errors
. Expected errors:
.   line 12 undefined symbol 'NOWHERE'
.   line 13 invalid register 'Q'
.   line 14 SHIFTL count 17 is out of range (1..16)
.   line 15 invalid expression 'BUF+FAR' (relative terms do not cancel)
.   line 16 FAR is too far for PC-relative and there is no BASE
.   line 17 #5000 does not fit in 12 bits
.   line 18 indexing cannot be combined with #
.   line 19 invalid expression 'BUF+'
ERR     START   0
        LDA     NOWHERE
        COMPR   A,Q
        SHIFTL  A,17
        LDA     BUF+FAR
        LDA     FAR
        LDA     #5000
        LDA     #BUF,X
        LDA     BUF+
BUF     RESB    5000
FAR     WORD    1
        END     ERR
