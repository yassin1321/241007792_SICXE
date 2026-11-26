"""
Pass 1 of the assembler.

Walks over the parsed lines once and:
  * keeps a location counter (LOCCTR) = address of the current line
  * gives every line its address and its size in bytes
  * builds the symbol table (SYMTAB): label -> address
  * handles START, END, BYTE, WORD, RESB, RESW
  * reports duplicate labels, invalid operations and bad operands
  * calculates the program length
"""

from src.optab import OPTAB, DIRECTIVES

MAX_ADDRESS = 0xFFFFF        # SIC/XE memory is 00000 .. FFFFF


class Pass1Result:
    def __init__(self):
        self.program_name = ""
        self.start_address = 0
        self.program_length = 0
        self.symtab = {}          # label -> address
        self.lines = []           # the parsed lines, now with addresses
        self.errors = []          # list of (line_no, message)


def byte_constant_length(operand):
    """
    How many bytes a BYTE constant takes.
      C'EOF' -> 3   (one byte per character)
      X'F1'  -> 1   (two hex digits per byte)
    Returns None if the constant is malformed.
    """
    if len(operand) < 3 or operand[1] != "'" or operand[-1] != "'":
        return None
    kind = operand[0].upper()
    body = operand[2:-1]

    if kind == "C":
        if len(body) == 0:
            return None
        return len(body)

    if kind == "X":
        if len(body) == 0 or len(body) % 2 != 0:
            return None
        for ch in body:
            if ch.upper() not in "0123456789ABCDEF":
                return None
        return len(body) // 2

    return None


def read_count(operand):
    """Read the number after RESB / RESW. Returns None if it is not a valid count."""
    if operand is None or not operand.isdigit():
        return None
    return int(operand)


def is_valid_label(label):
    """A label starts with a letter and has only letters and digits."""
    return label[0].isalpha() and label.isalnum()


def pass1(lines):
    result = Pass1Result()
    result.lines = lines

    def error(line, message):
        result.errors.append((line.line_no, message))

    statements = [ln for ln in lines if ln.kind == "statement"]
    locctr = 0
    first = True
    found_end = False

    for line in statements:

        # ---------- START (only allowed as the first statement) ----------
        if line.mnemonic == "START":
            if not first:
                error(line, "START must be the first statement")
                continue
            try:
                locctr = int(line.operand or "0", 16)
            except ValueError:
                error(line, f"invalid START address '{line.operand}'")
                locctr = 0
            result.start_address = locctr
            result.program_name = line.label or ""
            line.address = locctr
            first = False
            continue
        first = False

        # ---------- END: stop reading the program ----------
        if line.mnemonic == "END":
            line.address = locctr
            found_end = True
            break

        line.address = locctr

        # ---------- put the label in the symbol table ----------
        if line.label:
            if not is_valid_label(line.label):
                error(line, f"invalid label '{line.label}'")
            elif line.label in result.symtab:
                error(line, f"duplicate label '{line.label}'")
            else:
                result.symtab[line.label] = locctr

        # ---------- work out how many bytes this line takes ----------
        op = line.mnemonic
        size = 0

        if op in OPTAB:
            fmt = OPTAB[op][1]
            if line.is_extended:
                if fmt != 3:
                    error(line, f"'+' (format 4) is not allowed with {op}")
                size = 4
            else:
                size = fmt

        elif line.is_extended:
            error(line, f"invalid operation '{line.opcode}'")

        elif op == "WORD":
            size = 3

        elif op == "RESW":
            count = read_count(line.operand)
            if count is None:
                error(line, f"invalid RESW count '{line.operand}'")
            else:
                size = 3 * count

        elif op == "RESB":
            count = read_count(line.operand)
            if count is None:
                error(line, f"invalid RESB count '{line.operand}'")
            else:
                size = count

        elif op == "BYTE":
            length = byte_constant_length(line.operand or "")
            if length is None:
                error(line, f"malformed BYTE constant '{line.operand}'")
            else:
                size = length

        elif op in DIRECTIVES:
            size = 0          # BASE, NOBASE, LTORG make no bytes here

        else:
            error(line, f"invalid operation '{line.opcode}'")

        line.size = size
        locctr += size

        if locctr > MAX_ADDRESS + 1:
            error(line, f"address overflow: location {locctr:X} is past FFFFF")

    if not found_end:
        result.errors.append((lines[-1].line_no if lines else 0, "missing END statement"))

    result.program_length = locctr - result.start_address
    return result
