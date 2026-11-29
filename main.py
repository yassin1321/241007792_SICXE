"""
SIC/XE assembler - command-line entry point.

Usage:
    python main.py <source.asm> [output.obj]

If no output name is given, the object file is written next to the
source file with the .obj extension (input1.asm -> input1.obj).
The object file is only written when there are no errors.
"""

import os
import sys

from src.parser import parse_file
from src.pass1 import pass1
from src.pass2 import pass2
from src.objwriter import build_records


def print_listing(program):
    print(f"{'LINE':>4}  {'LOC':<6} {'LABEL':<8} {'OPCODE':<8} {'OPERAND':<16} OBJECT CODE")
    print("-" * 62)
    for ln in program:
        loc = f"{ln.address:06X}" if ln.address is not None else ""
        print(f"{ln.line_no:>4}  {loc:<6} {ln.label or '':<8} {ln.opcode or '':<8} "
              f"{ln.operand or '':<16} {ln.obj_code or ''}")


def print_symtab(symtab):
    print("\nSYMTAB")
    print(f"{'SYMBOL':<8} ADDRESS")
    print("-" * 16)
    for name, addr in symtab.items():
        print(f"{name:<8} {addr:06X}")


def print_littab(littab):
    if not littab:
        return
    print("\nLITTAB")
    print(f"{'LITERAL':<12} ADDRESS")
    print("-" * 20)
    for lit, addr in littab.items():
        print(f"{lit:<12} {addr:06X}")


def main(argv):
    if len(argv) not in (2, 3):
        print("Usage: python main.py <source.asm> [output.obj]")
        return 2

    path = argv[1]
    if len(argv) == 3:
        out_path = argv[2]
    else:
        out_path = os.path.splitext(path)[0] + ".obj"
    if not os.path.isfile(path):
        print(f"Error: input file '{path}' not found.")
        return 1

    lines = parse_file(path)

    # errors found while cutting the lines (Day 1)
    errors = []
    for ln in lines:
        for e in ln.errors:
            errors.append((ln.line_no, e))

    result = pass1(lines)
    errors += result.errors

    errors += pass2(result)

    print_listing(result.program)
    print_symtab(result.symtab)
    print_littab(result.littab)
    print(f"\nProgram name   : {result.program_name}")
    print(f"Start address  : {result.start_address:06X}")
    print(f"Program length : {result.program_length:06X}")

    if errors:
        print(f"\nAssembly failed with {len(errors)} error(s):")
        for line_no, msg in sorted(errors):
            print(f"  ERROR (line {line_no}): {msg}")
        print("No object file was written.")
        return 1

    records = build_records(result)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(records) + "\n")

    print("\nOBJECT PROGRAM")
    print("-" * 20)
    for rec in records:
        print(rec)

    print(f"\nAssembly finished successfully. Object file: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
