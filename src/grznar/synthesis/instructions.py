"""PL/0 instruction set and the Instruction data class.

Role: interface between the generator and the interpreter (AGENTS.md, rule 1),
    see docs/architektura.md.
Produced by: synthesis/generator.py.
Consumed by: interpreter.py; cli.py prints them for --vypis-instrukce.
Responsible for:
    - the Op enum (LIT, OPR, LOD, STO, CAL, INT, JMP, JMC, RET) and the OprCode enum
    - the Instruction data class (op, level, address) and its text form
    - OPR numbering of the usual KIV/FJP PL/0 variant (verify against the assignment)
Not responsible for:
    - generating instructions (generator.py) or executing them (interpreter.py)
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


@dataclass(frozen=True)
class Instruction:
    op: Op
    level: int
    address: int

    def __str__(self) -> str:
        return f"{self.op.value} {self.level} {self.address}"
