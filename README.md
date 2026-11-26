# 241007792_SICXE — SIC/XE Two-Pass Assembler

A command-line two-pass assembler for the SIC/XE machine, written for ECE3502 Systems Programming.

- **Language:** Python 3 (developed and tested with Python 3.15)
- **External libraries:** none (standard library only)

## Repository layout

| Path | Contents |
|------|----------|
| `main.py` | CLI entry point (the run file) |
| `src/` | Assembler source: parser, passes, tables, object-file writer |
| `test/` | Developmental tests |
| `test/actual/` | Final assessment samples and expected output |
| `screenshot/` | Screenshots of CLI runs |

## Running

```
python main.py <source.asm>
```

## Progress

- [x] Day 1 — project setup and source parsing (labels, operations, operands, comments, blank lines)
- [ ] Day 2 — Pass 1 (OPTAB, LOCCTR, SYMTAB, program length)
- [ ] Day 3 — Pass 2 and instruction encoding
- [ ] Day 4 — Object program (H/T/M/E records) and error handling
- [ ] Day 5 — Final tests, screenshots, documentation
