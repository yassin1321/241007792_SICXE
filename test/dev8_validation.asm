. Developmental test 8: validation errors
. Expected errors:
.   line 11 LDA needs an operand
.   line 12 RMO needs two registers
.   line 13 malformed BYTE constant C''
.   line 14 WORD value does not fit in 3 bytes
.   line 15 address overflow (past FFFFF)
.   line 16 undefined symbol 'NOPE' in END
. No object file must be written.
BAD     START   FFFF0
        LDA
        RMO     A
EMPTY   BYTE    C''
BIG     WORD    99999999
BUF     RESB    32
        END     NOPE
