"""Tests of the semantic analyzer: scopes, types and statement placement."""

import pytest

from grznar.analysis.ast_nodes import (
    BinaryOperation,
    DataType,
    Number,
    Program,
    Variable,
    VariableDeclaration,
)
from grznar.analysis.lexer import tokenize
from grznar.analysis.parser import Parser
from grznar.analysis.semantics import analyze
from grznar.errors import GrznarError


def check(body: str) -> Program:
    """parse and analyze a program, the body starts on line 2"""
    program = Parser(tokenize(f"JDEM NA TO\n{body}\nHOTOVO VOLE")).parse()
    analyze(program)
    return program


def semantic_error(body: str) -> GrznarError:
    with pytest.raises(GrznarError) as info:
        check(body)
    return info.value


def test_expression_types_are_filled_in() -> None:
    declaration = check("KILA a = jedna TECKA\nTAKJAK b = a < dva TECKA").items[1]
    assert isinstance(declaration, VariableDeclaration)
    expression = declaration.variables[0].initializer
    assert isinstance(expression, BinaryOperation)
    assert isinstance(expression.left, Variable)
    assert isinstance(expression.right, Number)
    assert (expression.data_type, expression.left.data_type, expression.right.data_type) == (
        DataType.BOOL,
        DataType.INT,
        DataType.INT,
    )


@pytest.mark.parametrize(
    "body",
    [
        # a block may hide an outer variable
        "KILA a TECKA\nPAKLIZE (JO) { TAKJAK a = JO TECKA }",
        # every branch returns
        "CVIK KILA f(KILA n) { PAKLIZE (n > nula) { VPAL n TECKA } JINAC { VPAL nula TECKA } }",
        "CVIK KILA f() { PAKLIZE (JO) { VPAL jedna TECKA } JINAC PAKLIZE (NESMYSL) "
        "{ VPAL dva TECKA } JINAC { VPAL tri TECKA } }",
        # break in COPAK belongs to the enclosing loop
        "KILA i TECKA\nDOKAVAD (JO) { COPAK (i) { DYZ jedna: KASLU NA TO TECKA } }",
        "CVIK p() { VPAL TECKA }\np() TECKA",
        "CVIK KILA f() { VPAL jedna TECKA }\nf() TECKA",
        "KILA a, b TECKA\n{a, b} = {b, a} TECKA",
        "TAKJAK t = JO == NESMYSL TECKA",
        "KILA i TECKA\nSERIE i = deset DO jedna PO -jedna { JEDEM TECKA }",
        "PR KILA MAX = -pet TECKA\nKILA k = MAX TECKA\nCOPAK (k) { DYZ MAX: DYZ pet: }",
        'ZARVI("a", jedna, JO) TECKA',
        "KILA a TECKA\nMAKEJ { KILA b = a TECKA } AZ (a > nula) TECKA",
        'KECY a = "x", b TECKA\nb = a TECKA\nKECY c = PAKLIZE (JO) a JINAC "y" TECKA',
        'CVIK KECY f(KECY t) { VPAL t TECKA }\nKECY a = f("x") TECKA\nZARVI(a, f(a)) TECKA',
    ],
)
def test_valid_program(body: str) -> None:
    check(body)


@pytest.mark.parametrize(
    ("body", "code", "line", "column"),
    [
        # declarations and scopes
        ("a = jedna TECKA", "UNDECLARED_IDENTIFIER", 2, 1),
        ("KILA a = a TECKA", "UNDECLARED_IDENTIFIER", 2, 10),
        ("PAKLIZE (JO) { KILA a TECKA }\na = jedna TECKA", "UNDECLARED_IDENTIFIER", 3, 1),
        ("KILA a TECKA\nKILA a TECKA", "DUPLICATE_DECLARATION", 3, 6),
        ("CVIK f() { }\nCVIK f() { }", "DUPLICATE_DECLARATION", 3, 1),
        ("CVIK f(KILA x) { KILA x TECKA }", "DUPLICATE_DECLARATION", 2, 23),
        ("PR KILA MAX = pet TECKA\nMAX = sest TECKA", "ASSIGNMENT_TO_CONSTANT", 3, 1),
        ("CVIK p() { }\nKILA a = p TECKA", "NOT_A_VARIABLE", 3, 10),
        ("CVIK p() { }\np = jedna TECKA", "NOT_A_VARIABLE", 3, 1),
        # types
        ("KILA a = JO TECKA", "TYPE_MISMATCH", 2, 10),
        ("PR KILA X = JO TECKA", "TYPE_MISMATCH", 2, 13),
        ("KILA a = jedna + JO TECKA", "TYPE_MISMATCH", 2, 16),
        ("TAKJAK t = JO < NESMYSL TECKA", "TYPE_MISMATCH", 2, 15),
        ("TAKJAK t = jedna == JO TECKA", "TYPE_MISMATCH", 2, 18),
        ("TAKJAK t = NE jedna TECKA", "TYPE_MISMATCH", 2, 12),
        ("KILA a = -JO TECKA", "TYPE_MISMATCH", 2, 10),
        ("KILA a = PAKLIZE (JO) jedna JINAC JO TECKA", "TYPE_MISMATCH", 2, 35),
        ("KILA a TECKA\nTAKJAK b TECKA\na = b = jedna TECKA", "TYPE_MISMATCH", 4, 9),
        ("KECY a = jedna TECKA", "TYPE_MISMATCH", 2, 10),
        ('KILA a = "x" TECKA', "TYPE_MISMATCH", 2, 10),
        ('KECY a = "x" + "y" TECKA', "TYPE_MISMATCH", 2, 14),
        ('KECY a TECKA\nTAKJAK t = a == a TECKA', "TYPE_MISMATCH", 3, 14),
        ('KECY a TECKA\nSEZER(a) TECKA', "TYPE_MISMATCH", 3, 7),
        ('KECY a TECKA\nCOPAK (a) { }', "TYPE_MISMATCH", 3, 8),
        ('CVIK p(KECY t) { }\np(jedna) TECKA', "TYPE_MISMATCH", 3, 3),
        ('CVIK KILA f() { VPAL "x" TECKA }', "TYPE_MISMATCH", 2, 22),
        ('PAKLIZE ("x") { }', "CONDITION_NOT_BOOLEAN", 2, 10),
        ("PAKLIZE (jedna) { }", "CONDITION_NOT_BOOLEAN", 2, 10),
        ("MAKEJ { } DOKAVAD (jedna) TECKA", "CONDITION_NOT_BOOLEAN", 2, 20),
        # functions
        ("KILA a TECKA\na() TECKA", "NOT_A_FUNCTION", 3, 1),
        ("CVIK p(KILA x) { }\np() TECKA", "WRONG_ARGUMENT_COUNT", 3, 1),
        ("CVIK p(KILA x) { }\np(JO) TECKA", "TYPE_MISMATCH", 3, 3),
        ("CVIK p() { }\nKILA a = p() TECKA", "TYPE_MISMATCH", 3, 10),
        ("CVIK KILA f() { }", "MISSING_RETURN", 2, 1),
        ("CVIK KILA f() { PAKLIZE (JO) { VPAL jedna TECKA } }", "MISSING_RETURN", 2, 1),
        ("CVIK KILA f() { VPAL TECKA }", "MISSING_RETURN", 2, 17),
        ("CVIK KILA f() { VPAL JO TECKA }", "TYPE_MISMATCH", 2, 22),
        ("VPAL TECKA", "RETURN_OUTSIDE_FUNCTION", 2, 1),
        ("CVIK p() { VPAL jedna TECKA }", "RETURN_VALUE_IN_PROCEDURE", 2, 12),
        # loops
        ("KASLU NA TO TECKA", "BREAK_OUTSIDE_LOOP", 2, 1),
        ("JEDEM TECKA", "CONTINUE_OUTSIDE_LOOP", 2, 1),
        ("KILA i TECKA\nSERIE i = jedna DO dva PO nula { }", "ZERO_STEP", 3, 1),
        ("TAKJAK i TECKA\nSERIE i = JO DO JO { }", "TYPE_MISMATCH", 3, 7),
        ("TAKJAK t TECKA\nSEZER(t) TECKA", "TYPE_MISMATCH", 3, 7),
        # switch and parallel assignment
        ("COPAK (JO) { }", "TYPE_MISMATCH", 2, 8),
        ("COPAK (jedna) { DYZ jedna: DYZ jedna: }", "DUPLICATE_CASE", 2, 32),
        (
            "PR KILA JEDNA = jedna TECKA\nCOPAK (jedna) { DYZ jedna: DYZ JEDNA: }",
            "DUPLICATE_CASE",
            3,
            32,
        ),
        ("KILA k TECKA\nCOPAK (k) { DYZ k: }", "CASE_LABEL_NOT_CONSTANT", 3, 17),
        ("KILA a, b TECKA\n{a, b} = {jedna} TECKA", "PARALLEL_COUNT_MISMATCH", 3, 1),
        ("KILA a TECKA\n{a, a} = {deset, dvacet} TECKA", "DUPLICATE_TARGET", 3, 5),
    ],
)
def test_semantic_error(body: str, code: str, line: int, column: int) -> None:
    error = semantic_error(body)
    assert (error.code, error.line, error.column) == (code, line, column)


def test_error_parameters() -> None:
    assert semantic_error("KILA a = JO TECKA").params == {"expected": "KILA", "found": "TAKJAK"}
    assert semantic_error("CVIK p(KILA x) { }\np() TECKA").params == {
        "name": "p",
        "expected": 1,
        "found": 0,
    }
