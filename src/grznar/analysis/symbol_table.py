"""Symbol table with a stack of nested scopes.

Role: interface of semantics.py (AGENTS.md, rule 1), see docs/architektura.md.
Produced by: analysis/semantics.py.
Consumed by: analysis/semantics.py only; the generator gets types from the AST
    (Expression.data_type) and assigns addresses itself.
Responsible for:
    - the Symbol data class (name, kind, type, constant value, parameter types)
    - opening and closing scopes, adding symbols, looking them up from the innermost scope
    - raising GrznarError on a duplicate or unknown name
Not responsible for:
    - walking the AST (semantics.py)
    - addresses and levels of variables (generator.py)
"""

from dataclasses import dataclass, field
from enum import Enum, auto

from grznar.analysis.ast_nodes import DataType, Node
from grznar.errors import GrznarError


class SymbolKind(Enum):
    VARIABLE = auto()  # variable or parameter
    CONSTANT = auto()  # PR
    FUNCTION = auto()  # CVIK, with or without a return type


@dataclass
class Symbol:
    name: str
    kind: SymbolKind
    type: DataType | None  # data type, function result type; None for a CVIK without type
    value: int | bool | None = None  # value of a constant
    parameters: list[DataType] = field(default_factory=list)  # parameter types of a function


class SymbolTable:
    """stack of scopes, each scope is a dict name -> Symbol"""

    def __init__(self) -> None:
        self.scopes: list[dict[str, Symbol]] = [{}]

    def enter_scope(self) -> None:
        """open a new scope (block or function)"""
        self.scopes.append({})

    def exit_scope(self) -> None:
        """close the current scope"""
        self.scopes.pop()

    def add(self, symbol: Symbol, node: Node) -> None:
        """add a symbol to the current scope, a duplicate is reported at `node`"""
        scope = self.scopes[-1]
        if symbol.name in scope:
            raise GrznarError("DUPLICATE_DECLARATION", node.line, node.column, name=symbol.name)
        scope[symbol.name] = symbol

    def find(self, name: str, node: Node) -> Symbol:
        """find a symbol from the innermost scope outwards, unknown is reported at `node`"""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise GrznarError("UNDECLARED_IDENTIFIER", node.line, node.column, name=name)
