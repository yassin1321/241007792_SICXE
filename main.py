"""
SIC/XE assembler - command-line entry point.

Usage:
    python main.py <source.asm>
"""

import os
import sys

from src.parser import parse_file


def print_parsed(lines):
    print(f"{'LINE':>4}  {'KIND':<9} {'LABEL':<8} {'OPCODE':<8} {'OPERAND':<16} COMMENT")
    print("-" * 70)
    for ln in lines:
        print(f"{ln.line_no:>4}  {ln.kind:<9} {ln.label or '':<8} {ln.opcode or '':<8} "
              f"{ln.operand or '':<16} {ln.comment or ''}")
        for e in ln.errors:
            print(f"      ERROR (line {ln.line_no}): {e}")


def main(argv):
    if len(argv) != 2:
        print("Usage: python main.py <source.asm>")
        return 2

    path = argv[1]
    if not os.path.isfile(path):
        print(f"Error: input file '{path}' not found.")
        return 1

    lines = parse_file(path)
    print_parsed(lines)

    errors = sum(len(ln.errors) for ln in lines)
    if errors:
        print(f"\nParsing finished with {errors} error(s).")
        return 1
    print("\nParsing finished successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
