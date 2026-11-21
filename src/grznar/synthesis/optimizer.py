"""AST optimizer producing an equivalent, simpler AST.

Role: synthesis phase 1 (optimizer, skipped with --bez-optimalizace), see docs/architektura.md.
Input: checked Program (AST) from semantics.py, passed by cli.py.
Output: optimized Program passed to generator.py (the same tree, changed in place).
Responsible for:
    - constant folding: `2 * 3 + x` -> `6 + x`, a ternary with a known condition
    - dead branch elimination: PAKLIZE and DOKAVAD whose condition is known after folding;
      a PAKLIZE that always runs leaves its bare Block in the statement list
    - keeping data_type and position on the literals it creates
Not responsible for:
    - changing what the program does (division by zero, results outside KILA and calls
      always stay for runtime)
    - reporting semantic errors (semantics.py)
"""

from grznar.analysis.ast_nodes import (
    Assignment,
    BinaryOperation,
    Block,
    Boolean,
    Call,
    CallStatement,
    DoStatement,
    Expression,
    ForStatement,
    FunctionDeclaration,
    IfStatement,
    Node,
    Number,
    ParallelAssignment,
    PrintStatement,
    Program,
    ReturnStatement,
    String,
    SwitchStatement,
    Ternary,
    UnaryOperation,
    VariableDeclaration,
    WhileStatement,
)
from grznar.interpreter import INT_MAX, INT_MIN


def optimize(program: Program) -> Program:
    """fold constants and drop dead branches in one pass over the program"""
    program.items = _statements(program.items)
    return program


# --- statements ---


def _statements(nodes: list[Node]) -> list[Node]:
    result: list[Node] = []
    for node in nodes:
        result.extend(_statement(node))
    return result


def _block(block: Block) -> Block:
    block.items = _statements(block.items)
    return block


def _statement(node: Node) -> list[Node]:
    """optimized statement or declaration, an empty list when it can never run"""
    match node:
        case VariableDeclaration():
            for variable in node.variables:
                if variable.initializer is not None:
                    variable.initializer = _expression(variable.initializer)
        case FunctionDeclaration():
            _block(node.body)
        case Assignment():
            node.expression = _expression(node.expression)
        case ParallelAssignment():
            node.expressions = [_expression(expression) for expression in node.expressions]
        case CallStatement():
            _expression(node.call)
        case IfStatement():
            return _if_statement(node)
        case Block():
            _block(node)
        case SwitchStatement():
            node.expression = _expression(node.expression)
            for case in node.cases:
                case.statements = _statements(case.statements)
            if node.default is not None:
                node.default = _statements(node.default)
        case WhileStatement():
            node.condition = _expression(node.condition)
            if isinstance(node.condition, Boolean) and not node.condition.value:
                return []
            _block(node.body)
        case ForStatement():
            node.start = _expression(node.start)
            node.end = _expression(node.end)
            _block(node.body)
        case DoStatement():
            # the body always runs once, but KASLU NA TO / JEDEM inside belong to the loop
            _block(node.body)
            node.condition = _expression(node.condition)
        case ReturnStatement() if node.value is not None:
            node.value = _expression(node.value)
        case PrintStatement():
            node.items = [
                item if isinstance(item, String) else _expression(item) for item in node.items
            ]
    return [node]


def _if_statement(node: IfStatement) -> list[Node]:
    """PAKLIZE with a known condition is replaced by the branch that runs"""
    node.condition = _expression(node.condition)
    match node.condition:
        case Boolean(value=True):
            # the bare block keeps its own scope
            return [_block(node.then_block)]
        case Boolean(value=False):
            return [] if node.else_branch is None else _statement(node.else_branch)
    _block(node.then_block)
    if node.else_branch is not None:
        match _statement(node.else_branch):
            case [IfStatement() | Block() as branch]:
                node.else_branch = branch
            case _:
                node.else_branch = None
    return [node]


# --- expressions ---


def _expression(node: Node) -> Node:
    """fold an expression bottom-up, an operation on literals becomes a literal"""
    match node:
        case BinaryOperation():
            node.left = _expression(node.left)
            node.right = _expression(node.right)
            match node.left, node.right:
                case (Number() | Boolean() as left), (Number() | Boolean() as right):
                    value = _compute(node.operator, left.value, right.value)
                    if value is not None and _fits(value):
                        return _literal(value, node)
        case UnaryOperation():
            node.operand = _expression(node.operand)
            match node.operator, node.operand:
                case "-", Number(value=value) if _fits(-value):
                    return _literal(-value, node)
                case "NE", Boolean(value=value):
                    return _literal(not value, node)
        case Ternary():
            node.condition = _expression(node.condition)
            node.then_value = _expression(node.then_value)
            node.else_value = _expression(node.else_value)
            match node.condition:
                case Boolean(value=True):
                    return node.then_value
                case Boolean(value=False):
                    return node.else_value
        case Call():
            node.arguments = [_expression(argument) for argument in node.arguments]
    return node


def _compute(operator: str, left: int, right: int) -> int | bool | None:
    """value of `left operator right`, None when it must be left for runtime"""
    match operator:
        case "+":
            return left + right
        case "-":
            return left - right
        case "*":
            return left * right
        case "/" | "%" if right == 0:
            # DIVISION_BY_ZERO must still happen at runtime
            return None
        case "/":
            return _divide(left, right)
        case "%":
            return left - right * _divide(left, right)
        case "==":
            return left == right
        case "!=":
            return left != right
        case "<":
            return left < right
        case "<=":
            return left <= right
        case ">":
            return left > right
        case ">=":
            return left >= right
        case "A":
            return bool(left and right)
        case "NEBO":
            return bool(left or right)
    raise AssertionError(f"unknown operator: {operator}")


def _fits(value: int) -> bool:
    """value fits into KILA, otherwise INTEGER_OVERFLOW must happen at runtime"""
    return INT_MIN <= value <= INT_MAX


def _divide(left: int, right: int) -> int:
    """integer division rounded toward zero like C (Python // rounds down)"""
    quotient = abs(left) // abs(right)
    return quotient if (left >= 0) == (right >= 0) else -quotient


def _literal(value: int | bool, node: Expression) -> Expression:
    """literal replacing `node`, with its position and data_type"""
    # bool first, in Python bool is a subclass of int
    if isinstance(value, bool):
        return Boolean(value, line=node.line, column=node.column, data_type=node.data_type)
    return Number(value, line=node.line, column=node.column, data_type=node.data_type)
