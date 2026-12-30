
from pathlib import Path
import struct

INPUT = Path("challenge-1794812965658.mp4")

TEMP = Path("temp_extracted.bin")
OUTPUT = Path("recovered.elf")

# First: read original MP4
data = INPUT.read_bytes()

# Locate ASCII hexadecimal ELF header
marker = b"7f454c46"

offset = data.lower().find(marker)

if offset == -1:
    raise ValueError("ELF hexadecimal header not found!")

print(f"[+] Found ELF header at offset: {offset:#x}")

# PASS 1:
# Discard everything before the hexadecimal header.
# Save everything from the header onward.
first_pass = data[offset:]

TEMP.write_bytes(first_pass)

print("[+] Temporary file created:", TEMP)
print("[+] Temporary file size:", len(first_pass))


# PASS 2:
# Read temporary file
temp_data = TEMP.read_bytes()

# The ELF64 header is 64 bytes = 128 hexadecimal characters
HEADER_HEX_LENGTH = 128

if len(temp_data) < HEADER_HEX_LENGTH:
    raise ValueError("Incomplete hexadecimal ELF header")

header_hex = temp_data[:HEADER_HEX_LENGTH]

# Validate hexadecimal characters
try:
    header_binary = bytes.fromhex(
        header_hex.decode("ascii")
    )
except (UnicodeDecodeError, ValueError):
    raise ValueError("Header is not valid ASCII hexadecimal")

if len(header_binary) != 64:
    raise ValueError("Incorrect ELF header size")

if header_binary[:4] != b"\x7fELF":
    raise ValueError("Invalid ELF magic")

# Remaining bytes are original binary data
remaining_binary = temp_data[HEADER_HEX_LENGTH:]

# Remove only a line separator if present between
# the hexadecimal header and binary payload.
if remaining_binary.startswith(b"\r\n"):
    remaining_binary = remaining_binary[2:]
elif remaining_binary.startswith(b"\n"):
    remaining_binary = remaining_binary[1:]

# Reconstruct ELF:
# Converted 64-byte header + untouched binary payload
elf_data = header_binary + remaining_binary

# Basic ELF64 validation
if elf_data[4] != 2:
    raise ValueError("Not ELF64")

if elf_data[5] != 1:
    raise ValueError("Not little-endian ELF")

# Save reconstructed file
OUTPUT.write_bytes(elf_data)

print("\n[+] Reconstruction complete")
print("[+] Header bytes:", len(header_binary))
print("[+] Original binary payload:", len(remaining_binary))
print("[+] Final ELF size:", len(elf_data))
print("[+] Output:", OUTPUT)

# Inspect ELF header
fields = struct.unpack_from(
    "<16sHHIQQQIHHHHHH",
    elf_data
)

print("\nELF information:")
print("Machine:", hex(fields[2]))
print("Entry point:", hex(fields[4]))
print("Program header offset:", hex(fields[5]))
print("Section header offset:", hex(fields[6]))

print("\n[+] ELF identification successful")
