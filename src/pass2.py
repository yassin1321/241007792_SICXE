"""
Pass 2 of the assembler.

Walks over the program a second time (now every address is known) and
turns each line into object code (hex):
  * format 1, 2, 3 and 4 instructions
  * BYTE and WORD constants, and literals
  * BASE / NOBASE (remembers the base register value)
Also marks the fields that need an M (modification) record.
"""

from src.optab import OPTAB, REGISTERS
from src.pass1 import byte_constant_length, is_valid_label, normalize_literal


class AsmError(Exception):
    """An error in one source line (the message says what is wrong)."""


# ---------------------------------------------------------------------
# Expressions:  VALUE   BUFEND-BUFFER   LENGTH+3   -1
# ---------------------------------------------------------------------
def evaluate(expr, symtab):
    """
    Work out the value of an operand expression made of symbols and
    decimal numbers joined with + and -.
    Returns (value, is_relative).
      is_relative = True  -> it is an address inside the program (moves with it)
      is_relative = False -> it is a plain number (absolute)
    """
    text = expr.strip()
    if text == "":
        raise AsmError("missing operand")
    if text[0] in "+-":
        text = "0" + text              # "-1" is read as "0-1"

    # cut the expression into (sign, term) pairs
    terms = []
    sign = 1
    current = ""
    for ch in text:
        if ch in "+-":
            if current.strip() == "":
                raise AsmError(f"invalid expression '{expr}'")
            terms.append((sign, current.strip()))
            sign = 1 if ch == "+" else -1
            current = ""
        else:
            current += ch
    if current.strip() == "":
        raise AsmError(f"invalid expression '{expr}'")
    terms.append((sign, current.strip()))

    value = 0
    relative_count = 0                 # +1 for each added symbol, -1 for each subtracted
    for sign, term in terms:
        term = term.upper()
        if term.isdigit():
            value += sign * int(term)
        elif term in symtab:
            value += sign * symtab[term]
            relative_count += sign
        elif is_valid_label(term):
            raise AsmError(f"undefined symbol '{term}'")
        else:
            raise AsmError(f"invalid expression '{expr}'")

    # A-B is a plain number (0), A is an address (1), A+B makes no sense (2)
    if relative_count not in (0, 1):
        raise AsmError(f"invalid expression '{expr}' (relative terms do not cancel)")
    return value, relative_count == 1


# ---------------------------------------------------------------------
# Constants:  C'EOF' -> 454F46     X'F1' -> F1
# ---------------------------------------------------------------------
def constant_hex(constant):
    kind = constant[0].upper()
    body = constant[2:-1]
    if kind == "C":
        result = ""
        for ch in body:
            if ord(ch) > 255:
                raise AsmError(f"character '{ch}' does not fit in one byte")
            result += f"{ord(ch):02X}"
        return result
    return body.upper()


def encode_word(line, symtab, start):
    value, relative = evaluate(line.operand or "", symtab)
    if value < -(1 << 23) or value >= (1 << 24):
        raise AsmError(f"WORD value {value} does not fit in 3 bytes")
    if relative:
        line.modification = (line.address - start, 6)
    return f"{value & 0xFFFFFF:06X}"


# ---------------------------------------------------------------------
# Format 2:  COMPR A,S -> A004     CLEAR X -> B410     SHIFTL T,4 -> A453
# ---------------------------------------------------------------------
def register_number(name):
    name = name.strip().upper()
    if name not in REGISTERS:
        raise AsmError(f"invalid register '{name}'")
    return REGISTERS[name]


def small_number(text, low, high):
    text = text.strip()
    if not text.isdigit() or not (low <= int(text) <= high):
        raise AsmError(f"'{text}' must be a number from {low} to {high}")
    return int(text)


def encode_format2(line, opcode):
    op = line.mnemonic
    parts = (line.operand or "").split(",")

    if op in ("CLEAR", "TIXR"):                 # one register
        if len(parts) != 1:
            raise AsmError(f"{op} needs one register")
        r1, r2 = register_number(parts[0]), 0
    elif op == "SVC":                           # one number 0..15
        if len(parts) != 1:
            raise AsmError("SVC needs one number")
        r1, r2 = small_number(parts[0], 0, 15), 0
    elif op in ("SHIFTL", "SHIFTR"):            # register, count 1..16
        if len(parts) != 2:
            raise AsmError(f"{op} needs a register and a count")
        r1 = register_number(parts[0])
        r2 = small_number(parts[1], 1, 16) - 1
    else:                                       # two registers
        if len(parts) != 2:
            raise AsmError(f"{op} needs two registers")
        r1, r2 = register_number(parts[0]), register_number(parts[1])

    return f"{opcode:02X}{r1:X}{r2:X}"


# ---------------------------------------------------------------------
# Format 3 and 4
#
#   format 3:  6 bits opcode | n i | x b p e | 12-bit disp
#   format 4:  6 bits opcode | n i | x b p e | 20-bit address
# ---------------------------------------------------------------------
def encode_format34(line, opcode, result, base):
    extended = line.is_extended

    # RSUB has no operand
    if line.mnemonic == "RSUB":
        first = (opcode & 0xFC) | 3           # n=1, i=1
        if extended:
            return f"{(first << 24) | (1 << 20):08X}"
        return f"{first << 16:06X}"

    operand = line.operand
    if not operand:
        raise AsmError(f"{line.mnemonic} needs an operand")

    # ---- addressing mode: # immediate, @ indirect, otherwise simple ----
    n, i = 1, 1
    if operand.startswith("#"):
        n, i = 0, 1
        operand = operand[1:]
    elif operand.startswith("@"):
        n, i = 1, 0
        operand = operand[1:]

    # ---- indexed: ,X ----
    x = 0
    if operand.upper().endswith(",X"):
        if n != i:
            raise AsmError("indexing (,X) cannot be used with # or @")
        x = 1
        operand = operand[:-2]

    # ---- find the target value ----
    if operand.startswith("="):
        lit = normalize_literal(operand)
        if lit not in result.littab:
            raise AsmError(f"malformed literal '{operand}'")
        target, relative = result.littab[lit], True
    else:
        target, relative = evaluate(operand, result.symtab)

    first = (opcode & 0xFC) | (n << 1) | i

    # ---- format 4: the full 20-bit address ----
    if extended:
        if not (0 <= target <= 0xFFFFF):
            raise AsmError(f"address {target} does not fit in 20 bits")
        if relative:
            # the address field starts one byte after the opcode, 5 half-bytes long
            line.modification = (line.address + 1 - result.start_address, 5)
        code = (first << 24) | (x << 23) | (1 << 20) | target
        return f"{code:08X}"

    # ---- format 3: a 12-bit displacement ----
    b = p = 0
    if not relative:
        # a plain number, e.g. #5 or #4095: put it straight in the field
        if not (0 <= target <= 4095):
            raise AsmError(f"value {target} does not fit in 12 bits (use + for format 4)")
        disp = target
    else:
        pc = line.address + 3                  # address of the next instruction
        disp = target - pc
        if -2048 <= disp <= 2047:
            p = 1
            disp = disp & 0xFFF                # negative numbers -> 12-bit two's complement
        elif base is not None and 0 <= target - base <= 4095:
            b = 1
            disp = target - base
        else:
            raise AsmError(f"'{line.operand}' is out of range for PC-relative "
                           f"and base-relative addressing (use + for format 4)")

    code = (first << 16) | (x << 15) | (b << 14) | (p << 13) | disp
    return f"{code:06X}"


# ---------------------------------------------------------------------
# Pass 2 main loop
# ---------------------------------------------------------------------
def pass2(result):
    errors = []
    base = None                # value set by BASE, cleared by NOBASE

    # entry address: the first executable instruction, unless END names one
    result.entry_address = result.start_address
    for line in result.program:
        if line.mnemonic in OPTAB:
            result.entry_address = line.address
            break

    for line in result.program:
        op = line.mnemonic
        try:
            if line.kind == "literal":
                line.obj_code = constant_hex(line.operand[1:])

            elif op in OPTAB:
                opcode, fmt = OPTAB[op]
                if fmt == 1:
                    line.obj_code = f"{opcode:02X}"
                elif fmt == 2:
                    if not line.is_extended:
                        line.obj_code = encode_format2(line, opcode)
                else:
                    line.obj_code = encode_format34(line, opcode, result, base)

            elif op == "BYTE":
                if byte_constant_length(line.operand or "") is not None:
                    line.obj_code = constant_hex(line.operand)

            elif op == "WORD":
                line.obj_code = encode_word(line, result.symtab, result.start_address)

            elif op == "BASE":
                base, _ = evaluate(line.operand or "", result.symtab)

            elif op == "NOBASE":
                base = None

            elif op == "END" and line.operand:
                entry, relative = evaluate(line.operand, result.symtab)
                if not relative:
                    raise AsmError(f"END operand '{line.operand}' must be an address in the program")
                result.entry_address = entry

        except AsmError as e:
            errors.append((line.line_no, str(e)))

    return errors
