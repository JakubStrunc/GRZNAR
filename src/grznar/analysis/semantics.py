"""Semantic analyzer checking the AST before synthesis.

Role: analysis phase 3 (semantics), see docs/architektura.md.
Input: Program (AST) from parser.py.
Output: nothing; the same AST with `data_type` filled in on every expression node
    continues to optimizer.py. Errors raise GrznarError.
Responsible for:
    - checking declarations, scopes and types
    - filling in Expression.data_type (the only change it makes to the AST)
    - managing symbols through SymbolTable from symbol_table.py
Not responsible for:
    - changing the shape of the AST (optimizer.py)
    - generating code (generator.py)
"""

from grznar.analysis.ast_nodes import Program


def analyze(program: Program) -> None:
    """Walk the AST (using `match`) and check its semantics."""
    raise NotImplementedError
