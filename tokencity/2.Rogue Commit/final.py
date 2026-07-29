#!/usr/bin/env python3

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import os

KEY = bytes.fromhex("5f4514434fc47f1f661d8a73806fd436")
IV = bytes.fromhex("4b7a9c2e1f8d3a6b4b7a9c2e1f8d3a6b")

FILES = [
    "ai.bin",
    "dataset.bin",
    "vpn.bin",
    "notes.bin",
]


def guess_extension(data):
    if data.startswith(b"%PDF"):
        return ".pdf"

    if data.startswith(b"PK\x03\x04"):
        return ".zip"

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"

    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"

    if data.startswith(b"source_id,"):
        return ".csv"

    return ".txt"


for filename in FILES:

    print(f"[+] Decrypting {filename}")

    with open(filename, "rb") as f:
        ciphertext = f.read()

    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    plaintext = cipher.decrypt(ciphertext)

    try:
        plaintext = unpad(plaintext, AES.block_size)
        print("    [+] PKCS#7 padding removed")
    except ValueError:
        print("    [!] Invalid padding, writing raw plaintext")

    print(f"    Header: {repr(plaintext[:32])}")

    ext = guess_extension(plaintext)

    outfile = os.path.splitext(filename)[0] + ext

    with open(outfile, "wb") as f:
        f.write(plaintext)

    print(f"    [+] Saved as {outfile}\n")

print("[+] Finished.")
