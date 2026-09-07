#!/usr/bin/env python3

"""
elf_runtime_trace.py

Unified runtime tracer for ELF binaries using GDB Python.

Features
--------
- Single-step every executed machine instruction
- Instruction address, bytes, assembly
- Registers in HEX + decimal + ASCII
- Printable strings pointed to by registers
- Function name / source line when symbols exist
- Local variables / arguments when DWARF symbols exist
- Detect libc comparison functions:
    strcmp
    strncmp
    strcasecmp
    strncasecmp
    memcmp
    bcmp
- Print both comparison operands
- Print HEX + ASCII for memory comparisons
- Detect assembly comparison instructions:
    cmp
    test
    cmps*
- Signal / crash / process exit logging

Requirements
------------
Linux
Python 3
GDB with Python support

Example
-------
python3 elf_runtime_trace.py ./program

python3 elf_runtime_trace.py ./program arg1 arg2

Output
------
elf_runtime_trace.log
"""

import os
import sys
import shlex
import shutil
import subprocess
import tempfile


# ============================================================
# CONFIGURATION
# ============================================================

MAX_STEPS = 100000

# Maximum amount of memory inspected when a register points
# to something that looks like a string.
MEMORY_STRING_SIZE = 256

# Maximum bytes dumped for memcmp/bcmp.
MAX_COMPARE_BYTES = 256

OUTPUT_FILE = "elf_runtime_trace.log"


# ============================================================
# LOCAL ENVIRONMENT CHECKS
# ============================================================

def check_environment(binary):
    if not os.path.isfile(binary):
        print(f"[!] File not found: {binary}")
        sys.exit(1)

    if not os.access(binary, os.R_OK):
        print(f"[!] Cannot read file: {binary}")
        sys.exit(1)

    if shutil.which("gdb") is None:
        print("[!] GDB is not installed.")
        print()
        print("Debian / Ubuntu:")
        print("    sudo apt install gdb")
        print()
        print("RHEL / Rocky / AlmaLinux / Fedora:")
        print("    sudo dnf install gdb")
        sys.exit(1)


# ============================================================
# GENERATE GDB PYTHON SCRIPT
# ============================================================

def create_gdb_script(logfile):

    script = r'''
import gdb
import re


MAX_STEPS = __MAX_STEPS__
MEMORY_STRING_SIZE = __MEMORY_STRING_SIZE__
MAX_COMPARE_BYTES = __MAX_COMPARE_BYTES__
LOGFILE = r"""__LOGFILE__"""


step_counter = 0
seen_strings = set()


# ============================================================
# LOGGING
# ============================================================

def log(text=""):
    with open(
        LOGFILE,
        "a",
        encoding="utf-8",
        errors="replace"
    ) as f:
        f.write(str(text) + "\n")


def separator(char="="):
    log(char * 120)


# ============================================================
# MEMORY HELPERS
# ============================================================

def read_memory(address, size):
    if size <= 0:
        return b""

    try:
        inferior = gdb.selected_inferior()
        memory = inferior.read_memory(address, size)
        return bytes(memory)

    except Exception:
        return None


def printable_ascii(data):
    if not data:
        return ""

    output = []

    for value in data:
        if 32 <= value <= 126:
            output.append(chr(value))

        elif value == 9:
            output.append("\\t")

        elif value == 10:
            output.append("\\n")

        elif value == 13:
            output.append("\\r")

        else:
            output.append(".")

    return "".join(output)


def hex_preview(data):
    if not data:
        return ""

    return " ".join(
        f"{byte:02x}"
        for byte in data
    )


def extract_c_string(address, maximum=MEMORY_STRING_SIZE):
    data = read_memory(address, maximum)

    if not data:
        return None

    if b"\x00" in data:
        data = data.split(b"\x00", 1)[0]

    if len(data) < 2:
        return None

    printable = 0

    for value in data:
        if (
            32 <= value <= 126
            or value in (9, 10, 13)
        ):
            printable += 1

    ratio = printable / len(data)

    if ratio < 0.70:
        return None

    try:
        return data.decode(
            "utf-8",
            errors="replace"
        )
    except Exception:
        return None


def integer_to_ascii(value, bits):
    try:
        size = bits // 8

        raw_little = int(value).to_bytes(
            size,
            "little",
            signed=False
        )

        raw_big = int(value).to_bytes(
            size,
            "big",
            signed=False
        )

        return (
            printable_ascii(raw_little),
            printable_ascii(raw_big)
        )

    except Exception:
        return "", ""


# ============================================================
# ARCHITECTURE
# ============================================================

def get_architecture():
    try:
        return gdb.selected_frame().architecture().name()

    except Exception:
        return "unknown"


def get_bitness():
    arch = get_architecture().lower()

    if "x86-64" in arch:
        return 64

    if "aarch64" in arch:
        return 64

    if "i386" in arch:
        return 32

    return 64


def get_register_names():
    arch = get_architecture().lower()

    if "x86-64" in arch:
        return [
            "rax", "rbx", "rcx", "rdx",
            "rsi", "rdi",
            "rbp", "rsp",
            "r8", "r9", "r10", "r11",
            "r12", "r13", "r14", "r15",
            "rip",
            "eflags"
        ]

    if "i386" in arch:
        return [
            "eax", "ebx", "ecx", "edx",
            "esi", "edi",
            "ebp", "esp",
            "eip",
            "eflags"
        ]

    if "aarch64" in arch:
        registers = [
            f"x{i}"
            for i in range(31)
        ]

        registers += [
            "sp",
            "pc",
            "cpsr"
        ]

        return registers

    return []


def get_register(name):
    try:
        return int(
            gdb.parse_and_eval(
                "$" + name
            )
        )

    except Exception:
        return None


def get_pc():
    for register in (
        "pc",
        "rip",
        "eip"
    ):
        value = get_register(register)

        if value is not None:
            return value

    raise RuntimeError(
        "Unable to obtain program counter"
    )


# ============================================================
# INSTRUCTION
# ============================================================

def current_instruction():
    try:
        pc = get_pc()

        arch = gdb.selected_frame().architecture()

        instructions = arch.disassemble(
            pc,
            count=1
        )

        if not instructions:
            return None

        instruction = instructions[0]

        return {
            "address": pc,
            "asm": instruction.get(
                "asm",
                "?"
            ),
            "length": instruction.get(
                "length",
                0
            )
        }

    except Exception:
        return None


def show_instruction():
    instruction = current_instruction()

    if not instruction:
        log(
            "INSTRUCTION  : <unavailable>"
        )
        return

    address = instruction["address"]
    length = instruction["length"]
    asm = instruction["asm"]

    raw = read_memory(
        address,
        length
    )

    log(
        f"ADDRESS      : 0x{address:016x}"
    )

    log(
        f"BYTES        : {hex_preview(raw)}"
    )

    log(
        f"INSTRUCTION  : {asm}"
    )


# ============================================================
# SOURCE / SYMBOLS
# ============================================================

def show_source():
    try:
        frame = gdb.selected_frame()

        function = frame.name()

        if function:
            log(
                f"FUNCTION     : {function}"
            )

        sal = frame.find_sal()

        if sal and sal.symtab:
            log(
                f"SOURCE       : "
                f"{sal.symtab.filename}:{sal.line}"
            )

    except Exception:
        pass


# ============================================================
# REGISTERS
# ============================================================

def show_registers():
    log("")
    log("[REGISTERS]")

    bits = get_bitness()

    mask = (
        1 << bits
    ) - 1

    for register in get_register_names():

        value = get_register(register)

        if value is None:
            continue

        unsigned = value & mask

        ascii_little, ascii_big = integer_to_ascii(
            unsigned,
            bits
        )

        log(
            f"{register:8s} "
            f"HEX=0x{unsigned:0{bits // 4}x} "
            f"DEC={unsigned:<20d} "
            f"ASCII_LE={ascii_little!r} "
            f"ASCII_BE={ascii_big!r}"
        )


# ============================================================
# STRINGS POINTED TO BY REGISTERS
# ============================================================

def show_register_strings():
    log("")
    log("[REGISTER POINTER STRINGS]")

    found = False

    for register in get_register_names():

        address = get_register(register)

        if address is None:
            continue

        # Ignore null / very low addresses.
        if address < 0x1000:
            continue

        text = extract_c_string(
            address
        )

        if not text:
            continue

        found = True

        escaped = (
            text
            .replace("\n", "\\n")
            .replace("\r", "\\r")
            .replace("\t", "\\t")
        )

        log(
            f"{register:8s} -> "
            f"0x{address:x} -> "
            f"{escaped!r}"
        )

        if text not in seen_strings:
            seen_strings.add(text)

            log(
                f"NEW_STRING   : {escaped!r}"
            )

    if not found:
        log("<none>")


# ============================================================
# DEBUG VARIABLES
# ============================================================

def show_frame_arguments():
    log("")
    log("[FUNCTION ARGUMENTS]")

    try:
        frame = gdb.selected_frame()
        block = frame.block()

        found = False
        printed = set()

        while block:

            for symbol in block:

                try:
                    if not symbol.is_argument:
                        continue

                    name = symbol.name

                    if not name:
                        continue

                    if name in printed:
                        continue

                    value = symbol.value(
                        frame
                    )

                    printed.add(name)
                    found = True

                    log(
                        f"{name} = {value}"
                    )

                except Exception:
                    pass

            if block.function:
                break

            block = block.superblock

        if not found:
            log(
                "<no debug arguments available>"
            )

    except Exception:
        log(
            "<no debug arguments available>"
        )


def show_local_variables():
    log("")
    log("[LOCAL VARIABLES]")

    try:
        frame = gdb.selected_frame()
        block = frame.block()

        found = False
        printed = set()

        while block:

            for symbol in block:

                try:
                    if symbol.is_argument:
                        continue

                    if not symbol.is_variable:
                        continue

                    name = symbol.name

                    if not name:
                        continue

                    if name in printed:
                        continue

                    value = symbol.value(
                        frame
                    )

                    printed.add(name)
                    found = True

                    log(
                        f"{name} = {value}"
                    )

                except Exception:
                    pass

            if block.function:
                break

            block = block.superblock

        if not found:
            log(
                "<no debug local variables available>"
            )

    except Exception:
        log(
            "<no debug local variables available>"
        )


# ============================================================
# FUNCTION ARGUMENT ABI
# ============================================================

def get_function_argument(index):
    """
    Basic argument lookup for supported architectures.

    x86-64 System V:
        RDI RSI RDX RCX R8 R9

    x86 32-bit:
        stack-based arguments

    AArch64:
        X0-X7
    """

    arch = get_architecture().lower()

    # --------------------------------------------------------
    # x86-64 System V ABI
    # --------------------------------------------------------

    if "x86-64" in arch:

        registers = [
            "rdi",
            "rsi",
            "rdx",
            "rcx",
            "r8",
            "r9"
        ]

        if index < len(registers):
            return get_register(
                registers[index]
            )

        return None

    # --------------------------------------------------------
    # AArch64 ABI
    # --------------------------------------------------------

    if "aarch64" in arch:

        if index <= 7:
            return get_register(
                f"x{index}"
            )

        return None

    # --------------------------------------------------------
    # x86 32-bit cdecl
    # --------------------------------------------------------

    if "i386" in arch:

        esp = get_register("esp")

        if esp is None:
            return None

        address = (
            esp
            + 4
            + index * 4
        )

        data = read_memory(
            address,
            4
        )

        if not data:
            return None

        return int.from_bytes(
            data,
            "little"
        )

    return None


# ============================================================
# LIBC COMPARISON FUNCTIONS
# ============================================================

STRING_COMPARE_FUNCTIONS = {
    "strcmp",
    "__strcmp_avx2",
    "__strcmp_avx2_rtm",
    "__strcmp_evex",
    "__strcmp_sse2",
    "__strcmp_sse2_unaligned",
    "strcasecmp",
    "__strcasecmp",
    "strcoll"
}


STRING_N_COMPARE_FUNCTIONS = {
    "strncmp",
    "__strncmp_avx2",
    "__strncmp_evex",
    "__strncmp_sse2",
    "strncasecmp",
    "__strncasecmp"
}


MEMORY_COMPARE_FUNCTIONS = {
    "memcmp",
    "__memcmp_avx2_movbe",
    "__memcmp_evex_movbe",
    "__memcmp_sse2",
    "bcmp"
}


def normalize_function_name(name):
    if not name:
        return None

    # Strip PLT suffix.
    name = name.split("@")[0]

    # Strip GDB offset display.
    name = name.split("+")[0]

    return name


def log_string_argument(label, address):
    if address is None:
        log(
            f"{label:<12}: <unavailable>"
        )
        return

    text = extract_c_string(
        address
    )

    log(
        f"{label} PTR : 0x{address:x}"
    )

    if text is None:
        data = read_memory(
            address,
            64
        )

        log(
            f"{label} HEX : {hex_preview(data)}"
        )

        log(
            f"{label} ASCII: {printable_ascii(data)!r}"
        )

    else:
        log(
            f"{label}     : {text!r}"
        )


def inspect_compare_function():
    try:
        frame = gdb.selected_frame()

        original_name = frame.name()

        name = normalize_function_name(
            original_name
        )

        if not name:
            return

        # ====================================================
        # strcmp / strcasecmp
        # ====================================================

        if (
            name in STRING_COMPARE_FUNCTIONS
            or name.startswith("__strcmp")
            or name.startswith("__strcasecmp")
        ):

            arg1 = get_function_argument(0)
            arg2 = get_function_argument(1)

            log("")
            separator("-")
            log(
                f"[STRING COMPARE: {original_name}]"
            )

            log_string_argument(
                "ARG1",
                arg1
            )

            log_string_argument(
                "ARG2",
                arg2
            )

            separator("-")

            return

        # ====================================================
        # strncmp / strncasecmp
        # ====================================================

        if (
            name in STRING_N_COMPARE_FUNCTIONS
            or name.startswith("__strncmp")
            or name.startswith("__strncasecmp")
        ):

            arg1 = get_function_argument(0)
            arg2 = get_function_argument(1)
            size = get_function_argument(2)

            log("")
            separator("-")
            log(
                f"[BOUNDED STRING COMPARE: {original_name}]"
            )

            log(
                f"LENGTH       : {size}"
            )

            log_string_argument(
                "ARG1",
                arg1
            )

            log_string_argument(
                "ARG2",
                arg2
            )

            separator("-")

            return

        # ====================================================
        # memcmp / bcmp
        # ====================================================

        if (
            name in MEMORY_COMPARE_FUNCTIONS
            or name.startswith("__memcmp")
        ):

            arg1 = get_function_argument(0)
            arg2 = get_function_argument(1)
            size = get_function_argument(2)

            if size is None:
                return

            dump_size = min(
                max(size, 0),
                MAX_COMPARE_BYTES
            )

            buffer1 = (
                read_memory(
                    arg1,
                    dump_size
                )
                if arg1
                else None
            )

            buffer2 = (
                read_memory(
                    arg2,
                    dump_size
                )
                if arg2
                else None
            )

            log("")
            separator("-")

            log(
                f"[MEMORY COMPARE: {original_name}]"
            )

            log(
                f"SIZE         : {size}"
            )

            if size > MAX_COMPARE_BYTES:
                log(
                    f"NOTE         : showing first "
                    f"{MAX_COMPARE_BYTES} bytes"
                )

            log(
                f"BUF1 PTR     : "
                f"{hex(arg1) if arg1 is not None else '<unknown>'}"
            )

            log(
                f"BUF2 PTR     : "
                f"{hex(arg2) if arg2 is not None else '<unknown>'}"
            )

            log(
                f"BUF1 HEX     : {hex_preview(buffer1)}"
            )

            log(
                f"BUF1 ASCII   : {printable_ascii(buffer1)!r}"
            )

            log(
                f"BUF2 HEX     : {hex_preview(buffer2)}"
            )

            log(
                f"BUF2 ASCII   : {printable_ascii(buffer2)!r}"
            )

            # Show differing offsets.
            if (
                buffer1 is not None
                and buffer2 is not None
            ):
                differences = []

                for offset, (
                    left,
                    right
                ) in enumerate(
                    zip(
                        buffer1,
                        buffer2
                    )
                ):
                    if left != right:
                        differences.append(
                            (
                                offset,
                                left,
                                right
                            )
                        )

                if differences:

                    log("")
                    log(
                        "[DIFFERENCES]"
                    )

                    for (
                        offset,
                        left,
                        right
                    ) in differences[:64]:

                        left_ascii = (
                            chr(left)
                            if 32 <= left <= 126
                            else "."
                        )

                        right_ascii = (
                            chr(right)
                            if 32 <= right <= 126
                            else "."
                        )

                        log(
                            f"OFFSET {offset:04d}: "
                            f"BUF1=0x{left:02x} "
                            f"({left_ascii!r}) "
                            f"BUF2=0x{right:02x} "
                            f"({right_ascii!r})"
                        )

                else:
                    log("")
                    log(
                        "[DIFFERENCES] none in captured bytes"
                    )

            separator("-")

    except Exception as error:
        log(
            f"[COMPARE FUNCTION ERROR] {error}"
        )


# ============================================================
# ASSEMBLY CMP / TEST DETECTION
# ============================================================

def split_operands(text):
    """
    Split:
        rax,QWORD PTR [rbx+0x8]

    without breaking nested [] expressions.
    """

    parts = []
    current = []
    depth = 0

    for char in text:

        if char == "[":
            depth += 1

        elif char == "]":
            depth -= 1

        if (
            char == ","
            and depth == 0
        ):
            parts.append(
                "".join(current).strip()
            )

            current = []
            continue

        current.append(char)

    if current:
        parts.append(
            "".join(current).strip()
        )

    return parts


def evaluate_operand(operand):
    """
    Best-effort evaluation of Intel-syntax operands.
    """

    original = operand.strip()

    # Remove size qualifiers.
    cleaned = re.sub(
        r"\b(?:BYTE|WORD|DWORD|QWORD|TBYTE|XMMWORD|YMMWORD|ZMMWORD)\s+PTR\s+",
        "",
        original,
        flags=re.IGNORECASE
    ).strip()

    # --------------------------------------------------------
    # Register
    # --------------------------------------------------------

    register_match = re.fullmatch(
        r"[a-zA-Z][a-zA-Z0-9]*",
        cleaned
    )

    if register_match:

        value = get_register(
            cleaned.lower()
        )

        if value is not None:
            return {
                "type": "register",
                "text": original,
                "value": value
            }

    # --------------------------------------------------------
    # Immediate
    # --------------------------------------------------------

    try:
        if cleaned.lower().startswith(
            "0x"
        ):
            return {
                "type": "immediate",
                "text": original,
                "value": int(
                    cleaned,
                    16
                )
            }

        if re.fullmatch(
            r"-?\d+",
            cleaned
        ):
            return {
                "type": "immediate",
                "text": original,
                "value": int(
                    cleaned,
                    10
                )
            }

    except Exception:
        pass

    # --------------------------------------------------------
    # Memory expression [rax+rbx*4+8]
    # --------------------------------------------------------

    match = re.search(
        r"\[(.+)\]",
        cleaned
    )

    if match:

        expression = match.group(1)

        try:
            # Convert Intel register names into $reg form.
            for register in sorted(
                get_register_names(),
                key=len,
                reverse=True
            ):
                expression = re.sub(
                    rf"\b{re.escape(register)}\b",
                    f"${register}",
                    expression,
                    flags=re.IGNORECASE
                )

            address = int(
                gdb.parse_and_eval(
                    expression
                )
            )

            return {
                "type": "memory",
                "text": original,
                "address": address
            }

        except Exception:
            pass

    return {
        "type": "unknown",
        "text": original
    }


def show_compare_operand(label, operand):
    information = evaluate_operand(
        operand
    )

    operand_type = information.get(
        "type"
    )

    # --------------------------------------------------------
    # Register or immediate
    # --------------------------------------------------------

    if operand_type in (
        "register",
        "immediate"
    ):

        value = information[
            "value"
        ]

        bits = get_bitness()

        mask = (
            1 << bits
        ) - 1

        value &= mask

        ascii_little, ascii_big = (
            integer_to_ascii(
                value,
                bits
            )
        )

        log(
            f"{label}          : {operand}"
        )

        log(
            f"{label} VALUE    : "
            f"HEX=0x{value:x} "
            f"DEC={value}"
        )

        log(
            f"{label} ASCII_LE : "
            f"{ascii_little!r}"
        )

        log(
            f"{label} ASCII_BE : "
            f"{ascii_big!r}"
        )

        # Register might itself be a pointer.
        if operand_type == "register":

            text = extract_c_string(
                value
            )

            if text:
                log(
                    f"{label} -> STRING: "
                    f"{text!r}"
                )

        return

    # --------------------------------------------------------
    # Memory
    # --------------------------------------------------------

    if operand_type == "memory":

        address = information[
            "address"
        ]

        data = read_memory(
            address,
            32
        )

        log(
            f"{label}          : {operand}"
        )

        log(
            f"{label} ADDRESS  : "
            f"0x{address:x}"
        )

        log(
            f"{label} HEX      : "
            f"{hex_preview(data)}"
        )

        log(
            f"{label} ASCII    : "
            f"{printable_ascii(data)!r}"
        )

        text = extract_c_string(
            address
        )

        if text:
            log(
                f"{label} STRING   : "
                f"{text!r}"
            )

        return

    log(
        f"{label}          : "
        f"{operand} <unable to evaluate>"
    )


def inspect_compare_instruction():
    instruction = current_instruction()

    if not instruction:
        return

    asm = instruction[
        "asm"
    ].strip()

    if not asm:
        return

    pieces = asm.split(
        None,
        1
    )

    mnemonic = pieces[0].lower()

    compare_mnemonic = (
        mnemonic == "cmp"
        or mnemonic == "test"
        or mnemonic.startswith("cmps")
        or mnemonic.startswith("pcmp")
        or mnemonic.startswith("vpcmp")
    )

    if not compare_mnemonic:
        return

    log("")
    separator("-")

    log(
        f"[CPU COMPARE INSTRUCTION]"
    )

    log(
        f"ASM          : {asm}"
    )

    if len(pieces) < 2:
        separator("-")
        return

    operands = split_operands(
        pieces[1]
    )

    for index, operand in enumerate(
        operands
    ):

        show_compare_operand(
            f"OPERAND{index + 1}",
            operand
        )

    separator("-")


# ============================================================
# CURRENT RUNTIME STATE
# ============================================================

def trace_state():
    global step_counter

    step_counter += 1

    separator()

    log(
        f"STEP         : {step_counter}"
    )

    log(
        f"ARCH         : {get_architecture()}"
    )

    show_source()

    show_instruction()

    # Important:
    # comparison detection happens before the instruction
    # executes, so the values represent the operands being
    # compared at that moment.
    inspect_compare_function()

    inspect_compare_instruction()

    show_registers()

    show_register_strings()

    show_frame_arguments()

    show_local_variables()

    log("")


# ============================================================
# GDB EVENT HANDLING
# ============================================================

def stop_handler(event):
    global step_counter

    # --------------------------------------------------------
    # Process exited
    # --------------------------------------------------------

    if isinstance(
        event,
        gdb.ExitedEvent
    ):

        separator()

        log(
            "[PROCESS EXITED]"
        )

        try:
            log(
                f"EXIT CODE    : "
                f"{event.exit_code}"
            )
        except Exception:
            pass

        return

    # --------------------------------------------------------
    # Signal
    # --------------------------------------------------------

    if isinstance(
        event,
        gdb.SignalEvent
    ):

        separator()

        log(
            f"[SIGNAL] "
            f"{event.stop_signal}"
        )

    try:
        trace_state()

    except Exception as error:
        log(
            f"[TRACE ERROR] {error}"
        )

    # --------------------------------------------------------
    # Step limit
    # --------------------------------------------------------

    if step_counter >= MAX_STEPS:

        separator()

        log(
            f"[!] MAXIMUM STEP COUNT REACHED: "
            f"{MAX_STEPS}"
        )

        try:
            gdb.execute(
                "kill",
                to_string=True
            )
        except Exception:
            pass

        return

    # --------------------------------------------------------
    # Execute exactly one machine instruction
    # --------------------------------------------------------

    try:
        gdb.execute(
            "si",
            from_tty=False
        )

    except gdb.error as error:
        log(
            f"[GDB ERROR] {error}"
        )


# ============================================================
# INITIALIZATION
# ============================================================

with open(
    LOGFILE,
    "w",
    encoding="utf-8"
) as output:

    output.write(
        "ELF UNIFIED RUNTIME TRACE\n"
    )

    output.write(
        "=" * 120
        + "\n"
    )


gdb.execute(
    "set pagination off"
)

gdb.execute(
    "set confirm off"
)

gdb.execute(
    "set print pretty on"
)

gdb.execute(
    "set print elements 256"
)

try:
    gdb.execute(
        "set disassembly-flavor intel"
    )

except Exception:
    pass


gdb.events.stop.connect(
    stop_handler
)


log(
    "[*] Unified ELF runtime tracer started"
)

log(
    f"[*] Maximum steps       : {MAX_STEPS}"
)

log(
    f"[*] String scan bytes   : {MEMORY_STRING_SIZE}"
)

log(
    f"[*] Comparison dump max : {MAX_COMPARE_BYTES}"
)

log("")


try:
    gdb.execute(
        "starti",
        from_tty=False
    )

except Exception as error:

    log(
        f"[!] Failed to start program: "
        f"{error}"
    )
'''

    return (
        script
        .replace(
            "__MAX_STEPS__",
            str(MAX_STEPS)
        )
        .replace(
            "__MEMORY_STRING_SIZE__",
            str(MEMORY_STRING_SIZE)
        )
        .replace(
            "__MAX_COMPARE_BYTES__",
            str(MAX_COMPARE_BYTES)
        )
        .replace(
            "__LOGFILE__",
            logfile.replace(
                "\\",
                "\\\\"
            )
        )
    )


# ============================================================
# MAIN
# ============================================================

def main():
    if len(sys.argv) < 2:
        print()
        print(
            f"Usage:"
        )
        print(
            f"    {sys.argv[0]} ./binary [arguments...]"
        )
        print()

        sys.exit(1)

    binary = os.path.abspath(
        sys.argv[1]
    )

    arguments = sys.argv[2:]

    check_environment(
        binary
    )

    logfile = os.path.abspath(
        OUTPUT_FILE
    )

    gdb_script = create_gdb_script(
        logfile
    )

    fd, script_path = tempfile.mkstemp(
        prefix="elf_runtime_trace_",
        suffix=".py"
    )

    os.close(fd)

    try:
        with open(
            script_path,
            "w",
            encoding="utf-8"
        ) as output:

            output.write(
                gdb_script
            )

        command = [
            "gdb",
            "--quiet",
            "--nx",
            "--batch",
            "-ex",
            f"file {binary}",
        ]

        if arguments:

            escaped_arguments = " ".join(
                shlex.quote(arg)
                for arg in arguments
            )

            command += [
                "-ex",
                f"set args {escaped_arguments}"
            ]

        command += [
            "-x",
            script_path
        ]

        print()
        print(
            "[*] ELF Unified Runtime Tracer"
        )

        print(
            f"[*] Binary     : {binary}"
        )

        print(
            f"[*] Log        : {logfile}"
        )

        print(
            f"[*] Max steps  : {MAX_STEPS:,}"
        )

        print()

        subprocess.run(
            command,
            check=False
        )

        print()
        print(
            "[+] Runtime trace completed."
        )

        print(
            f"[+] Output: {logfile}"
        )

    finally:
        try:
            os.unlink(
                script_path
            )
        except OSError:
            pass


if __name__ == "__main__":
    main()


