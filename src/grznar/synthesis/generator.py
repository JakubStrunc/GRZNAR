"""Code generator translating the AST into PL/0 instructions.

Role: synthesis phase 2 (generator), see docs/architektura.md.
Input: Program (AST) from optimizer.py, or from semantics.py with --bez-optimalizace.
Output: list of Instruction passed to interpreter.py (and printed by cli.py).
Responsible for:
    - assigning addresses and levels to variables (it does not use the symbol table)
    - choosing the output by Expression.data_type in ZARVI (number, or JO / NESMYSL)
    - generating jumps and backpatching their targets
    - emitting instructions while walking the AST with `match`
    - filling Instruction.line from the node, so runtime errors point to the source
Not responsible for:
    - checking semantics, it assumes the AST passed semantics.py
    - executing the code (interpreter.py)
"""

from grznar.analysis.ast_nodes import Node, Program
from grznar.synthesis.instructions import Instruction, Op


class Generator:
    def __init__(self) -> None:
        self.code: list[Instruction] = []

    def generate(self, program: Program) -> list[Instruction]:
        """Generate instructions for the whole program."""
        raise NotImplementedError

    def _emit(self, op: Op, level: int, address: int, line: int) -> int:
        """Append an instruction and return its index (for backpatching jumps later)."""
        raise NotImplementedError

    def _generate_node(self, node: Node) -> None:
        """Generate code for one node, dispatching with `match node`."""
        raise NotImplementedError


def generate(program: Program) -> list[Instruction]:
    """Shortcut for Generator().generate(program)."""
    return Generator().generate(program)
