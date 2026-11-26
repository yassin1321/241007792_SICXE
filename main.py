"""
SIC/XE assembler - command-line entry point.

Usage:
    python main.py <source.asm>
"""

import os
import sys

from src.parser import parse_file
from src.pass1 import pass1


def print_listing(lines):
    print(f"{'LINE':>4}  {'LOC':<6} {'LABEL':<8} {'OPCODE':<8} {'OPERAND':<16}")
    print("-" * 50)
    for ln in lines:
        if ln.kind != "statement":
            continue
        loc = f"{ln.address:06X}" if ln.address is not None else ""
        print(f"{ln.line_no:>4}  {loc:<6} {ln.label or '':<8} {ln.opcode or '':<8} "
              f"{ln.operand or '':<16}")


def print_symtab(symtab):
    print("\nSYMTAB")
    print(f"{'SYMBOL':<8} ADDRESS")
    print("-" * 16)
    for name, addr in symtab.items():
        print(f"{name:<8} {addr:06X}")


def main(argv):
    if len(argv) != 2:
        print("Usage: python main.py <source.asm>")
        return 2

    path = argv[1]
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

    print_listing(lines)
    print_symtab(result.symtab)
    print(f"\nProgram name   : {result.program_name}")
    print(f"Start address  : {result.start_address:06X}")
    print(f"Program length : {result.program_length:06X}")

    if errors:
        print(f"\nPass 1 finished with {len(errors)} error(s):")
        for line_no, msg in sorted(errors):
            print(f"  ERROR (line {line_no}): {msg}")
        return 1

    print("\nPass 1 finished successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
