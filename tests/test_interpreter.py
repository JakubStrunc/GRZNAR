"""Tests of the PL/0 interpreter on hand-written instruction lists.

Calls use the convention of the generator (architektura.md, Paměť a volání): the caller
reserves one cell for the
result (functions only), pushes the arguments and calls. Inside the callee the last
argument is at address -1, the one before it at -2 and the result cell just below the
arguments. After RET the caller drops the arguments with a negative INT, so the result
stays on top of the stack.
"""

import io
import sys

import pytest

from grznar.errors import GrznarError
from grznar.interpreter import INT_MAX, INT_MIN, Interpreter
from grznar.synthesis.instructions import Instruction, Op, OprCode, WriteMode

NUMBER = WriteMode.NUMBER.value
CHARACTER = WriteMode.CHARACTER.value
NEWLINE = [Instruction(Op.LIT, 0, ord("\n")), Instruction(Op.WRI, 0, CHARACTER)]


def run_output(program: list[Instruction], capsys: pytest.CaptureFixture[str]) -> str:
    Interpreter(program).run()
    return capsys.readouterr().out


def run_error(program: list[Instruction]) -> GrznarError:
    with pytest.raises(GrznarError) as caught:
        Interpreter(program).run()
    return caught.value


def evaluate(code: OprCode, operands: tuple[int, ...]) -> int:
    """Push the operands in the main block, apply `OPR code` and return the result."""
    program = [Instruction(Op.INT, 0, 3)]
    program += [Instruction(Op.LIT, 0, operand) for operand in operands]
    program += [Instruction(Op.OPR, 0, code.value), Instruction(Op.RET, 0, 0)]
    interpreter = Interpreter(program)
    interpreter.run()
    return interpreter.stack[3]


def test_addition_leaves_result_on_stack() -> None:
    # INT 0 3 reserves cells 0..2 of the activation record, so the result is in cell 3
    program = [
        Instruction(Op.INT, 0, 3),
        Instruction(Op.LIT, 0, 2),
        Instruction(Op.LIT, 0, 3),
        Instruction(Op.OPR, 0, OprCode.ADD.value),
        Instruction(Op.RET, 0, 0),
    ]
    interpreter = Interpreter(program)
    interpreter.run()
    assert interpreter.stack[3] == 5


@pytest.mark.parametrize(
    ("code", "operands", "expected"),
    [
        (OprCode.NEG, (5,), -5),
        (OprCode.ODD, (3,), 1),
        (OprCode.ODD, (-3,), 1),
        (OprCode.ODD, (4,), 0),
        (OprCode.ADD, (2, 3), 5),
        (OprCode.SUB, (2, 3), -1),
        (OprCode.MUL, (-4, 5), -20),
        (OprCode.DIV, (7, 2), 3),
        (OprCode.DIV, (-7, 2), -3),
        (OprCode.DIV, (7, -2), -3),
        (OprCode.DIV, (-7, -2), 3),
        (OprCode.MOD, (7, 3), 1),
        (OprCode.MOD, (-7, 3), -1),
        (OprCode.MOD, (7, -3), 1),
        (OprCode.EQ, (2, 2), 1),
        (OprCode.EQ, (2, 3), 0),
        (OprCode.NE, (2, 3), 1),
        (OprCode.LT, (2, 3), 1),
        (OprCode.LT, (3, 3), 0),
        (OprCode.GE, (3, 3), 1),
        (OprCode.GT, (3, 2), 1),
        (OprCode.LE, (3, 2), 0),
    ],
)
def test_operation(code: OprCode, operands: tuple[int, ...], expected: int) -> None:
    assert evaluate(code, operands) == expected


def test_while_loop_sums_one_to_ten(capsys: pytest.CaptureFixture[str]) -> None:
    program = [
        Instruction(Op.INT, 0, 5),  # 0: i at 3, sum at 4
        Instruction(Op.LIT, 0, 1),  # 1: i = 1
        Instruction(Op.STO, 0, 3),
        Instruction(Op.LIT, 0, 0),  # 3: sum = 0
        Instruction(Op.STO, 0, 4),
        Instruction(Op.LOD, 0, 3),  # 5: while i <= 10
        Instruction(Op.LIT, 0, 10),
        Instruction(Op.OPR, 0, OprCode.LE.value),
        Instruction(Op.JMC, 0, 18),
        Instruction(Op.LOD, 0, 4),  # 9: sum = sum + i
        Instruction(Op.LOD, 0, 3),
        Instruction(Op.OPR, 0, OprCode.ADD.value),
        Instruction(Op.STO, 0, 4),
        Instruction(Op.LOD, 0, 3),  # 13: i = i + 1
        Instruction(Op.LIT, 0, 1),
        Instruction(Op.OPR, 0, OprCode.ADD.value),
        Instruction(Op.STO, 0, 3),
        Instruction(Op.JMP, 0, 5),
        Instruction(Op.LOD, 0, 4),  # 18: print sum
        Instruction(Op.WRI, 0, NUMBER),
        Instruction(Op.RET, 0, 0),
    ]
    assert run_output(program, capsys) == "55"


def test_write_characters_as_code_points(capsys: pytest.CaptureFixture[str]) -> None:
    program = [Instruction(Op.INT, 0, 3)]
    for character in "JO č\n":
        program += [Instruction(Op.LIT, 0, ord(character)), Instruction(Op.WRI, 0, CHARACTER)]
    program.append(Instruction(Op.RET, 0, 0))
    assert run_output(program, capsys) == "JO č\n"


def test_recursive_function_with_global_counter(capsys: pytest.CaptureFixture[str]) -> None:
    # CVIK KILA faktorial(KILA n) counts its calls in the global variable `calls`.
    # In the recursion the dynamic link points to the previous faktorial, the static link
    # to the main block, so LOD 1 3 must follow the static link to reach `calls`.
    program = [
        Instruction(Op.JMP, 0, 23),  # 0
        # faktorial(n): n at -1, result cell at -2
        Instruction(Op.INT, 0, 3),  # 1
        Instruction(Op.LOD, 1, 3),  # 2: calls = calls + 1
        Instruction(Op.LIT, 0, 1),
        Instruction(Op.OPR, 0, OprCode.ADD.value),
        Instruction(Op.STO, 1, 3),
        Instruction(Op.LOD, 0, -1),  # 6: PAKLIZE (n <= 1)
        Instruction(Op.LIT, 0, 1),
        Instruction(Op.OPR, 0, OprCode.LE.value),
        Instruction(Op.JMC, 0, 13),
        Instruction(Op.LIT, 0, 1),  # 10: VPAL 1
        Instruction(Op.STO, 0, -2),
        Instruction(Op.RET, 0, 0),
        Instruction(Op.LOD, 0, -1),  # 13: VPAL n * faktorial(n - 1)
        Instruction(Op.INT, 0, 1),  # result cell of the inner call
        Instruction(Op.LOD, 0, -1),
        Instruction(Op.LIT, 0, 1),
        Instruction(Op.OPR, 0, OprCode.SUB.value),
        Instruction(Op.CAL, 1, 1),  # 18: called one level deeper than declared
        Instruction(Op.INT, 0, -1),  # drop the argument, the result stays on top
        Instruction(Op.OPR, 0, OprCode.MUL.value),
        Instruction(Op.STO, 0, -2),
        Instruction(Op.RET, 0, 0),
        # main block: calls at 3
        Instruction(Op.INT, 0, 4),  # 23
        Instruction(Op.LIT, 0, 0),
        Instruction(Op.STO, 0, 3),
        Instruction(Op.INT, 0, 1),  # 26: ZARVI(faktorial(5))
        Instruction(Op.LIT, 0, 5),
        Instruction(Op.CAL, 0, 1),
        Instruction(Op.INT, 0, -1),
        Instruction(Op.WRI, 0, NUMBER),
        *NEWLINE,
        Instruction(Op.LOD, 0, 3),  # ZARVI(calls)
        Instruction(Op.WRI, 0, NUMBER),
        *NEWLINE,
        Instruction(Op.RET, 0, 0),
    ]
    assert run_output(program, capsys) == "120\n5\n"


def test_nested_procedures_follow_static_chain(capsys: pytest.CaptureFixture[str]) -> None:
    # Procedure B is declared inside procedure A, A inside the main block (plain PL/0 allows
    # it, Grznar++ does not). B reads x from A (level 1) and g from the main block (level 2).
    program = [
        Instruction(Op.JMP, 0, 12),  # 0
        # B: g = g + x
        Instruction(Op.INT, 0, 3),  # 1
        Instruction(Op.LOD, 2, 3),
        Instruction(Op.LOD, 1, 3),
        Instruction(Op.OPR, 0, OprCode.ADD.value),
        Instruction(Op.STO, 2, 3),
        Instruction(Op.RET, 0, 0),
        # A: x at 3; x = 10, call B
        Instruction(Op.INT, 0, 4),  # 7
        Instruction(Op.LIT, 0, 10),
        Instruction(Op.STO, 0, 3),
        Instruction(Op.CAL, 0, 1),
        Instruction(Op.RET, 0, 0),
        # main block: g at 3; g = 5, call A, print g
        Instruction(Op.INT, 0, 4),  # 12
        Instruction(Op.LIT, 0, 5),
        Instruction(Op.STO, 0, 3),
        Instruction(Op.CAL, 0, 7),
        Instruction(Op.LOD, 0, 3),
        Instruction(Op.WRI, 0, NUMBER),
        Instruction(Op.RET, 0, 0),
    ]
    assert run_output(program, capsys) == "15"


def test_read_integers(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(" -42 \n7\n"))
    program = [
        Instruction(Op.INT, 0, 3),
        Instruction(Op.REA, 0, 0),
        Instruction(Op.WRI, 0, NUMBER),
        Instruction(Op.LIT, 0, ord(" ")),
        Instruction(Op.WRI, 0, CHARACTER),
        Instruction(Op.REA, 0, 0),
        Instruction(Op.WRI, 0, NUMBER),
        Instruction(Op.RET, 0, 0),
    ]
    assert run_output(program, capsys) == "-42 7"


@pytest.mark.parametrize("code", [OprCode.DIV, OprCode.MOD])
def test_division_by_zero_reports_line(code: OprCode) -> None:
    program = [
        Instruction(Op.INT, 0, 3, line=1),
        Instruction(Op.LIT, 0, 1, line=4),
        Instruction(Op.LIT, 0, 0, line=4),
        Instruction(Op.OPR, 0, code.value, line=4),
        Instruction(Op.RET, 0, 0, line=5),
    ]
    error = run_error(program)
    assert (error.code, error.line, error.column) == ("DIVISION_BY_ZERO", 4, 0)


@pytest.mark.parametrize(
    ("code", "operands"),
    [
        (OprCode.ADD, (INT_MAX, 1)),
        (OprCode.SUB, (INT_MIN, 1)),
        (OprCode.MUL, (65_536, 65_536)),
        (OprCode.NEG, (INT_MIN,)),
        (OprCode.DIV, (INT_MIN, -1)),
    ],
)
def test_integer_overflow_reports_line(code: OprCode, operands: tuple[int, ...]) -> None:
    program = [Instruction(Op.INT, 0, 3, line=1)]
    program += [Instruction(Op.LIT, 0, operand, line=2) for operand in operands]
    program += [Instruction(Op.OPR, 0, code.value, line=3), Instruction(Op.RET, 0, 0, line=4)]
    error = run_error(program)
    assert (error.code, error.line, error.column) == ("INTEGER_OVERFLOW", 3, 0)


def test_endless_recursion_overflows_stack() -> None:
    program = [
        Instruction(Op.JMP, 0, 3, line=1),
        Instruction(Op.INT, 0, 3, line=2),  # 1: procedure calling itself forever
        Instruction(Op.CAL, 1, 1, line=2),
        Instruction(Op.INT, 0, 3, line=5),  # 3: main block
        Instruction(Op.CAL, 0, 1, line=6),
        Instruction(Op.RET, 0, 0, line=7),
    ]
    error = run_error(program)
    assert (error.code, error.line, error.column) == ("STACK_OVERFLOW", 2, 0)


@pytest.mark.parametrize(
    ("text", "code"),
    [
        ("abc\n", "INVALID_INPUT"),
        ("", "INVALID_INPUT"),
        ("\n", "INVALID_INPUT"),
        ("1.5\n", "INVALID_INPUT"),
        ("--3\n", "INVALID_INPUT"),
        ("1_000\n", "INVALID_INPUT"),
        ("12 13\n", "INVALID_INPUT"),
        ("3000000000\n", "INTEGER_OVERFLOW"),
    ],
)
def test_bad_input_reports_line(text: str, code: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))
    program = [
        Instruction(Op.INT, 0, 3, line=1),
        Instruction(Op.REA, 0, 0, line=8),
        Instruction(Op.RET, 0, 0, line=9),
    ]
    error = run_error(program)
    assert (error.code, error.line, error.column) == (code, 8, 0)


def test_input_that_is_not_text(monkeypatch: pytest.MonkeyPatch) -> None:
    stdin = io.TextIOWrapper(io.BytesIO(b"\xe9\n"), encoding="utf-8")
    monkeypatch.setattr(sys, "stdin", stdin)
    program = [Instruction(Op.INT, 0, 3, line=1), Instruction(Op.REA, 0, 0, line=4)]
    error = run_error(program)
    assert (error.code, error.line) == ("INVALID_INPUT", 4)


def test_print_string_from_its_address(capsys: pytest.CaptureFixture[str]) -> None:
    # text "hí" at address 3: length in cell 3, the characters in cells 4 and 5
    program = [
        Instruction(Op.INT, 0, 6),
        Instruction(Op.LIT, 0, 2),
        Instruction(Op.STO, 0, 3),
        Instruction(Op.LIT, 0, ord("h")),
        Instruction(Op.STO, 0, 4),
        Instruction(Op.LIT, 0, ord("í")),
        Instruction(Op.STO, 0, 5),
        Instruction(Op.LIT, 0, 3),
        Instruction(Op.WRI, 0, WriteMode.STRING.value),
        Instruction(Op.RET, 0, 0),
    ]
    assert run_output(program, capsys) == "hí"
