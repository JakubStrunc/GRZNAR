"""PL/0 stack machine executing the generated instructions.

Role: execution phase (interpreter), see docs/architektura.md.
Input: list of Instruction from generator.py, passed by cli.py.
Output: program output on stdout (compared with examples/*.out by the tests).
Responsible for:
    - the registers p (program counter), b (activation record base), t (stack top)
    - executing instructions, procedure calls and following static links
    - input and output through REA and WRI (WriteMode in the address)
    - runtime errors as GrznarError with the line from Instruction.line (column 0)
Not responsible for:
    - anything else about the source code, instructions carry only the source line
"""

from grznar.synthesis.instructions import Instruction

STACK_SIZE = 10_000


class Interpreter:
    def __init__(self, instructions: list[Instruction]) -> None:
        self.instructions = instructions
        self.stack: list[int] = [0] * STACK_SIZE
        self.p = 0
        self.b = 0
        self.t = 0

    def run(self) -> None:
        """Execute instructions until the program ends (RET from the main block)."""
        raise NotImplementedError

    def _execute(self, instruction: Instruction) -> None:
        """Execute one instruction, dispatching with `match instruction.op`."""
        raise NotImplementedError

    def _base(self, level: int) -> int:
        """Follow the static links `level` levels up and return the base."""
        raise NotImplementedError
