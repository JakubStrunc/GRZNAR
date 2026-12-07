"""PL/0 stack machine executing the generated instructions.

Role: execution phase (interpreter), see docs/architektura.md.
Input: list of Instruction from generator.py, passed by cli.py.
Output: program output on stdout (compared with examples/*.out by the tests).
Responsible for:
    - the registers p (program counter), b (activation record base), t (stack top)
    - executing instructions, procedure calls and following static links
    - input and output through REA and WRI (WriteMode in the address), including
      printing a KECY text stored in the stack
    - the range of KILA (32-bit signed integer, INT_MIN..INT_MAX)
    - runtime errors as GrznarError with the line from Instruction.line (column 0)
Not responsible for:
    - anything else about the source code, instructions carry only the source line

Memory layout: the stack is a list of STACK_SIZE cells indexed from 0 and `t` is the index
of the first free cell. Every activation record starts at `b` with three cells:
    b + 0  static link: base of the record of the block where the procedure is declared,
           used to reach variables of outer levels (LOD/STO with level > 0)
    b + 1  dynamic link: base of the record of the caller, restored by RET
    b + 2  return address: index of the instruction after CAL, restored by RET
Local variables follow from b + 3. The main block has its record at 0 with all three cells 0,
so its RET jumps to address 0, which ends the program (as in Wirth's PL/0).
"""

import sys

from grznar.errors import GrznarError
from grznar.synthesis.instructions import Instruction, Op, OprCode, WriteMode

STACK_SIZE = 10_000
INT_MIN = -(2**31)
INT_MAX = 2**31 - 1


class Interpreter:
    def __init__(self, instructions: list[Instruction]) -> None:
        self.instructions = instructions
        self.stack: list[int] = [0] * STACK_SIZE
        self.p = 0  # index of the next instruction
        self.b = 0  # base of the current activation record
        self.t = 0  # index of the first free cell on the stack

    def run(self) -> None:
        """Execute instructions until the program ends (RET from the main block)."""
        while True:
            instruction = self.instructions[self.p]
            self.p += 1
            self._execute(instruction)
            if self.p == 0:  # only RET from the main block returns to address 0
                return

    def _execute(self, instruction: Instruction) -> None:
        """Execute one instruction, dispatching with `match instruction.op`."""
        level = instruction.level
        address = instruction.address
        line = instruction.line
        match instruction.op:
            case Op.LIT:
                self._push(address, line)
            case Op.OPR:
                self._operate(OprCode(address), line)
            case Op.LOD:
                self._push(self.stack[self._cell(level, address)], line)
            case Op.STO:
                self.stack[self._cell(level, address)] = self._pop()
            case Op.CAL:
                self._call(level, address, line)
            case Op.INT:
                # positive: reserve the record and local variables, negative: drop values
                self.t += address
                if self.t > STACK_SIZE:
                    raise GrznarError("STACK_OVERFLOW", line, 0)
                assert self.t >= 0, "INT moved the stack top below zero"
            case Op.JMP:
                self.p = address
            case Op.JMC:
                if self._pop() == 0:
                    self.p = address
            case Op.RET:
                # drop the whole record; read the return address before b changes
                self.t = self.b
                self.p = self.stack[self.b + 2]
                self.b = self.stack[self.b + 1]
            case Op.REA:
                self._push(_read_integer(line), line)
            case Op.WRI:
                value = self._pop()
                match WriteMode(address):
                    case WriteMode.NUMBER:
                        print(value, end="")
                    case WriteMode.CHARACTER:
                        print(chr(value), end="")
                    case WriteMode.STRING:
                        print(self._text(value), end="")

    def _call(self, level: int, address: int, line: int) -> None:
        """CAL: write the first three cells of a new activation record at t and jump.

        `level` is how many levels the caller is nested deeper than the block where the
        callee is declared, so _base(level) is the record the callee's static link points to.
        The callee's first instruction (INT) then moves t past these cells and its locals.
        """
        if self.t + 3 > STACK_SIZE:
            raise GrznarError("STACK_OVERFLOW", line, 0)
        self.stack[self.t] = self._base(level)  # static link
        self.stack[self.t + 1] = self.b  # dynamic link
        self.stack[self.t + 2] = self.p  # return address, p already points after CAL
        self.b = self.t
        self.p = address

    def _base(self, level: int) -> int:
        """Follow the static links `level` levels up and return the base.

        Level 0 is the current record, level 1 the record of the enclosing block, e.g. the
        main block for a global variable used inside CVIK. The dynamic link would be wrong
        here: in recursion the caller of faktorial(4) is faktorial(5), but the global
        variables are still in the record of the main block.
        """
        base = self.b
        for _ in range(level):
            base = self.stack[base]  # static link is the first cell of the record
        return base

    def _cell(self, level: int, address: int) -> int:
        """Return the stack index of a variable for LOD and STO.

        The address may be negative (cells below the base, e.g. arguments pushed by the
        caller). A negative index would silently wrap around in Python, hence the check.
        """
        index = self._base(level) + address
        assert 0 <= index < STACK_SIZE, f"variable address {index} is outside the stack"
        return index

    def _text(self, address: int) -> str:
        """KECY text at an absolute stack index: the length, then one code point per cell."""
        length = self.stack[address]
        return "".join(chr(code) for code in self.stack[address + 1 : address + 1 + length])

    def _push(self, value: int, line: int) -> None:
        if self.t >= STACK_SIZE:
            raise GrznarError("STACK_OVERFLOW", line, 0)
        self.stack[self.t] = value
        self.t += 1

    def _pop(self) -> int:
        self.t -= 1
        return self.stack[self.t]

    def _operate(self, code: OprCode, line: int) -> None:
        """OPR: NEG and ODD replace the top value, the other operations the top two values."""
        match code:
            case OprCode.NEG:
                result = -self._pop()
            case OprCode.ODD:
                result = 1 if self._pop() % 2 != 0 else 0
            case _:
                right = self._pop()  # the right operand was pushed last
                left = self._pop()
                result = _binary(code, left, right, line)
        self._push(_check_range(result, line), line)


def _binary(code: OprCode, left: int, right: int, line: int) -> int:
    """Compute a binary operation; relations give 1 (true) or 0 (false)."""
    match code:
        case OprCode.ADD:
            return left + right
        case OprCode.SUB:
            return left - right
        case OprCode.MUL:
            return left * right
        case OprCode.DIV:
            return _divide(left, right, line)
        case OprCode.MOD:
            # remainder as in C: left == (left / right) * right + left % right,
            # so its sign follows the left operand (Python's % follows the right one)
            return left - _divide(left, right, line) * right
        case OprCode.EQ:
            return int(left == right)
        case OprCode.NE:
            return int(left != right)
        case OprCode.LT:
            return int(left < right)
        case OprCode.GE:
            return int(left >= right)
        case OprCode.GT:
            return int(left > right)
        case OprCode.LE:
            return int(left <= right)
        case _:
            raise AssertionError(f"{code} is not a binary operation")


def _divide(left: int, right: int, line: int) -> int:
    """Integer division rounded toward zero as in C (Python's // rounds down: -7 // 2 == -4)."""
    if right == 0:
        raise GrznarError("DIVISION_BY_ZERO", line, 0)
    quotient = abs(left) // abs(right)
    return quotient if (left < 0) == (right < 0) else -quotient


def _check_range(value: int, line: int) -> int:
    """Return the value, or raise INTEGER_OVERFLOW when it does not fit into KILA."""
    if not INT_MIN <= value <= INT_MAX:
        raise GrznarError("INTEGER_OVERFLOW", line, 0)
    return value


def _read_integer(line: int) -> int:
    """REA: read one line of stdin holding one integer, e.g. ` -42 ` (SEZER)."""
    try:
        text = sys.stdin.readline().strip()
    except UnicodeDecodeError:  # bytes that are not text in the console encoding
        raise GrznarError("INVALID_INPUT", line, 0) from None
    digits = text.removeprefix("-")
    # isdigit() alone accepts digits of other scripts, int() alone accepts "1_000"
    if not (digits.isascii() and digits.isdigit()):
        raise GrznarError("INVALID_INPUT", line, 0)
    return _check_range(int(text), line)
