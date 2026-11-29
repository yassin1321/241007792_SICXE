"""
Source-line parser for the SIC/XE assembler.

Each line of the assembly file is turned into a SourceLine object with
these fields:

    label    - symbol defined on this line (or None)
    opcode   - operation / directive mnemonic, upper-cased (or None)
    operand  - operand field exactly as written (or None)
    comment  - trailing comment text (or None)
    kind     - "blank", "comment" or "statement"

Format rules used (free format, whitespace separated):
  * An empty / whitespace-only line is a blank line.
  * A line whose first non-blank character is '.' is a full comment line.
  * If the line starts in column 1 (no leading whitespace), the first
    field is a LABEL. If it starts with whitespace there is no label.
  * The next field is the OPCODE. It may carry a '+' prefix (format 4).
  * The next field is the OPERAND, unless the opcode never takes one
    (RSUB, NORM, ...), in which case the rest of the line is a comment.
  * Anything after the operand is a COMMENT. A '.' outside of quotes
    also starts a comment.
  * Spaces and '.' inside quotes (C'EOF FILE') are kept as part of the
    operand and never split it.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

# Mnemonics that never take an operand. Anything written after them on
# the same line is treated as a comment.
NO_OPERAND = {
    "RSUB", "FIX", "FLOAT", "HIO", "NORM", "SIO", "TIO",
    "LTORG", "NOBASE",
}


@dataclass
class SourceLine:
    line_no: int
    raw: str
    kind: str = "statement"          # "blank" | "comment" | "statement"
    label: Optional[str] = None
    opcode: Optional[str] = None
    operand: Optional[str] = None
    comment: Optional[str] = None
    errors: List[str] = field(default_factory=list)
    address: Optional[int] = None    # filled in by Pass 1 (LOCCTR value)
    size: int = 0                    # bytes this line takes, set by Pass 1
    obj_code: Optional[str] = None   # hex object code, set by Pass 2
    modification: Optional[Tuple[int, int]] = None   # (address, half-bytes) for an M record

    # ---- helpers used by the later passes -------------------------
    @property
    def is_extended(self) -> bool:
        """True when the opcode was written with a '+' (format 4)."""
        return self.opcode is not None and self.opcode.startswith("+")

    @property
    def mnemonic(self) -> Optional[str]:
        """Opcode without the '+' prefix."""
        if self.opcode is None:
            return None
        return self.opcode[1:] if self.is_extended else self.opcode


def _split_fields(text: str) -> Tuple[List[Tuple[str, int]], Optional[int], Optional[str]]:
    """
    Split `text` into whitespace-separated fields, respecting quotes.

    Returns (fields, comment_start, error) where
      fields        - list of (field_text, start_index)
      comment_start - index of a '.' that starts an inline comment, or None
      error         - message if a quote is left unclosed, else None
    """
    fields: List[Tuple[str, int]] = []
    i, n = 0, len(text)
    while i < n:
        # skip whitespace between fields
        while i < n and text[i] in " \t":
            i += 1
        if i >= n:
            break
        if text[i] == ".":
            return fields, i, None

        start = i
        in_quote = False
        while i < n:
            ch = text[i]
            if ch == "'":
                in_quote = not in_quote
            elif not in_quote and ch in " \t":
                break
            i += 1
        fields.append((text[start:i], start))
        if in_quote:
            return fields, None, "unterminated quote in operand"
    return fields, None, None


def parse_line(line_no: int, raw: str) -> SourceLine:
    """Parse a single source line into a SourceLine."""
    text = raw.rstrip("\r\n")
    line = SourceLine(line_no=line_no, raw=text)

    stripped = text.strip()
    if stripped == "":
        line.kind = "blank"
        return line
    if stripped.startswith("."):
        line.kind = "comment"
        line.comment = stripped[1:].strip()
        return line

    fields, comment_at, err = _split_fields(text)
    if err:
        line.errors.append(err)

    has_label = text[0] not in " \t"
    idx = 0

    if has_label:
        line.label = fields[idx][0].upper()
        idx += 1

    if idx < len(fields):
        line.opcode = fields[idx][0].upper()
        idx += 1
    else:
        line.errors.append("missing operation field")

    # operand (only if this opcode takes one)
    if idx < len(fields) and (line.mnemonic not in NO_OPERAND):
        line.operand = fields[idx][0]
        idx += 1

    # whatever is left is the comment
    if idx < len(fields):
        line.comment = text[fields[idx][1]:].strip()
    elif comment_at is not None:
        line.comment = text[comment_at + 1:].strip()

    if line.comment is not None and line.comment.startswith("."):
        line.comment = line.comment[1:].strip()
    return line


def parse_file(path: str) -> List[SourceLine]:
    """Read an assembly file and parse every line."""
    with open(path, "r", encoding="utf-8") as f:
        return [parse_line(no, raw) for no, raw in enumerate(f, start=1)]
