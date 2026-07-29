#!/usr/bin/env python3

import argparse
import pathlib
import sys
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

# IV recovered from the malware
IV = bytes.fromhex("4b7a9c2e1f8d3a6b4b7a9c2e1f8d3a6b")


def parse_key(key_str):
    """
    Accepts either:
        - 64 hex characters
        - 32-character ASCII key
    """

    key_str = key_str.strip()

    # Hex key
    if len(key_str) == 64:
        try:
            return bytes.fromhex(key_str)
        except ValueError:
            pass

    # Raw ASCII key
    key = bytes.fromhex(key_str)

    if len(key) != 32:
        raise ValueError(
            "AES-256 requires a 32-byte key "
            "(or 64 hex characters)."
        )

    return key


def decrypt_file(path, key, keep=False):

    data = pathlib.Path(path).read_bytes()

    cipher = AES.new(key, AES.MODE_CBC, IV)

    plaintext = unpad(cipher.decrypt(data), AES.block_size)

    outfile = pathlib.Path(path)

    if outfile.suffix == ".bin":
        outfile = outfile.with_suffix("")
    else:
        outfile = outfile.with_suffix(".dec")

    outfile.write_bytes(plaintext)

    if not keep:
        pathlib.Path(path).unlink()

    print(f"[+] {path} -> {outfile}")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "target",
        help="Encrypted file or directory"
    )

    parser.add_argument(
        "-k",
        "--key",
        required=True,
        help="AES key (32 ASCII chars or 64 hex chars)"
    )

    parser.add_argument(
        "--keep",
        action="store_true",
        help="Keep encrypted files"
    )

    args = parser.parse_args()

    key = parse_key(args.key)

    target = pathlib.Path(args.target)

    if target.is_file():
        decrypt_file(target, key, args.keep)

    elif target.is_dir():

        for f in target.rglob("*.bin"):
            print("Key length:", len(key))
            print("Key:", key.hex())
            print("IV length:", len(IV))
            try:
                decrypt_file(f, key, args.keep)
            except Exception as e:
                print(f"[-] {f}: {e}")

    else:
        print("Target not found.")
        sys.exit(1)


if __name__ == "__main__":
    main()
