import unittest

from src.assembler import AssemblyError, parse_program


class AssemblerTests(unittest.TestCase):
    def test_encodes_specification_examples(self):
        source = """\
load_const 87, 46
read_mem 432, 30
write_mem 71, 106
neg 367, 57
"""
        program = parse_program(source)

        self.assertEqual(
            b"".join(instruction.encode() for instruction in program),
            bytes.fromhex(
                "23 57 17 00 00 00 bf b0 f1 00 90 47 35 19 6f c9 01"
            ),
        )

    def test_accepts_comments_and_hex_numbers(self):
        source = "load_constant 0x57, 0x2e # sample\n"
        program = parse_program(source)

        fields = (program[0].opcode, program[0].b, program[0].c)
        self.assertEqual(fields, (35, 87, 46))

    def test_rejects_values_outside_field_width(self):
        error = "B must be between 0 and 127"
        with self.assertRaisesRegex(AssemblyError, error):
            parse_program("load_const 256, 1")

    def test_rejects_invalid_command_format(self):
        with self.assertRaisesRegex(AssemblyError, "expected COMMAND B, C"):
            parse_program("load_const 1")


if __name__ == "__main__":
    unittest.main()
