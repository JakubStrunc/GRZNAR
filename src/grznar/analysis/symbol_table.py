"""Symbol table with a stack of nested scopes.

Role: interface between semantics and synthesis (AGENTS.md, rule 1), see docs/architektura.md.
Produced by: analysis/semantics.py.
Consumed by: analysis/semantics.py; synthesis/generator.py not yet (analyze() returns None).
Responsible for:
    - the Symbol data class (name, kind, type, level, address)
    - opening and closing scopes, adding symbols, looking them up from the innermost scope
    - raising GrznarError on a duplicate or unknown name
Not responsible for:
    - walking the AST (semantics.py)
"""

from dataclasses import dataclass
from enum import Enum, auto


class SymbolKind(Enum):
    VARIABLE = auto()
    CONSTANT = auto()
    PROCEDURE = auto()


@dataclass
class Symbol:
    name: str
    kind: SymbolKind
    type: str | None  # data type; None for procedures
    level: int  # nesting level of the declaration (for LOD/STO/CAL)
    address: int  # address in the activation record, for a procedure its first instruction


class SymbolTable:
    """Stack of scopes, each scope is a dict name -> Symbol."""

    def __init__(self) -> None:
        self.scopes: list[dict[str, Symbol]] = [{}]

    def enter_scope(self) -> None:
        """Open a new scope (entering a block/procedure)."""
        raise NotImplementedError

    def exit_scope(self) -> None:
        """Close the current scope."""
        raise NotImplementedError

    def add(self, symbol: Symbol) -> None:
        """Add a symbol to the current scope; duplicate -> GrznarError."""
        raise NotImplementedError

    def find(self, name: str) -> Symbol:
        """Find a symbol from the innermost scope outwards; not found -> GrznarError."""
        raise NotImplementedError
