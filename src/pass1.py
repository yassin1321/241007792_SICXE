
from src.optab import OPTAB, DIRECTIVES
from src.parser import SourceLine

MAX_ADDRESS = 0xFFFFF        # SIC/XE memory is 00000 .. FFFFF


class Pass1Result:
    def __init__(self):
        self.program_name = ""
        self.start_address = 0
        self.program_length = 0
        self.entry_address = 0    # where execution starts (set in Pass 2)
        self.symtab = {}          # label -> address
        self.littab = {}          # literal (e.g. =C'EOF') -> address
        self.lines = []           # the parsed lines, now with addresses
        self.program = []         # statements + literal pool lines, in address order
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


def normalize_literal(operand):
    """=c'eof' and =C'eof' are the same literal kind, so make the C/X capital."""
    return "=" + operand[1:2].upper() + operand[2:]


def place_literals(pending, locctr, line_no, result):
    """
    Give every waiting literal an address, starting at locctr (used by LTORG
    and END). Each literal becomes its own line in the program, labelled '*'.
    Returns the new locctr.
    """
    for lit in pending:
        size = byte_constant_length(lit[1:])
        lit_line = SourceLine(line_no=line_no, raw="", kind="literal",
                              label="*", operand=lit)
        lit_line.address = locctr
        lit_line.size = size
        result.littab[lit] = locctr
        result.program.append(lit_line)
        locctr += size
    pending.clear()
    return locctr


def pass1(lines):
    result = Pass1Result()
    result.lines = lines

    def error(line, message):
        result.errors.append((line.line_no, message))

    statements = [ln for ln in lines if ln.kind == "statement"]
    locctr = 0
    first = True
    found_end = False
    pending_literals = []     # literals seen but not given an address yet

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
            result.program.append(line)
            first = False
            continue
        first = False

        # ---------- END: place waiting literals, then stop ----------
        if line.mnemonic == "END":
            line.address = locctr
            result.program.append(line)
            locctr = place_literals(pending_literals, locctr, line.line_no, result)
            found_end = True
            break

        line.address = locctr
        result.program.append(line)

        # ---------- remember literals like =C'EOF' for later ----------
        if line.operand and line.operand.startswith("="):
            lit = normalize_literal(line.operand)
            if byte_constant_length(lit[1:]) is None:
                error(line, f"malformed literal '{line.operand}'")
            elif lit not in result.littab and lit not in pending_literals:
                pending_literals.append(lit)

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

        # LTORG: put the waiting literals right here
        if op == "LTORG":
            locctr = place_literals(pending_literals, locctr, line.line_no, result)

        if locctr > MAX_ADDRESS + 1:
            error(line, f"address overflow: location {locctr:X} is past FFFFF")

    if not found_end:
        result.errors.append((lines[-1].line_no if lines else 0, "missing END statement"))

    result.program_length = locctr - result.start_address
    return result
