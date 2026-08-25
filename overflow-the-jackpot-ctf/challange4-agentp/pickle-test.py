#!/usr/bin/env python3

import argparse
import base64
import pickle
import ast


def decode_value(value):
    try:
        decoded_bytes = base64.b64decode(value)
        obj = pickle.loads(decoded_bytes)

        print("[+] Decoded object:")
        print(repr(obj))

    except Exception as e:
        print(f"[-] Decode failed: {e}")


def encode_value(value):
    try:
        # Convert command-line representation into a Python object
        obj = ast.literal_eval(value)

        # Pickle it
        pickled = pickle.dumps(obj, protocol=4)

        # Base64 encode
        encoded = base64.b64encode(pickled).decode()

        print("[+] Base64 encoded pickle:")
        print(encoded)

    except Exception as e:
        print(f"[-] Encode failed: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Base64 Pickle encoder/decoder"
    )

    group = parser.add_mutually_exclusive_group(required=True)

    group.add_argument(
        "-d",
        "--decode",
        metavar="VALUE",
        help="Decode Base64-encoded pickle"
    )

    group.add_argument(
        "-e",
        "--encode",
        metavar="VALUE",
        help="Encode a Python object as Base64-encoded pickle"
    )

    args = parser.parse_args()

    if args.decode:
        decode_value(args.decode)

    elif args.encode:
        encode_value(args.encode)


if __name__ == "__main__":
    main()
