"""PL/0 instruction set and the Instruction data class.

Role: interface between the generator and the interpreter (AGENTS.md, rule 1),
    see docs/architektura.md.
Produced by: synthesis/generator.py.
Consumed by: interpreter.py; cli.py prints them for --vypis-instrukce.
Responsible for:
    - the Op enum (LIT, OPR, LOD, STO, CAL, INT, JMP, JMC, RET, REA, WRI),
      the OprCode and WriteMode enums
    - the Instruction data class (op, level, address, source line) and its text form
    - OPR numbering of the KIV/FJP PL/0 variant (NEG..DIV checked against the PL/0
      compiler from the exercises)
Not responsible for:
    - generating instructions (generator.py) or executing them (interpreter.py)

REA and WRI work with whole integers, not single characters (team decision, a deviation
from the character-based extended PL/0): `REA 0 0` reads an integer and pushes it,
`WRI 0 0` pops and prints a number, `WRI 0 1` pops and prints a character (code point),
`WRI 0 2` pops the address of a KECY text and prints the text stored there (length cell,
then one cell per character, see generator.py).
"""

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
