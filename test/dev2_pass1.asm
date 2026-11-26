. Developmental test 2: Pass 1 (addresses, SYMTAB, program length)
. This is the example from section 4.5 of the project guide.
. Expected: VALUE = 00000D, TARGET = 000010, length = 000013
DEMO    START   0
ENTRY   NORM
        COMPR   A,B
        LDA     #5
        STA     VALUE
        +JSUB   TARGET
VALUE   RESW    1
TARGET  RSUB
        END     ENTRY
