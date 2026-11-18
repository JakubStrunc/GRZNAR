"""AST optimizer producing an equivalent, simpler AST.

Role: synthesis phase 1 (optimizer, skipped with --bez-optimalizace), see docs/architektura.md.
Input: checked Program (AST) from semantics.py, passed by cli.py.
Output: optimized Program passed to generator.py.
Responsible for:
    - constant folding: `2 * 3 + x` -> `6 + x`
    - dead branch elimination: dropping a branch whose condition is known at compile time
    - keeping data_type on the nodes it creates (a folded Number keeps the type)
Not responsible for:
    - changing what the program does
    - reporting semantic errors (semantics.py)
"""

from grznar.analysis.ast_nodes import Node, Program


def optimize(program: Program) -> Program:
    """Return the optimized program; folds constants first, then removes dead branches.

    For now the program is returned unchanged, so the whole pipeline runs; the two
    optimizations below are not written yet.
    """
    return program


def _fold_constants(node: Node) -> Node:
    """Bottom-up, replace operations on two Number nodes with a single Number (using `match`)."""
    raise NotImplementedError


def _remove_dead_branches(node: Node) -> Node:
    """Drop branches whose condition is known at compile time after constant folding."""
    raise NotImplementedError
