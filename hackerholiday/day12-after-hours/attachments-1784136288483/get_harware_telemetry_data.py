#!/usr/bin/env python3

import argparse
import base64
import binascii
import hashlib
import json
import re
import struct
import zlib
from pathlib import Path


CLASS_MARKERS = [
    b"Win32_HardwareTelemetry",
    "Win32_HardwareTelemetry".encode("utf-16le"),
]

PROPERTY_MARKERS = [
    b"ConfigData",
    "ConfigData".encode("utf-16le"),
]

# Base64 candidates.
# Minimum 40 characters to reduce false positives.
BASE64_RE = re.compile(
    rb"(?<![A-Za-z0-9+/=])"
    rb"[A-Za-z0-9+/]{40,}={0,2}"
    rb"(?![A-Za-z0-9+/=])"
)


# ----------------------------------------------------------------------
# Basic helpers
# ----------------------------------------------------------------------

def sha256(data):
    return hashlib.sha256(data).hexdigest()


def ascii_clean(data):
    """
    Remove NULL bytes and return printable ASCII.

    Example:

        b'P\\x00o\\x00w\\x00e\\x00r\\x00'

    becomes:

        Power
    """

    data = data.replace(b"\x00", b"")

    return "".join(
        chr(b) if 32 <= b <= 126 else "."
        for b in data
    )


def ascii_strings(data, minimum=4):
    """
    Extract printable ASCII strings after NULL-byte removal.
    """

    cleaned = data.replace(b"\x00", b"")

    regex = re.compile(
        rb"[\x20-\x7e]{%d,}" % minimum
    )

    for match in regex.finditer(cleaned):

        yield {
            "offset": match.start(),
            "value": match.group().decode(
                "ascii",
                errors="replace"
            )
        }


def find_all(data, marker):

    offsets = []

    start = 0

    while True:

        offset = data.find(
            marker,
            start
        )

        if offset == -1:
            break

        offsets.append(offset)

        start = offset + 1

    return offsets


# ----------------------------------------------------------------------
# Base64
# ----------------------------------------------------------------------

def decode_base64(value):
    """
    Validate and decode a complete Base64 candidate.
    """

    value = value.strip()

    # Remove whitespace.
    value = re.sub(
        rb"\s+",
        b"",
        value
    )

    if len(value) < 40:
        return None

    if len(value) % 4 != 0:
        return None

    if not re.fullmatch(
        rb"[A-Za-z0-9+/]*={0,2}",
        value
    ):
        return None

    try:

        return base64.b64decode(
            value,
            validate=True
        )

    except (
        ValueError,
        binascii.Error
    ):

        return None


def find_base64_candidates(data):

    candidates = []

    # --------------------------------------------------------------
    # ASCII Base64
    # --------------------------------------------------------------

    for match in BASE64_RE.finditer(data):

        value = match.group()

        decoded = decode_base64(value)

        if decoded is None:
            continue

        candidates.append({
            "offset": match.start(),
            "encoding": "ascii",
            "base64": value.decode(
                "ascii",
                errors="replace"
            ),
            "decoded": decoded
        })


    # --------------------------------------------------------------
    # UTF-16LE Base64
    # --------------------------------------------------------------

    regex = re.compile(
        rb"(?:[A-Za-z0-9+/=]\x00){40,}"
    )

    for match in regex.finditer(data):

        raw = match.group()

        try:

            value = raw.decode(
                "utf-16le"
            )

        except UnicodeDecodeError:

            continue

        encoded = value.encode(
            "ascii",
            errors="ignore"
        )

        decoded = decode_base64(
            encoded
        )

        if decoded is None:
            continue

        candidates.append({
            "offset": match.start(),
            "encoding": "utf-16le",
            "base64": value,
            "decoded": decoded
        })


    # --------------------------------------------------------------
    # Deduplicate
    # --------------------------------------------------------------

    unique = []

    seen = set()

    for candidate in candidates:

        digest = sha256(
            candidate["decoded"]
        )

        if digest in seen:
            continue

        seen.add(digest)

        unique.append(candidate)

    return unique


# ----------------------------------------------------------------------
# Deflate
# ----------------------------------------------------------------------

def decompress_deflate(data):

    results = []

    methods = [
        (
            "raw-deflate",
            -zlib.MAX_WBITS
        ),
        (
            "zlib-deflate",
            zlib.MAX_WBITS
        ),
    ]

    for name, wbits in methods:

        try:

            output = zlib.decompress(
                data,
                wbits
            )

            results.append({
                "method": name,
                "data": output
            })

        except zlib.error:

            pass


    # Try additional window sizes.
    for wbits in range(9, 16):

        try:

            output = zlib.decompress(
                data,
                wbits
            )

            results.append({
                "method": f"deflate-wbits-{wbits}",
                "data": output
            })

        except zlib.error:

            pass


    # Remove duplicate decompressed results.

    unique = []

    seen = set()

    for result in results:

        digest = sha256(
            result["data"]
        )

        if digest in seen:
            continue

        seen.add(digest)

        unique.append(result)

    return unique


# ----------------------------------------------------------------------
# PE inspection
# ----------------------------------------------------------------------

def inspect_pe(data):

    result = {
        "is_mz": data[:2] == b"MZ",
        "valid_pe": False,
        "is_dotnet_candidate": False,
    }

    if data[:2] != b"MZ":
        return result

    if len(data) < 0x40:
        return result

    try:

        pe_offset = struct.unpack_from(
            "<I",
            data,
            0x3C
        )[0]

    except struct.error:

        return result

    result["pe_header_offset"] = pe_offset

    if (
        pe_offset + 4 <= len(data)
        and
        data[
            pe_offset:
            pe_offset + 4
        ] == b"PE\x00\x00"
    ):

        result["valid_pe"] = True

        # A .NET assembly normally has a CLR directory.
        # We don't execute or load it; this is only a heuristic.
        result["is_dotnet_candidate"] = True

    return result


# ----------------------------------------------------------------------
# Analyze decoded/decompressed data
# ----------------------------------------------------------------------

def analyze_payload(data):

    return {
        "size": len(data),

        "sha256": sha256(data),

        "first_64_bytes_hex":
            data[:64].hex(),

        "ascii_null_removed":
            ascii_clean(data),

        "ascii_strings":
            list(ascii_strings(data)),

        "pe":
            inspect_pe(data),
    }


# ----------------------------------------------------------------------
# Search around HardwareTelemetry
# ----------------------------------------------------------------------

def process_file(path, radius):

    data = path.read_bytes()

    print()
    print("=" * 80)
    print(f"FILE: {path}")
    print(f"SIZE: {len(data):,}")
    print(f"SHA256: {sha256(data)}")
    print("=" * 80)

    # Find Win32_HardwareTelemetry.
    class_offsets = []

    for marker in CLASS_MARKERS:

        class_offsets.extend(
            find_all(
                data,
                marker
            )
        )

    class_offsets = sorted(
        set(class_offsets)
    )

    print(
        f"Win32_HardwareTelemetry hits: "
        f"{len(class_offsets)}"
    )

    records = []

    for class_number, class_offset in enumerate(
        class_offsets
    ):

        start = max(
            0,
            class_offset - radius
        )

        end = min(
            len(data),
            class_offset + radius
        )

        context = data[
            start:end
        ]

        # Find ConfigData around the class.
        config_offsets = []

        for marker in PROPERTY_MARKERS:

            for offset in find_all(
                context,
                marker
            ):

                config_offsets.append(
                    start + offset
                )

        config_offsets = sorted(
            set(config_offsets)
        )

        print(
            f"\n[CLASS {class_number}] "
            f"offset=0x{class_offset:x}"
        )

        print(
            f"ConfigData hits: "
            f"{len(config_offsets)}"
        )

        record = {
            "class_offset": class_offset,
            "class_offset_hex":
                hex(class_offset),

            "configdata_offsets":
                config_offsets,

            "candidates": []
        }

        # Search around both class and property.
        centers = [
            class_offset
        ] + config_offsets

        seen_candidates = set()

        for center in centers:

            search_start = max(
                0,
                center - radius
            )

            search_end = min(
                len(data),
                center + radius
            )

            chunk = data[
                search_start:
                search_end
            ]

            candidates = find_base64_candidates(
                chunk
            )

            for candidate in candidates:

                absolute_offset = (
                    search_start +
                    candidate["offset"]
                )

                decoded = candidate[
                    "decoded"
                ]

                digest = sha256(
                    decoded
                )

                if digest in seen_candidates:
                    continue

                seen_candidates.add(
                    digest
                )

                print()
                print(
                    "[+] BASE64 CANDIDATE"
                )

                print(
                    f"    Offset : "
                    f"0x{absolute_offset:x}"
                )

                print(
                    f"    Length : "
                    f"{len(candidate['base64'])}"
                )

                print(
                    f"    Decoded: "
                    f"{len(decoded)} bytes"
                )

                print(
                    f"    SHA256 : "
                    f"{sha256(decoded)}"
                )

                print(
                    "\n--- BASE64 DECODED ASCII ---"
                )

                print(
                    ascii_clean(decoded)
                )

                payload_record = {
                    "offset":
                        absolute_offset,

                    "offset_hex":
                        hex(absolute_offset),

                    "encoding":
                        candidate["encoding"],

                    "base64_length":
                        len(candidate["base64"]),

                    "base64":
                        candidate["base64"],

                    "decoded":
                        analyze_payload(decoded),

                    "decompressed": []
                }

                # --------------------------------------------------
                # Deflate
                # --------------------------------------------------

                decompressed = (
                    decompress_deflate(
                        decoded
                    )
                )

                if decompressed:

                    print(
                        "\n--- DEFLATE RESULTS ---"
                    )

                for result in decompressed:

                    output = result["data"]

                    info = analyze_payload(
                        output
                    )

                    print(
                        f"\n[+] Method: "
                        f"{result['method']}"
                    )

                    print(
                        f"    Size: "
                        f"{len(output)} bytes"
                    )

                    print(
                        f"    SHA256: "
                        f"{sha256(output)}"
                    )

                    print(
                        "\n--- DECOMPRESSED ASCII "
                        "(NULL BYTES REMOVED) ---"
                    )

                    print(
                        ascii_clean(output)
                    )

                    print(
                        "\n--- ASCII STRINGS ---"
                    )

                    for string in info[
                        "ascii_strings"
                    ]:

                        print(
                            f"0x{string['offset']:x}: "
                            f"{string['value']}"
                        )

                    print(
                        "\n--- PE INFO ---"
                    )

                    print(
                        json.dumps(
                            info["pe"],
                            indent=2
                        )
                    )

                    payload_record[
                        "decompressed"
                    ].append({
                        "method":
                            result["method"],

                        "data":
                            info
                    })

                record[
                    "candidates"
                ].append(
                    payload_record
                )

        records.append(record)

    return {
        "file": str(path),
        "size": len(data),
        "sha256": sha256(data),
        "hardware_telemetry_hits":
            len(class_offsets),
        "records": records
    }


# ----------------------------------------------------------------------
# Save binary payloads
# ----------------------------------------------------------------------

def save_payloads(results, output):

    payload_dir = (
        output /
        "payloads"
    )

    payload_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    saved = []

    for file_result in results:

        source_name = Path(
            file_result["file"]
        ).name

        for class_number, record in enumerate(
            file_result["records"]
        ):

            for candidate_number, candidate in enumerate(
                record["candidates"]
            ):

                base_name = (
                    f"{source_name}"
                    f"_class{class_number}"
                    f"_candidate{candidate_number}"
                )

                # ----------------------------------------------
                # Base64 decoded binary
                # ----------------------------------------------

                decoded = base64.b64decode(
                    candidate["base64"],
                    validate=True
                )

                decoded_file = (
                    payload_dir /
                    f"{base_name}.decoded.bin"
                )

                decoded_file.write_bytes(
                    decoded
                )

                candidate[
                    "decoded_file"
                ] = str(decoded_file)


                # ----------------------------------------------
                # Decompressed binary
                # ----------------------------------------------

                for index, result in enumerate(
                    decompress_deflate(decoded),
                    1
                ):

                    decompressed_file = (
                        payload_dir /
                        f"{base_name}"
                        f".{index}.decompressed.bin"
                    )

                    decompressed_file.write_bytes(
                        result["data"]
                    )

                    saved.append(
                        str(decompressed_file)
                    )

                    # Find matching report entry.
                    for item in candidate[
                        "decompressed"
                    ]:

                        if (
                            item["method"]
                            ==
                            result["method"]
                        ):

                            item[
                                "output_file"
                            ] = str(
                                decompressed_file
                            )

    return saved


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description=(
            "Extract Win32_HardwareTelemetry.ConfigData "
            "from an offline WMI repository."
        )
    )

    parser.add_argument(
        "repository",
        help=(
            "WMI repository directory "
            "or OBJECTS.DATA"
        )
    )

    parser.add_argument(
        "-o",
        "--output",
        default="telemetry_output",
        help="Output directory"
    )

    parser.add_argument(
        "-r",
        "--radius",
        type=int,
        default=65536,
        help=(
            "Bytes to search around "
            "WMI class/property"
        )
    )

    args = parser.parse_args()

    repository = Path(
        args.repository
    ).expanduser().resolve()

    output = Path(
        args.output
    ).expanduser().resolve()

    output.mkdir(
        parents=True,
        exist_ok=True
    )

    if not repository.exists():

        print(
            f"[!] Not found: {repository}"
        )

        return

    if repository.is_file():

        files = [
            repository
        ]

    else:

        files = [
            p
            for p in repository.rglob("*")
            if p.is_file()
        ]

    results = []

    for path in files:

        try:

            result = process_file(
                path,
                args.radius
            )

            results.append(
                result
            )

        except Exception as e:

            print(
                f"[!] Error processing "
                f"{path}: {e}"
            )

    payload_files = save_payloads(
        results,
        output
    )

    report = {
        "tool":
            "wmi_hardware_telemetry_extract",

        "repository":
            str(repository),

        "read_only":
            True,

        "files":
            results,

        "payload_files":
            payload_files
    }

    report_file = (
        output /
        "hardware_telemetry.json"
    )

    report_file.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print()
    print("=" * 80)
    print("FINISHED")
    print("=" * 80)

    print(
        f"Report: {report_file}"
    )

    print(
        f"Payload directory: "
        f"{output / 'payloads'}"
    )

    print()
    print(
        "[*] Extracted files were NOT executed."
    )


if __name__ == "__main__":
    main()
