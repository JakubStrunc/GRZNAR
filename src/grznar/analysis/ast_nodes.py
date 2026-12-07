"""Abstract syntax tree (AST) node data classes."""

from dataclasses import dataclass
from enum import Enum


class DataType(Enum):
    """Data type of a variable, constant, parameter or function result."""

    INT = "KILA"
    BOOL = "TAKJAK"
    STRING = "KECY"


@dataclass(kw_only=True)
class Node:
    """Base of all nodes, carries the position for error reporting.

    The position is that of the first token, except BinaryOperation and UnaryOperation,
    which use the position of the operator (errors point at the operator).
    """

    line: int
    column: int


@dataclass(kw_only=True)
class Expression(Node):
    """Base of expression nodes; data_type is set by semantics.py, None before it runs."""

    data_type: DataType | None = None


# --- program and declarations ---


@dataclass
class Program(Node):
    """program: declarations, functions and statements in source order."""

    items: list[Node]


@dataclass
class Block(Node):
    """block: `{ ... }` with its own scope; items are VariableDeclaration or statements."""

    items: list[Node]


@dataclass
class ConstantDeclaration(Node):
    """constant_decl: `PR KILA MAX = pet TECKA`; a leading `-` is folded into the Number."""

    type: DataType
    name: str
    value: "Number | Boolean"


@dataclass
class VariableInit(Node):
    """variable_init: one name in a declaration with an optional initial value."""

    name: str
    initializer: Node | None


@dataclass
class VariableDeclaration(Node):
    """variable_decl: `KILA a, b = dva TECKA`."""

    type: DataType
    variables: list[VariableInit]


@dataclass
class Parameter(Node):
    """parameter: `KILA n`, passed by value."""

    type: DataType
    name: str


@dataclass
class FunctionDeclaration(Node):
    """function_decl: `CVIK [type] name(params) { ... }`; return_type None = procedure."""

    return_type: DataType | None
    name: str
    parameters: list[Parameter]
    body: Block


# --- statements ---


@dataclass
class Assignment(Node):
    """assignment: `a = b = c = nula TECKA`, targets in source order."""

    targets: list["Variable"]
    expression: Node


@dataclass
class ParallelAssignment(Node):
    """parallel_assignment: `{a, b} = {b, a} TECKA`."""

    targets: list["Variable"]
    expressions: list[Node]


@dataclass
class CallStatement(Node):
    """call_statement: a call whose return value is discarded."""

    call: "Call"


@dataclass
class IfStatement(Node):
    """if_statement; else_branch is another IfStatement for `JINAC PAKLIZE`."""

    condition: Node
    then_block: Block
    else_branch: "IfStatement | Block | None"


@dataclass
class SwitchCase(Node):
    """switch_case: `DYZ label: statements`; label is a Number or a Variable (constant PR)."""

    label: Node
    statements: list[Node]


@dataclass
class SwitchStatement(Node):
    """switch_statement; default holds the VOSTATNI statements, None when it is missing."""

    expression: Node
    cases: list[SwitchCase]
    default: list[Node] | None


@dataclass
class WhileStatement(Node):
    """while_statement: `DOKAVAD (condition) { ... }`."""

    condition: Node
    body: Block


@dataclass
class ForStatement(Node):
    """for_statement: `SERIE i = a DO b PO krok { ... }`; step is 1 when PO is missing."""

    variable: "Variable"
    start: Node
    end: Node
    step: int
    body: Block


@dataclass
class DoStatement(Node):
    """do_statement: `MAKEJ { ... } DOKAVAD|AZ (condition) TECKA`.

    until False: repeat while the condition holds (DOKAVAD, do-while).
    until True: repeat until the condition holds (AZ, repeat-until).
    """

    body: Block
    condition: Node
    until: bool


@dataclass
class BreakStatement(Node):
    """break_statement: `KASLU NA TO TECKA`."""


@dataclass
class ContinueStatement(Node):
    """continue_statement: `JEDEM TECKA`."""


@dataclass
class ReturnStatement(Node):
    """return_statement: `VPAL [value] TECKA`; value None in a procedure."""

    value: Node | None


@dataclass
class PrintStatement(Node):
    """print_statement: `ZARVI(...)`; items are expressions, a String literal among them."""

    items: list[Node]


@dataclass
class ReadStatement(Node):
    """read_statement: `SEZER(x) TECKA`."""

    variable: "Variable"


# --- expressions ---


@dataclass
class Ternary(Expression):
    """ternary: `PAKLIZE (condition) a JINAC b` in an expression."""

    condition: Node
    then_value: Node
    else_value: Node


@dataclass
class BinaryOperation(Expression):
    """Binary operator: "+", "-", "*", "/", "%", "==", "!=", "<", "<=", ">", ">=", "A", "NEBO"."""

    operator: str
    left: Node
    right: Node


@dataclass
class UnaryOperation(Expression):
    """Unary operator: "-" (negation) or "NE" (logical not)."""

    operator: str
    operand: Node


@dataclass
class Call(Expression):
    """call: `name(arguments)`."""

    name: str
    arguments: list[Node]


@dataclass
class Variable(Expression):
    """Use of a variable, parameter or constant by name."""

    name: str


@dataclass
class Number(Expression):
    """Integer literal (KILA)."""

    value: int


@dataclass
class Boolean(Expression):
    """Boolean literal JO / NESMYSL (TAKJAK)."""

    value: bool


@dataclass
class String(Expression):
    """String literal (KECY); value without quotes, escapes already resolved."""

    value: str
