# 241007792_SICXE — SIC/XE Two-Pass Assembler

This project was developed as part of my Systems Programming course. It is a Python implementation of a SIC/XE two-pass assembler. The main goal is to take SIC/XE assembly code, process it in two passes, and generate the corresponding object program while checking for errors.

## Language and Version

- **Language:** Python
- **Version:** Python 3.15.2
- **Libraries:** Python standard library only.

No external packages are required to run the project.

## How to Run

The main program is `main.py`.

Open the terminal in the project folder and use:

```bash
python main.py <input.asm> [output.obj]
```

The first argument is the assembly source file you want to process, while the second argument is optional and specifies where the generated object file should be saved.

**Example:**

```bash
python main.py test/actual/input1.asm test/actual/output1.obj
```

## How It Works

### Pass 1

The first pass reads the assembly program line by line and calculates the address of each instruction and data item using the Location Counter (LOCCTR). It uses the OPTAB to recognize instructions and their sizes, and builds the SYMTAB to store labels and their addresses. It also handles literals using the LITTAB and calculates the size of directives such as BYTE, WORD, RESB, and RESW. At the end, it calculates the total program length and creates the intermediate information needed by Pass 2.

### Pass 2

The second pass uses the information collected during Pass 1 to generate the actual object code. It translates instructions into their machine codes and resolves symbols using the symbol table. It also handles different addressing modes, including immediate, indirect, indexed, PC-relative, base-relative, and extended addressing. If an invalid instruction, undefined symbol, or other assembly error is found, the program reports the error with its corresponding line number.

### Object Program

After successful assembly, the program generates an object file containing the standard H, T, M, and E records. The H record contains the program name, starting address, and length, while T records contain the generated object code. M records specify addresses that need modification during linking, and the E record identifies the execution starting address. A new T record is started when the current record reaches its maximum of 30 bytes or when there is a gap in the object code.

## Project Structure

| Folder | Contents |
|---|---|
| `src/` | The main assembler modules, including Pass 1, Pass 2, parsing, opcode handling, and object file writing. |
| `test/` | Development tests and actual test cases used to check the assembler. |
| `test/actual/` | The three final assembly input files and their generated output files. |
| `screenshot/` | Screenshots showing the assembler running and the results of the tests. |

## Tests

I created three main test programs to check different parts of the assembler.

| Test | What it checks | Result |
|---|---|---|
| [input1.asm](test/actual/input1.asm) | Different instruction formats, immediate and indirect addressing, indexed addressing, literals, BYTE, WORD, RESW, and RESB. | [output1.txt](test/actual/output1.txt) — Successful assembly. |
| [input2.asm](test/actual/input2.asm) | Boundary cases, including PC-relative and base-relative addressing limits, 30-byte text records, SHIFTL, and SVC. | [output2.txt](test/actual/output2.txt) — Successful assembly. |
| [input3.asm](test/actual/input3.asm) | Invalid instructions, duplicate labels, undefined symbols, invalid registers, incorrect constants, and other errors. | [output3.txt](test/actual/output3.txt) — 15 errors detected and no object file generated. |

Besides these three final tests, the `test/` folder contains development tests (`dev1` to `dev8`) that I used throughout the project to build and check individual features step by step.

## Screenshots

### Run 1
![Run 1](screenshot/run1.png)

Shows the first test program being assembled successfully, including the generated object code, symbol table, literal table, and H, T, M, and E records.

### Run 2
![Run 2](screenshot/run2.png)

Shows the boundary test running successfully, including the addressing limits and generated object program.

### Run 3
![Run 3](screenshot/run3.png)

Shows the error-handling test detecting 15 different errors and correctly preventing object file generation.

### Run 4
![Run 4](screenshot/run4.png)

Shows one of the earlier development tests, demonstrating the assembler processing instructions and generating object code.

## Key Commits

| Commit | What it added |
|---|---|
| `49d05c8` | Initial project setup and assembler structure. |
| `3b7702d` | Development of the assembly parser and initial processing. |
| `a2676b5` | Implementation of the first pass and symbol table. |
| `9bae1f1` | Development of the second pass and object code generation. |
| `9308073`, `e93b332`, `0b9636b` | Improvements to literal handling, object records, and error detection. |
| `87bbd2a` | Final validation and testing of the assembler. |

## Use of AI

I used AI as a learning and development assistant during this project. It helped me understand some SIC/XE concepts, especially addressing modes, object code generation, and the differences between the two passes. I also used it to help identify errors, understand Python code, and improve my test cases and documentation. I reviewed the suggestions, ran the program, and used the test results to check that the implementation worked as expected. The project helped me understand the assembler's operation much better through practical implementation and testing.