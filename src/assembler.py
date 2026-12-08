import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Instruction:
    opcode: int
    b: int
    c: int
    b_bits: int
    c_bits: int
    size: int

    def encode(self) -> bytes:
        value = self.opcode | (self.b << 8) | (self.c << (8 + self.b_bits))
        return value.to_bytes(self.size, byteorder="little")


COMMANDS = {
    "load_const": (35, 7, 27, 6),
    "read_mem": (191, 11, 7, 4),
    "write_mem": (144, 7, 7, 3),
    "neg": (25, 11, 7, 4),
}

ALIASES = {
    "load_constant": "load_const",
    "read_memory": "read_mem",
    "write_memory": "write_mem",
    "unary_minus": "neg",
}


class AssemblyError(ValueError):
    pass


def parse_program(source: str) -> list[Instruction]:
    instructions = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        line = re.split(r"[#;]", line, maxsplit=1)[0].strip()
        if not line:
            continue

        pattern = r"([a-zA-Z_]+)\s+([^,\s]+)\s*,\s*([^,\s]+)"
        match = re.fullmatch(pattern, line)
        if not match:
            raise AssemblyError(f"line {line_number}: expected COMMAND B, C")

        command = ALIASES.get(match.group(1).lower(), match.group(1).lower())
        if command not in COMMANDS:
            raise AssemblyError(
                f"line {line_number}: unknown command '{match.group(1)}'"
            )

        opcode, b_bits, c_bits, size = COMMANDS[command]
        try:
            b, c = (int(value, 0) for value in match.groups()[1:])
        except ValueError as error:
            raise AssemblyError(
                f"line {line_number}: B and C must be integers"
            ) from error

        for field, value, bits in (("B", b, b_bits), ("C", c, c_bits)):
            if not 0 <= value < 1 << bits:
                raise AssemblyError(
                    f"line {line_number}: {field} must be between "
                    f"0 and {(1 << bits) - 1}"
                )

        instructions.append(Instruction(opcode, b, c, b_bits, c_bits, size))

    return instructions


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble a VM program.")
    parser.add_argument("input", type=Path, help="source assembly file")
    parser.add_argument("output", type=Path, help="binary output file")
    parser.add_argument(
        "-t", "--test", action="store_true", help="print instruction fields"
    )
    args = parser.parse_args()

    try:
        if args.input.resolve() == args.output.resolve():
            raise AssemblyError("input and output paths must be different")
        instructions = parse_program(args.input.read_text(encoding="utf-8"))
        binary = b"".join(
            instruction.encode() for instruction in instructions
        )
        args.output.write_bytes(binary)
    except (AssemblyError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    if args.test:
        for instruction in instructions:
            print(
                f"A={instruction.opcode}, "
                f"B={instruction.b}, C={instruction.c}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
