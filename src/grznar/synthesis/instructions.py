"""PL/0 instruction set and the Instruction data class."""

from dataclasses import dataclass
from enum import Enum


class Op(Enum):
    LIT = "LIT"  # push a constant onto the stack
    OPR = "OPR"  # arithmetic/relational operation, kind in the address (OprCode)
    LOD = "LOD"  # load a variable (level, address) onto the stack
    STO = "STO"  # store the top of the stack into a variable (level, address)
    CAL = "CAL"  # call a procedure
    INT = "INT"  # increase the stack top by the address
    JMP = "JMP"  # unconditional jump
    JMC = "JMC"  # jump if the top of the stack is 0 (false)
    RET = "RET"  # return from a procedure
    REA = "REA"  # read an integer from stdin and push it
    WRI = "WRI"  # pop and print the top of the stack, kind in the address (WriteMode)


class OprCode(Enum):
    NEG = 1
    ADD = 2
    SUB = 3
    MUL = 4
    DIV = 5
    ODD = 6
    MOD = 7
    EQ = 8
    NE = 9
    LT = 10
    GE = 11
    GT = 12
    LE = 13


class WriteMode(Enum):
    """Address of WRI. REA and WRI work with whole integers, not single characters
    (team decision, a deviation from the character-based extended PL/0)."""

    NUMBER = 0  # print as a decimal integer
    CHARACTER = 1  # print as one character (Unicode code point)
    STRING = 2  # value is the address of a KECY text, print the text stored there


@dataclass(frozen=True)
class Instruction:
    """One PL/0 instruction. `line` is the source line for runtime errors, 0 = unknown."""

    op: Op
    level: int
    address: int
    line: int = 0

    def __str__(self) -> str:
        return f"{self.op.value} {self.level} {self.address}"
