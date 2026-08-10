#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
from pathlib import Path


PROCESS_MARKERS = [
    b"Win32_Process",
    b"Win32_Process\x00",
    b"Win32_Process\x00\x00",
    b"__InstanceCreationEvent",
    b"__InstanceDeletionEvent",
    b"__InstanceModificationEvent",
]


PROCESS_PROPERTIES = [
    "Caption",
    "CommandLine",
    "CreationClassName",
    "CreationDate",
    "CSCreationClassName",
    "CSName",
    "Description",
    "ExecutablePath",
    "ExecutionState",
    "Handle",
    "HandleCount",
    "InstallDate",
    "KernelModeTime",
    "MaximumWorkingSetSize",
    "MinimumWorkingSetSize",
    "Name",
    "OSCreationClassName",
    "OSName",
    "OtherOperationCount",
    "OtherTransferCount",
    "PageFaults",
    "PageFileUsage",
    "ParentProcessId",
    "PeakPageFileUsage",
    "PeakVirtualSize",
    "PeakWorkingSetSize",
    "Priority",
    "PrivatePageCount",
    "ProcessId",
    "QuotaNonPagedPoolUsage",
    "QuotaPagedPoolUsage",
    "QuotaPeakNonPagedPoolUsage",
    "QuotaPeakPagedPoolUsage",
    "ReadOperationCount",
    "ReadTransferCount",
    "SessionId",
    "Status",
    "TerminationDate",
    "ThreadCount",
    "UserModeTime",
    "VirtualSize",
    "WindowsVersion",
    "WorkingSetSize",
    "WriteOperationCount",
    "WriteTransferCount",
]


def printable_ascii(data):
    return "".join(
        chr(x) if 32 <= x <= 126 else "."
        for x in data
    )


def extract_ascii_strings(data, minimum=4):
    regex = re.compile(rb"[\x20-\x7e]{%d,}" % minimum)

    for match in regex.finditer(data):
        yield match.start(), match.group().decode(
            "ascii",
            errors="replace"
        )


def extract_utf16_strings(data, minimum=4):
    regex = re.compile(
        rb"(?:[\x20-\x7e]\x00){%d,}" % minimum
    )

    for match in regex.finditer(data):
        try:
            value = match.group().decode(
                "utf-16le",
                errors="replace"
            )

            yield match.start(), value

        except UnicodeDecodeError:
            pass


def find_markers(data):

    hits = []

    for marker in PROCESS_MARKERS:

        start = 0

        while True:

            offset = data.find(marker, start)

            if offset == -1:
                break

            hits.append({
                "offset": offset,
                "marker": marker.decode(
                    "ascii",
                    errors="replace"
                )
            })

            start = offset + 1

    return sorted(
        hits,
        key=lambda x: x["offset"]
    )


def nearby_strings(data, offset, radius):

    start = max(0, offset - radius)
    end = min(len(data), offset + radius)

    chunk = data[start:end]

    results = []

    for local_offset, value in extract_ascii_strings(chunk):

        results.append({
            "offset": start + local_offset,
            "encoding": "ascii",
            "value": value
        })

    for local_offset, value in extract_utf16_strings(chunk):

        results.append({
            "offset": start + local_offset,
            "encoding": "utf-16le",
            "value": value
        })

    results.sort(key=lambda x: x["offset"])

    return results


def find_process_properties(strings):

    found = []

    for item in strings:

        value = item["value"]

        for prop in PROCESS_PROPERTIES:

            # ASCII property names
            if prop.lower() in value.lower():

                found.append({
                    "property": prop,
                    "offset": item["offset"],
                    "encoding": item["encoding"],
                    "value": value
                })

    return found


def extract_command_lines(strings):

    results = []

    interesting = [
        "cmd.exe",
        "powershell",
        "pwsh",
        "wscript",
        "cscript",
        "mshta",
        "rundll32",
        "regsvr32",
        "wmic",
        "bash",
        "python",
        "perl",
        "java",
        "curl",
        "wget",
        "http://",
        "https://",
    ]

    for item in strings:

        value_lower = item["value"].lower()

        if any(
            x in value_lower
            for x in interesting
        ):

            results.append(item)

    return results


def carve_file(path, radius):

    data = path.read_bytes()

    sha256 = hashlib.sha256(data).hexdigest()

    print(
        f"[+] {path} "
        f"({len(data):,} bytes)"
    )

    print(
        f"    SHA256: {sha256}"
    )

    markers = find_markers(data)

    print(
        f"    Process-related markers: "
        f"{len(markers)}"
    )

    records = []

    for marker in markers:

        offset = marker["offset"]

        strings = nearby_strings(
            data,
            offset,
            radius
        )

        properties = find_process_properties(
            strings
        )

        commands = extract_command_lines(
            strings
        )

        start = max(
            0,
            offset - radius
        )

        end = min(
            len(data),
            offset + radius
        )

        raw = data[start:end]

        records.append({
            "file": str(path),
            "marker": marker["marker"],
            "offset": offset,
            "offset_hex": hex(offset),
            "context_start": start,
            "context_end": end,
            "properties": properties,
            "possible_command_lines": commands,
            "strings": strings,
            "raw_hex": raw.hex(),
            "raw_ascii": printable_ascii(raw),
        })

    return {
        "file": str(path),
        "size": len(data),
        "sha256": sha256,
        "markers": len(markers),
        "records": records,
    }


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Carve Win32_Process evidence from "
            "an offline WMI repository."
        )
    )

    parser.add_argument(
        "repository",
        help=(
            "WMI repository directory or "
            "individual OBJECTS.DATA"
        )
    )

    parser.add_argument(
        "-o",
        "--output",
        default="wmi_process_output",
        help="Output directory"
    )

    parser.add_argument(
        "-r",
        "--radius",
        type=int,
        default=4096,
        help="Bytes around each process marker"
    )

    args = parser.parse_args()

    repo = Path(
        args.repository
    ).expanduser().resolve()

    output = Path(
        args.output
    ).expanduser().resolve()

    output.mkdir(
        parents=True,
        exist_ok=True
    )

    if repo.is_file():

        files = [repo]

    else:

        files = [
            p for p in repo.rglob("*")
            if p.is_file()
        ]

    results = {
        "tool": "wmi_process_carver",
        "repository": str(repo),
        "files": [],
    }

    for path in files:

        try:

            result = carve_file(
                path,
                args.radius
            )

            results["files"].append(
                result
            )

        except Exception as e:

            print(
                f"[!] Error reading {path}: {e}"
            )

    json_file = (
        output /
        "wmi_process_evidence.json"
    )

    json_file.write_text(
        json.dumps(
            results,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    # Human-readable report
    report = output / "process_report.txt"

    with report.open(
        "w",
        encoding="utf-8"
    ) as f:

        for file_result in results["files"]:

            f.write(
                "=" * 100 + "\n"
            )

            f.write(
                f"FILE: {file_result['file']}\n"
            )

            f.write(
                f"SIZE: {file_result['size']:,}\n"
            )

            f.write(
                f"SHA256: {file_result['sha256']}\n"
            )

            f.write(
                f"MARKERS: {file_result['markers']}\n"
            )

            f.write(
                "=" * 100 + "\n\n"
            )

            for number, record in enumerate(
                file_result["records"],
                1
            ):

                f.write(
                    f"[PROCESS RECORD {number}]\n"
                )

                f.write(
                    f"Marker : "
                    f"{record['marker']}\n"
                )

                f.write(
                    f"Offset : "
                    f"{record['offset']} "
                    f"({record['offset_hex']})\n"
                )

                f.write("\n--- PROPERTIES ---\n")

                for prop in record["properties"]:

                    f.write(
                        f"{prop['property']}: "
                        f"{prop['value']}\n"
                    )

                f.write(
                    "\n--- POSSIBLE COMMAND LINES ---\n"
                )

                for cmd in record[
                    "possible_command_lines"
                ]:

                    f.write(
                        f"[{cmd['encoding']}] "
                        f"{cmd['value']}\n"
                    )

                f.write(
                    "\n--- STRINGS ---\n"
                )

                for string in record["strings"]:

                    f.write(
                        f"0x{string['offset']:x} "
                        f"[{string['encoding']}] "
                        f"{string['value']}\n"
                    )

                f.write(
                    "\n--- RAW ASCII ---\n"
                )

                f.write(
                    record["raw_ascii"]
                )

                f.write(
                    "\n\n"
                )

    print()
    print("=" * 70)
    print("COMPLETE")
    print("=" * 70)

    print(
        f"JSON   : {json_file}"
    )

    print(
        f"Report : {report}"
    )


if __name__ == "__main__":
    main()
