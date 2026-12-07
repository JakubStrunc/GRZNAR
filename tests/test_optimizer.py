"""Tests of the AST optimizer: constant folding and dead branch elimination."""

from pathlib import Path

import pytest

from grznar.analysis.ast_nodes import (
    Assignment,
    Block,
    CallStatement,
    DataType,
    DoStatement,
    FunctionDeclaration,
    IfStatement,
    Node,
    Number,
    PrintStatement,
    ReturnStatement,
    Variable,
    VariableDeclaration,
    WhileStatement,
)
from grznar.analysis.lexer import tokenize
from grznar.analysis.parser import Parser
from grznar.analysis.semantics import analyze
from grznar.synthesis.optimizer import optimize
from test_parser import parse, show

EXAMPLES = sorted((Path(__file__).resolve().parent.parent / "examples").glob("*.grz"))

# x and y are KILA, t is TAKJAK
DECLARATIONS = "KILA x, y TECKA\nTAKJAK t TECKA\n"


def optimized(body: str) -> list[Node]:
    """items of the optimized program, without the declarations of x, y and t"""
    program = parse(DECLARATIONS + body)
    analyze(program)
    return optimize(program).items[2:]


def folded(source: str, type_word: str = "KILA") -> Node:
    """`source` optimized as the initializer of a declaration on line 4"""
    declaration = optimized(f"{type_word} r = {source} TECKA")[0]
    assert isinstance(declaration, VariableDeclaration)
    initializer = declaration.variables[0].initializer
    assert initializer is not None
    return initializer


# --- constant folding ---


@pytest.mark.parametrize(
    ("source", "tree"),
    [
        ("dva * tri + x", "(+ 6 x)"),
        ("x + dva * tri", "(+ x 6)"),
        # no regrouping, (x + 2) + 3 stays
        ("x + dva + tri", "(+ (+ x 2) 3)"),
        ("-(dva + tri)", "-5"),
        ("- - pet", "5"),
        # division and modulo round toward zero like C
        ("sedm / dva", "3"),
        ("-sedm / dva", "-3"),
        ("-sedm % dva", "-1"),
        ("sedm % -dva", "1"),
        # division by zero stays for runtime
        ("pet / nula", "(/ 5 0)"),
        ("pet % (dva - dva)", "(% 5 0)"),
        # a result outside KILA stays, INTEGER_OVERFLOW must happen at runtime
        ("tisic * tisic", "1000000"),
        (
            "devet set devadesat devet tisic * devet set devadesat devet tisic",
            "(* 999000 999000)",
        ),
        ("PAKLIZE (dva > jedna) x JINAC y", "x"),
        ("PAKLIZE (NESMYSL) x JINAC y + jedna", "(+ y 1)"),
        ("PAKLIZE (t) x JINAC dva * dva", "(? t x 4)"),
    ],
)
def test_integer_folding(source: str, tree: str) -> None:
    assert show(folded(source)) == tree


@pytest.mark.parametrize(
    ("source", "tree"),
    [
        ("NE (pet > tri)", "NESMYSL"),
        ("JO A NESMYSL NEBO JO", "JO"),
        ("jedna == jedna", "JO"),
        ("JO != NESMYSL", "JO"),
        ("dva <= jedna", "NESMYSL"),
        # only literals are folded, t stays
        ("t A NESMYSL", "(A t NESMYSL)"),
    ],
)
def test_boolean_folding(source: str, tree: str) -> None:
    assert show(folded(source, "TAKJAK")) == tree


def test_folded_literal_keeps_position_and_type() -> None:
    # the literal takes the position of the operator, runtime errors point there
    assert folded("dva * tri") == Number(6, line=4, column=14, data_type=DataType.INT)


def test_call_is_never_folded_away() -> None:
    items = optimized("CVIK TAKJAK f() { VPAL JO TECKA }\nTAKJAK r = NESMYSL A f() TECKA")
    declaration = items[1]
    assert isinstance(declaration, VariableDeclaration)
    initializer = declaration.variables[0].initializer
    assert initializer is not None
    assert show(initializer) == "(A NESMYSL f())"


def test_arguments_and_statements_are_folded() -> None:
    items = optimized(
        'CVIK p(KILA a) { }\np(dva + tri) TECKA\nZARVI("x", dva * dva) TECKA\n'
        "x = jedna + jedna TECKA"
    )
    call, printed, assignment = items[1:]
    assert isinstance(call, CallStatement)
    assert show(call.call) == "p(5)"
    assert isinstance(printed, PrintStatement)
    assert show(printed.items[1]) == "4"
    assert isinstance(assignment, Assignment)
    assert show(assignment.expression) == "2"


# --- dead branches ---


def test_if_with_true_condition_leaves_its_block() -> None:
    items = optimized("PAKLIZE (jedna < dva) { ZARVI(x) TECKA } JINAC { ZARVI(y) TECKA }")
    assert len(items) == 1
    block = items[0]
    assert isinstance(block, Block)
    x = Variable("x", line=4, column=31, data_type=DataType.INT)
    assert block.items == [PrintStatement([x], line=4, column=25)]


def test_if_with_false_condition_disappears() -> None:
    assert optimized("PAKLIZE (NESMYSL) { ZARVI(x) TECKA }") == []


def test_false_if_is_replaced_by_its_else_if() -> None:
    items = optimized("PAKLIZE (NE JO) { } JINAC PAKLIZE (t) { } JINAC { }")
    assert len(items) == 1
    statement = items[0]
    assert isinstance(statement, IfStatement)
    assert show(statement.condition) == "t"
    assert isinstance(statement.else_branch, Block)


def test_dead_else_if_is_dropped() -> None:
    statement = optimized("PAKLIZE (t) { } JINAC PAKLIZE (NESMYSL) { }")[0]
    assert isinstance(statement, IfStatement)
    assert statement.else_branch is None


def test_true_else_if_becomes_else_block() -> None:
    statement = optimized("PAKLIZE (t) { } JINAC PAKLIZE (JO) { ZARVI(x) TECKA } JINAC { }")[0]
    assert isinstance(statement, IfStatement)
    assert isinstance(statement.else_branch, Block)
    assert len(statement.else_branch.items) == 1


def test_loops() -> None:
    assert optimized("DOKAVAD (NESMYSL) { ZARVI(x) TECKA }") == []
    # an endless loop with a break and a do-while that runs once both stay
    assert isinstance(optimized("DOKAVAD (JO) { KASLU NA TO TECKA }")[0], WhileStatement)
    assert isinstance(optimized("MAKEJ { JEDEM TECKA } DOKAVAD (NESMYSL) TECKA")[0], DoStatement)


def test_function_body_is_optimized() -> None:
    source = "CVIK KILA f() { PAKLIZE (NESMYSL) { VPAL x TECKA } VPAL dva * tri TECKA }"
    function = optimized(source)[0]
    assert isinstance(function, FunctionDeclaration)
    assert function.body.items == [
        ReturnStatement(Number(6, line=4, column=61, data_type=DataType.INT), line=4, column=52)
    ]


@pytest.mark.parametrize("source", EXAMPLES, ids=lambda source: source.stem)
def test_examples_optimize(source: Path) -> None:
    program = Parser(tokenize(source.read_text(encoding="utf-8"))).parse()
    analyze(program)
    assert optimize(program) is program
