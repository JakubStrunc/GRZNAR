"""Abstract syntax tree (AST) node data classes.

Role: interface between the parser and the later phases (AGENTS.md, rule 1),
    see docs/architektura.md.
Produced by: analysis/parser.py; synthesis/optimizer.py returns a new AST.
Consumed by: analysis/semantics.py, synthesis/optimizer.py, synthesis/generator.py.
Responsible for:
    - one data class per language construct, all derived from Node
    - source position as keyword-only fields, e.g. `Number(42, line=1, column=5)`
Not responsible for:
    - any logic, nodes hold data only (each phase walks the tree with `match`)
"""

from dataclasses import dataclass


@dataclass(kw_only=True)
class Node:
    """Base of all nodes, carries the position for error reporting."""

    line: int
    column: int


@dataclass
class Program(Node):
    block: "Block"


@dataclass
class Block(Node):
    statements: list[Node]


@dataclass
class Assignment(Node):
    target: str
    expression: Node


@dataclass
class BinaryOperation(Node):
    operator: str
    left: Node
    right: Node


@dataclass
class Number(Node):
    value: int


@dataclass
class Variable(Node):
    name: str
