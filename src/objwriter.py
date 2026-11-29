"""
Builds the object program from the assembled lines.

    H^NAME  ^start^length          header: name, start address, program length
    T^start^count^code^code...     text: up to 30 bytes of object code
    M^offset^05                    modification: a field to fix if the program moves
    E^entry                        end: where execution starts

Fields are separated with '^' as the project guide asks.
"""

MAX_TEXT_BYTES = 30


def build_records(result):
    records = []

    # ---------- H record ----------
    name = result.program_name[:6].ljust(6)
    records.append(f"H^{name}^{result.start_address:06X}^{result.program_length:06X}")

    # ---------- T records ----------
    text_start = None     # address where the current T record starts
    codes = []            # object code pieces in the current T record
    count = 0             # bytes in the current T record

    def close_text_record():
        if codes:
            records.append(f"T^{text_start:06X}^{count:02X}^" + "^".join(codes))

    for line in result.program:
        if not line.obj_code:
            continue                       # RESW, RESB, BASE, START... make no bytes

        # a long BYTE constant (more than 30 bytes) is cut into 30-byte pieces
        pieces = []
        for i in range(0, len(line.obj_code), MAX_TEXT_BYTES * 2):
            pieces.append((line.address + i // 2, line.obj_code[i:i + MAX_TEXT_BYTES * 2]))

        for address, code in pieces:
            size = len(code) // 2
            next_address = text_start + count if codes else None

            # new T record if there is a gap (RESW/RESB) or it would pass 30 bytes
            if codes and (address != next_address or count + size > MAX_TEXT_BYTES):
                close_text_record()
                codes, count = [], 0

            if not codes:
                text_start = address
            codes.append(code)
            count += size

    close_text_record()

    # ---------- M records ----------
    for line in result.program:
        if line.modification:
            offset, half_bytes = line.modification
            records.append(f"M^{offset:06X}^{half_bytes:02X}")

    # ---------- E record ----------
    records.append(f"E^{result.entry_address:06X}")
    return records
