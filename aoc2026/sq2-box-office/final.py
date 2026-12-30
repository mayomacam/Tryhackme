#!/usr/bin/python3

from pathlib import Path
import struct

INPUT = Path("challenge-1794812965658.mp4")
OUTPUT = Path("reconstructed.elf")

data = INPUT.read_bytes()

# Locate ASCII-encoded ELF header
marker = b"7f454c46"
offset = data.find(marker)

if offset == -1:
    raise ValueError("ELF header not found")

print(f"[+] ELF header found at: {offset:#x}")

# Decode the 64-byte ELF header
header_hex = data[offset:offset + 128]

header = bytes.fromhex(header_hex.decode("ascii"))

if len(header) != 64 or header[:4] != b"\x7fELF":
    raise ValueError("Invalid ELF header")

# IMPORTANT:
# Preserve the entire original MP4.
# Its original offsets are referenced by the ELF header.
elf_data = bytearray(data)

# Restore ELF header at the beginning of the file
elf_data[:64] = header

# Validate ELF metadata
fields = struct.unpack_from(
    "<16sHHIQQQIHHHHHH",
    elf_data
)

entry_point = fields[4]
program_header_offset = fields[5]

print(f"[+] Entry point: {entry_point:#x}")
print(f"[+] Program header offset: {program_header_offset}")

# Verify program header is inside the file
if program_header_offset + 56 > len(elf_data):
    raise ValueError("Program header outside file")

# Verify the entry point's corresponding file offset
ph = struct.unpack_from(
    "<IIQQQQQQ",
    elf_data,
    program_header_offset
)

p_type, p_flags, p_offset, p_vaddr, p_paddr, \
p_filesz, p_memsz, p_align = ph

if p_type != 1:
    raise ValueError("Expected PT_LOAD segment")

if p_offset + p_filesz > len(elf_data):
    raise ValueError("Incomplete ELF load segment")

if not (p_vaddr <= entry_point < p_vaddr + p_memsz):
    raise ValueError("Entry point outside load segment")

OUTPUT.write_bytes(elf_data)

print("\n[+] ELF reconstruction successful")
print("[+] Output:", OUTPUT)
print("[+] Size:", len(elf_data))

