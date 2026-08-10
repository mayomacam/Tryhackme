#!/usr/bin/env python3

import argparse
import base64
import binascii
import csv
import json
import re
from pathlib import Path


BASE64_RE = re.compile(r"^[A-Za-z0-9+/]*={0,2}$")


def decode_base64(value):
    """
    Return decoded bytes if value is syntactically valid Base64.
    Otherwise return None.
    """

    value = value.strip()

    if not value:
        return None

    # Base64 length must normally be divisible by 4
    if len(value) % 4 != 0:
        return None

    # Only Base64 alphabet + optional '=' padding
    if not BASE64_RE.fullmatch(value):
        return None

    # '=' is only allowed at the end
    if "=" in value[:-2]:
        return None

    try:
        decoded = base64.b64decode(value, validate=True)

        if not decoded:
            return None

        return decoded

    except (ValueError, binascii.Error):
        return None


def print_result(filename, location, value, decoded):

    print("=" * 80)

    print(f"File    : {filename}")
    print(f"Location: {location}")
    print(f"String  : {value}")
    print(f"Decoded : {decoded!r}")

    # Try to show readable text too
    try:
        text = decoded.decode("utf-8")

        if all(c.isprintable() or c in "\r\n\t" for c in text):
            print(f"Text    : {text}")

    except UnicodeDecodeError:
        pass

    print()


def scan_string(filename, location, value):

    if not isinstance(value, str):
        return

    value = value.strip()

    decoded = decode_base64(value)

    if decoded is not None:
        print_result(
            filename,
            location,
            value,
            decoded
        )


def scan_json(path):

    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            data = json.load(f)
    except Exception as e:
        print(f"[!] Could not read {path}: {e}")
        return

    def walk(obj, location="root"):

        if isinstance(obj, dict):

            for key, value in obj.items():

                new_location = f"{location}.{key}"

                if isinstance(value, str):
                    scan_string(
                        str(path),
                        new_location,
                        value
                    )

                else:
                    walk(value, new_location)

        elif isinstance(obj, list):

            for i, value in enumerate(obj):

                new_location = f"{location}[{i}]"

                if isinstance(value, str):
                    scan_string(
                        str(path),
                        new_location,
                        value
                    )

                else:
                    walk(value, new_location)

    walk(data)


def scan_csv(path):

    try:
        with path.open(
            "r",
            newline="",
            encoding="utf-8",
            errors="ignore"
        ) as f:

            reader = csv.DictReader(f)

            for row_number, row in enumerate(reader, 2):

                for column, value in row.items():

                    if value:
                        scan_string(
                            str(path),
                            f"row {row_number}, column {column}",
                            value
                        )

    except Exception as e:
        print(f"[!] Could not read {path}: {e}")


def scan_tsv(path):

    try:
        with path.open(
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as f:

            header = f.readline().rstrip("\n").split("\t")

            for line_number, line in enumerate(f, 2):

                fields = line.rstrip("\n").split("\t")

                for i, value in enumerate(fields):

                    column = (
                        header[i]
                        if i < len(header)
                        else f"column_{i}"
                    )

                    scan_string(
                        str(path),
                        f"line {line_number}, column {column}",
                        value
                    )

    except Exception as e:
        print(f"[!] Could not read {path}: {e}")


def scan_text(path):

    try:
        with path.open(
            "r",
            encoding="utf-8",
            errors="ignore"
        ) as f:

            for line_number, line in enumerate(f, 1):

                scan_string(
                    str(path),
                    f"line {line_number}",
                    line
                )

    except Exception as e:
        print(f"[!] Could not read {path}: {e}")


def scan_file(path):

    suffix = path.suffix.lower()

    if suffix == ".json":
        scan_json(path)

    elif suffix == ".csv":
        scan_csv(path)

    elif suffix == ".tsv":
        scan_tsv(path)

    else:
        scan_text(path)


def main():

    parser = argparse.ArgumentParser(
        description="Find and decode Base64 strings in WMI forensic output."
    )

    parser.add_argument(
        "input",
        help="WMI report directory or individual file"
    )

    args = parser.parse_args()

    input_path = Path(args.input).expanduser().resolve()

    if not input_path.exists():
        print(f"[!] Not found: {input_path}")
        return

    print("=" * 80)
    print("WMI BASE64 FORENSIC SCANNER")
    print("=" * 80)
    print(f"Input: {input_path}")
    print()

    if input_path.is_file():

        scan_file(input_path)

    else:

        # Scan files produced by wmi_repo_forensics.py
        allowed = {
            ".json",
            ".csv",
            ".tsv",
            ".txt"
        }

        files = [
            p for p in input_path.rglob("*")
            if p.is_file() and p.suffix.lower() in allowed
        ]

        if not files:
            print("[!] No supported WMI report files found.")
            return

        print(f"[*] Found {len(files)} files")
        print()

        for path in sorted(files):

            print(f"[*] Scanning: {path}")

            scan_file(path)

    print("=" * 80)
    print("Scan complete")
    print("=" * 80)


if __name__ == "__main__":
    main()
