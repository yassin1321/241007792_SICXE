. Developmental test 1: source parsing
. Covers labels, opcodes, operands, comments, blank lines,
. quoted constants with spaces, and + # @ = prefixes.
DEMO    START   0
ENTRY   NORM                    no operand, rest is comment

        COMPR   A,B             register pair
        LDA     #5              immediate
        STA     VALUE           simple
        +JSUB   TARGET          format 4
        LDA     @PTR
        STCH    BUF,X           indexed
        LDA     =C'EOF'         literal
EOFMSG  BYTE    C'END OF FILE'  spaces kept inside quotes
DOT     BYTE    C'A.B'          dot inside quotes is not a comment
VALUE   RESW    1
PTR     WORD    0
BUF     RESB    10
TARGET  RSUB
        END     ENTRY
