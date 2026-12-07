"""Tests of the parser: AST shape, operator priority and syntax errors."""

from copy import deepcopy
from dataclasses import fields
from pathlib import Path

import pytest

from fixtures.ast_examples import AST_EXAMPLES
from grznar.analysis.ast_nodes import (
    Assignment,
    BinaryOperation,
    Block,
    Boolean,
    BreakStatement,
    Call,
    CallStatement,
    ConstantDeclaration,
    ContinueStatement,
    DataType,
    DoStatement,
    Expression,
    ForStatement,
    FunctionDeclaration,
    Node,
    Number,
    ParallelAssignment,
    Parameter,
    PrintStatement,
    Program,
    ReadStatement,
    ReturnStatement,
    String,
    SwitchCase,
    SwitchStatement,
    Ternary,
    UnaryOperation,
    Variable,
    VariableDeclaration,
    VariableInit,
)
from grznar.analysis.lexer import tokenize
from grznar.analysis.parser import Parser
from grznar.analysis.semantics import analyze
from grznar.analysis.tokens import Token, TokenType
from grznar.errors import GrznarError

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def parse(source: str) -> Program:
    """parse a program, the body starts on line 2"""
    return Parser(tokenize(f"JDEM NA TO\n{source}\nHOTOVO VOLE")).parse()


def show(node: Node) -> str:
    """expression as a prefix string, e.g. (+ 2 (* 3 4))"""
    match node:
        case BinaryOperation():
            return f"({node.operator} {show(node.left)} {show(node.right)})"
        case UnaryOperation():
            return f"({node.operator} {show(node.operand)})"
        case Ternary():
            return f"(? {show(node.condition)} {show(node.then_value)} {show(node.else_value)})"
        case Call():
            return f"{node.name}({', '.join(show(argument) for argument in node.arguments)})"
        case Variable():
            return node.name
        case Number():
            return str(node.value)
        case Boolean():
            return "JO" if node.value else "NESMYSL"
    raise AssertionError(f"not an expression: {node}")


def expression(source: str) -> Node:
    """parse `source` as the initializer of a declaration"""
    declaration = parse(f"KILA x = {source} TECKA").items[0]
    assert isinstance(declaration, VariableDeclaration)
    initializer = declaration.variables[0].initializer
    assert initializer is not None
    return initializer


def syntax_error(source: str) -> GrznarError:
    with pytest.raises(GrznarError) as info:
        Parser(tokenize(source)).parse()
    return info.value


# --- expressions ---


@pytest.mark.parametrize(
    ("source", "tree"),
    [
        ("dva + tri * ctyri", "(+ 2 (* 3 4))"),
        ("(dva + tri) * ctyri", "(* (+ 2 3) 4)"),
        ("deset - tri - dva", "(- (- 10 3) 2)"),
        ("sto / deset % tri", "(% (/ 100 10) 3)"),
        ("-a * b", "(* (- a) b)"),
        ("- - a", "(- (- a))"),
        ("a - -b", "(- a (- b))"),
        ("a + jedna < b * dva", "(< (+ a 1) (* b 2))"),
        ("a == b", "(== a b)"),
        ("a != b", "(!= a b)"),
        ("a <= b", "(<= a b)"),
        ("a >= b", "(>= a b)"),
        ("a > b", "(> a b)"),
        ("NE a == b", "(NE (== a b))"),
        ("NE NE a", "(NE (NE a))"),
        ("NE a A b", "(A (NE a) b)"),
        ("a A b NEBO c A d", "(NEBO (A a b) (A c d))"),
        ("a NEBO b NEBO c", "(NEBO (NEBO a b) c)"),
        ("JO NEBO NESMYSL", "(NEBO JO NESMYSL)"),
        ("PAKLIZE (a > b) a JINAC b", "(? (> a b) a b)"),
        ("PAKLIZE (a) jedna JINAC PAKLIZE (b) dva JINAC tri", "(? a 1 (? b 2 3))"),
        ("PAKLIZE (a) b JINAC c + jedna", "(? a b (+ c 1))"),
        ("(PAKLIZE (a) b JINAC c) + jedna", "(+ (? a b c) 1)"),
        ("f() + g(a, b * dva)", "(+ f() g(a, (* b 2)))"),
    ],
)
def test_expression_priority_and_associativity(source: str, tree: str) -> None:
    assert show(expression(source)) == tree


def test_expression_positions() -> None:
    # binary and unary operations take the position of the operator
    assert expression("a + -b") == BinaryOperation(
        "+",
        Variable("a", line=2, column=10),
        UnaryOperation("-", Variable("b", line=2, column=15), line=2, column=14),
        line=2,
        column=12,
    )


def test_parser_leaves_data_type_empty() -> None:
    assert expression("jedna + dva").data_type is None


# --- declarations ---


def test_constant_declarations() -> None:
    program = parse("PR KILA MAX = -pet TECKA\nPR TAKJAK ANO = JO TECKA")
    assert program.items == [
        ConstantDeclaration(DataType.INT, "MAX", Number(-5, line=2, column=15), line=2, column=1),
        ConstantDeclaration(
            DataType.BOOL, "ANO", Boolean(True, line=3, column=17), line=3, column=1
        ),
    ]


def test_variable_declaration_with_more_names() -> None:
    program = parse("KILA a, b = dva, c TECKA")
    assert program.items == [
        VariableDeclaration(
            DataType.INT,
            [
                VariableInit("a", None, line=2, column=6),
                VariableInit("b", Number(2, line=2, column=13), line=2, column=9),
                VariableInit("c", None, line=2, column=18),
            ],
            line=2,
            column=1,
        )
    ]


def test_function_declarations() -> None:
    program = parse("CVIK TAKJAK f(KILA a, TAKJAK b) {\n    KILA c TECKA\n}\nCVIK p() { }")
    assert program.items == [
        FunctionDeclaration(
            DataType.BOOL,
            "f",
            [
                Parameter(DataType.INT, "a", line=2, column=15),
                Parameter(DataType.BOOL, "b", line=2, column=23),
            ],
            Block(
                [
                    VariableDeclaration(
                        DataType.INT, [VariableInit("c", None, line=3, column=10)], line=3, column=5
                    )
                ],
                line=2,
                column=33,
            ),
            line=2,
            column=1,
        ),
        FunctionDeclaration(None, "p", [], Block([], line=5, column=10), line=5, column=1),
    ]


def test_empty_program() -> None:
    assert Parser(tokenize("JDEM NA TO HOTOVO VOLE")).parse() == Program([], line=1, column=1)


# --- syntax errors ---


@pytest.mark.parametrize(
    ("source", "code", "line", "column"),
    [
        ("KILA a TECKA", "MISSING_MAIN", 1, 1),
        ("JDEM NA TO\nKILA a TECKA", "MISSING_PROGRAM_END", 2, 13),
        ("JDEM NA TO\nHOTOVO VOLE\nKILA a TECKA", "CODE_AFTER_END", 3, 1),
        ("JDEM NA TO\nKILA a\nHOTOVO VOLE", "MISSING_TECKA", 2, 7),
        ("JDEM NA TO\nKILA a = (jedna + dva TECKA\nHOTOVO VOLE", "MISSING_CLOSING_PAREN", 2, 22),
        ("JDEM NA TO\nCVIK f() {\nKILA a TECKA\nHOTOVO VOLE", "MISSING_CLOSING_BRACE", 3, 13),
        ("JDEM NA TO\nKILA a = jedna +", "UNEXPECTED_END_OF_FILE", 2, 17),
        ("JDEM NA TO\nKILA pet TECKA\nHOTOVO VOLE", "RESERVED_WORD_AS_IDENTIFIER", 2, 6),
        ("JDEM NA TO\nKILA PAKLIZE TECKA\nHOTOVO VOLE", "RESERVED_WORD_AS_IDENTIFIER", 2, 6),
        # comparisons do not chain, the parser stops before the second <
        ("JDEM NA TO\nKILA a = b < c < d TECKA\nHOTOVO VOLE", "MISSING_TECKA", 2, 15),
        # multiple assignment is not allowed in a declaration
        ("JDEM NA TO\nKILA a = b = nula TECKA\nHOTOVO VOLE", "MISSING_TECKA", 2, 11),
    ],
)
def test_syntax_error_position(source: str, code: str, line: int, column: int) -> None:
    error = syntax_error(source)
    assert (error.code, error.line, error.column) == (code, line, column)


@pytest.mark.parametrize(
    ("body", "expected", "found", "column"),
    [
        ("KILA a = jedna * TECKA", "výraz", "TECKA", 18),
        ("PR KILA X = a TECKA", "číslo, JO nebo NESMYSL", "a", 13),
        ("KILA a = PAKLIZE (b) c TECKA", "JINAC", "TECKA", 24),
        ("CVIK f(a) { }", "KILA, TAKJAK nebo KECY", "a", 8),
        ("PR X = jedna TECKA", "KILA, TAKJAK nebo KECY", "X", 4),
    ],
)
def test_unexpected_token(body: str, expected: str, found: str, column: int) -> None:
    error = syntax_error(f"JDEM NA TO\n{body}\nHOTOVO VOLE")
    assert (error.code, error.line, error.column) == ("UNEXPECTED_TOKEN", 2, column)
    assert error.params == {"expected": expected, "found": found}


def test_nonsense_input_raises_grznar_error() -> None:
    tokens = [
        Token(TokenType.RIGHT_PAREN, ")", 1, 1),
        Token(TokenType.EOF, "", 1, 2),
    ]
    with pytest.raises(GrznarError) as info:
        Parser(tokens).parse()
    assert info.value.code == "MISSING_MAIN"


# --- statements ---


def test_assignment_and_call_differ_by_second_token() -> None:
    program = parse("a = b = c TECKA\nf(a) TECKA")
    assert program.items == [
        Assignment(
            [Variable("a", line=2, column=1), Variable("b", line=2, column=5)],
            Variable("c", line=2, column=9),
            line=2,
            column=1,
        ),
        CallStatement(
            Call("f", [Variable("a", line=3, column=3)], line=3, column=1), line=3, column=1
        ),
    ]


def test_assignment_of_comparison_is_not_another_target() -> None:
    statement = parse("a = b == c TECKA").items[0]
    assert isinstance(statement, Assignment)
    assert show(statement.expression) == "(== b c)"


def test_parallel_assignment() -> None:
    assert parse("{a, b} = {b, a + jedna} TECKA").items == [
        ParallelAssignment(
            [Variable("a", line=2, column=2), Variable("b", line=2, column=5)],
            [
                Variable("b", line=2, column=11),
                BinaryOperation(
                    "+",
                    Variable("a", line=2, column=14),
                    Number(1, line=2, column=18),
                    line=2,
                    column=16,
                ),
            ],
            line=2,
            column=1,
        )
    ]


def test_short_statements() -> None:
    program = parse(
        "SEZER(a) TECKA\nJEDEM TECKA\nKASLU NA TO TECKA\nVPAL TECKA\nVPAL a TECKA"
    )
    assert program.items == [
        ReadStatement(Variable("a", line=2, column=7), line=2, column=1),
        ContinueStatement(line=3, column=1),
        BreakStatement(line=4, column=1),
        ReturnStatement(None, line=5, column=1),
        ReturnStatement(Variable("a", line=6, column=6), line=6, column=1),
    ]


def test_print_with_string_and_expression() -> None:
    assert parse('ZARVI("x =", a) TECKA').items == [
        PrintStatement(
            [String("x =", line=2, column=7), Variable("a", line=2, column=14)], line=2, column=1
        )
    ]


def test_string_declaration_and_literal_as_expression() -> None:
    assert parse('KECY a = "x", b TECKA\nb = PAKLIZE (JO) a JINAC "y" TECKA').items == [
        VariableDeclaration(
            DataType.STRING,
            [
                VariableInit("a", String("x", line=2, column=10), line=2, column=6),
                VariableInit("b", None, line=2, column=15),
            ],
            line=2,
            column=1,
        ),
        Assignment(
            [Variable("b", line=3, column=1)],
            Ternary(
                Boolean(True, line=3, column=14),
                Variable("a", line=3, column=18),
                String("y", line=3, column=26),
                line=3,
                column=5,
            ),
            line=3,
            column=1,
        ),
    ]


def test_do_until() -> None:
    assert parse("MAKEJ { } AZ (a) TECKA").items == [
        DoStatement(
            Block([], line=2, column=7), Variable("a", line=2, column=15), True, line=2, column=1
        )
    ]


def test_for_with_negative_step_and_without_step() -> None:
    program = parse("SERIE i = a DO b PO -dva { }\nSERIE i = a DO b { }")
    assert [item.step for item in program.items if isinstance(item, ForStatement)] == [-2, 1]


def test_switch_labels() -> None:
    switch = parse("COPAK (a) { DYZ -jedna: DYZ MAX: VOSTATNI: }").items[0]
    assert switch == SwitchStatement(
        Variable("a", line=2, column=8),
        [
            SwitchCase(Number(-1, line=2, column=17), [], line=2, column=13),
            SwitchCase(Variable("MAX", line=2, column=29), [], line=2, column=25),
        ],
        [],
        line=2,
        column=1,
    )


@pytest.mark.parametrize(
    ("body", "code", "line", "column"),
    [
        ("jedna = a TECKA", "INVALID_ASSIGNMENT_TARGET", 2, 1),
        ("COPAK (a) { VOSTATNI: VOSTATNI: }", "DUPLICATE_DEFAULT", 2, 23),
        ("PAKLIZE (a) { ZARVI(a) TECKA", "MISSING_CLOSING_BRACE", 2, 29),
        ("ZARVI(a TECKA", "MISSING_CLOSING_PAREN", 2, 8),
        ("f(a)", "MISSING_TECKA", 2, 5),
        # the missing TECKA points to the end of its line, not to the next statement
        ("ZARVI(jedna)\n\nZARVI(dva) TECKA", "MISSING_TECKA", 2, 13),
        ("MAKEJ { } TECKA", "UNEXPECTED_TOKEN", 2, 11),
    ],
)
def test_statement_errors(body: str, code: str, line: int, column: int) -> None:
    error = syntax_error(f"JDEM NA TO\n{body}\nHOTOVO VOLE")
    assert (error.code, error.line, error.column) == (code, line, column)


# --- examples ---


def without_types(node: Node) -> Node:
    """copy of a fixture with data_type cleared, as the parser leaves it"""
    copy = deepcopy(node)
    stack: list[object] = [copy]
    while stack:
        value = stack.pop()
        if isinstance(value, list):
            stack.extend(value)
        elif isinstance(value, Node):
            if isinstance(value, Expression):
                value.data_type = None
            stack.extend(getattr(value, field.name) for field in fields(value))
    return copy


@pytest.mark.parametrize("name", sorted(AST_EXAMPLES))
def test_example_parses_to_fixture(name: str) -> None:
    source = (EXAMPLES / f"{name}.grz").read_text(encoding="utf-8")
    assert Parser(tokenize(source)).parse() == without_types(AST_EXAMPLES[name])


def test_every_example_has_an_ast_fixture() -> None:
    assert sorted(AST_EXAMPLES) == sorted(path.stem for path in EXAMPLES.glob("*.grz"))


@pytest.mark.parametrize("name", sorted(AST_EXAMPLES))
def test_example_analyzes_to_fixture(name: str) -> None:
    # the fixtures carry data_type, which only semantics fills in, so analyze() runs too
    source = (EXAMPLES / f"{name}.grz").read_text(encoding="utf-8")
    try:
        program = Parser(tokenize(source)).parse()
        analyze(program)
    except NotImplementedError:
        pytest.skip("lexer, parser or semantics not implemented yet")
    assert program == AST_EXAMPLES[name]
