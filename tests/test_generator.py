"""Tests of the code generator: the generated instructions are run by the interpreter.

The examples start from the hand-built AST in fixtures, so they do not need the parser.
Constructs without an example are compiled from short Grznar++ sources through the real
lexer, parser and semantics, which is much shorter than building their AST by hand.
"""

import io
import sys
from pathlib import Path

import pytest

from fixtures.ast_examples import AST_EXAMPLES
from grznar.analysis.lexer import tokenize
from grznar.analysis.parser import Parser
from grznar.analysis.semantics import analyze
from grznar.errors import GrznarError
from grznar.interpreter import Interpreter
from grznar.synthesis.generator import generate
from grznar.synthesis.instructions import Instruction

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def compile_source(items: str) -> list[Instruction]:
    """Compile a program with these items; JDEM NA TO is line 1, so items start on line 2."""
    program = Parser(tokenize(f"JDEM NA TO\n{items}\nHOTOVO VOLE\n")).parse()
    analyze(program)
    return generate(program)


def run_source(items: str, capsys: pytest.CaptureFixture[str]) -> str:
    Interpreter(compile_source(items)).run()
    return capsys.readouterr().out


def run_error(items: str) -> GrznarError:
    with pytest.raises(GrznarError) as caught:
        Interpreter(compile_source(items)).run()
    return caught.value


@pytest.mark.parametrize("name", sorted(AST_EXAMPLES))
def test_example_from_ast(name: str, capsys: pytest.CaptureFixture[str]) -> None:
    Interpreter(generate(AST_EXAMPLES[name])).run()
    expected = (EXAMPLES / f"{name}.out").read_text(encoding="utf-8")
    assert capsys.readouterr().out == expected


def test_layout_of_a_small_program() -> None:
    instructions = compile_source("KILA x = pet TECKA\nZARVI(x) TECKA")
    assert [str(instruction) for instruction in instructions] == [
        "INT 0 4",  # record of the main block: 3 cells + x
        "LIT 0 5",
        "STO 0 3",
        "LOD 0 3",
        "WRI 0 0",
        "LIT 0 10",  # newline at the end of ZARVI
        "WRI 0 1",
        "RET 0 0",
    ]
    assert [instruction.line for instruction in instructions] == [1, 2, 2, 3, 3, 3, 3, 1]


def test_function_is_skipped_and_reaches_global_one_level_up() -> None:
    instructions = compile_source(
        "KILA g = jedna TECKA\nCVIK KILA f(KILA n) {\n    VPAL g + n TECKA\n}\nZARVI(f(dva)) TECKA"
    )
    text = [str(instruction) for instruction in instructions]
    assert text[3] == "JMP 0 10"  # the main block jumps over the body of f
    assert text[4:10] == [
        "INT 0 3",  # entry of f, no local variables
        "LOD 1 3",  # g: one static link up to the main block
        "LOD 0 -1",  # n: the only argument, just below the record
        "OPR 0 2",
        "STO 0 -2",  # result cell below the argument
        "RET 0 0",
    ]
    assert text[10:14] == ["INT 0 1", "LIT 0 2", "CAL 0 4", "INT 0 -1"]


def test_string_is_stored_in_main_record_and_variable_holds_its_address() -> None:
    instructions = compile_source('KECY a = "ok" TECKA\nZARVI(a) TECKA')
    assert [str(instruction) for instruction in instructions] == [
        "INT 0 7",  # 3 cells + text "ok" (length + 2 characters) + a
        "LIT 0 2",  # length
        "STO 0 3",
        "LIT 0 111",  # o
        "STO 0 4",
        "LIT 0 107",  # k
        "STO 0 5",
        "LIT 0 3",  # address of the text
        "STO 0 6",  # a
        "LOD 0 6",
        "WRI 0 2",  # print the text at the address
        "LIT 0 10",
        "WRI 0 1",
        "RET 0 0",
    ]


def test_string_assignment_copies_value(capsys: pytest.CaptureFixture[str]) -> None:
    source = r"""
KECY a = "kratky" TECKA
KECY b, prazdna TECKA
ZARVI("[", prazdna, "]") TECKA
b = a TECKA
a = "mnohem delší text s \"uvozovkami\" a \\" TECKA
ZARVI(a) TECKA
ZARVI(b) TECKA
b = "x" TECKA
ZARVI(a, b) TECKA
a = b = "stejny" TECKA
b = "jiny" TECKA
{a, b} = {b, a} TECKA
ZARVI(a, b) TECKA
"""
    assert run_source(source, capsys) == (
        "[  ]\n"
        'mnohem delší text s "uvozovkami" a \\\n'
        "kratky\n"
        'mnohem delší text s "uvozovkami" a \\ x\n'
        "jiny stejny\n"
    )


def test_strings_as_parameters_and_results(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
CVIK KECY vyber(TAKJAK silnej, KECY jinak) {
    KECY lokalni = "z funkce" TECKA
    VPAL PAKLIZE (silnej) lokalni JINAC jinak TECKA
}
CVIK rvi(KECY t) {
    ZARVI("řvu:", t) TECKA
}
KECY v = vyber(JO, "x") TECKA
rvi(v) TECKA
rvi(vyber(NESMYSL, "kuře")) TECKA
v = "z funkce" TECKA
ZARVI(v, vyber(NESMYSL, v)) TECKA
"""
    assert run_source(source, capsys) == "řvu: z funkce\nřvu: kuře\nz funkce z funkce\n"


def test_variables_without_value_start_at_zero(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
KILA x TECKA
TAKJAK t TECKA
ZARVI(x, t) TECKA
SERIE x = jedna DO dva {
    KILA y TECKA
    ZARVI(y) TECKA
    y = pet TECKA
}
"""
    assert run_source(source, capsys) == "0 NESMYSL\n0\n0\n"


def test_constants(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
PR KILA MINUS = -pet TECKA
PR TAKJAK ANO = JO TECKA
ZARVI(MINUS, ANO, MINUS * dva) TECKA
"""
    assert run_source(source, capsys) == "-5 JO -10\n"


def test_assignments(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
KILA a = jedna, b = dva, c TECKA
{a, b} = {b, a} TECKA
ZARVI(a, b) TECKA
{a, b} = {a + b, a - b} TECKA
ZARVI(a, b) TECKA
a = b = c = sedm TECKA
ZARVI(a, b, c) TECKA
"""
    assert run_source(source, capsys) == "2 1\n3 1\n7 7 7\n"


def test_expressions(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
KILA x = pet TECKA
ZARVI(-sedm / dva, -sedm % dva, dva + tri * ctyri, (dva + tri) * ctyri) TECKA
ZARVI(JO A NESMYSL, JO NEBO NESMYSL, NESMYSL NEBO NESMYSL, JO NEBO JO, NE JO) TECKA
ZARVI((JO NEBO JO) == JO, (JO NEBO JO) != (NE NESMYSL)) TECKA
ZARVI(JO == JO, JO != NESMYSL, NE (jedna < dva)) TECKA
ZARVI(PAKLIZE (x < tri) jedna JINAC PAKLIZE (x < sest) dva JINAC tri) TECKA
ZARVI(PAKLIZE (x > nula) JO JINAC NESMYSL, "x je", x) TECKA
"""
    assert run_source(source, capsys) == (
        "-3 -1 14 20\nNESMYSL JO NESMYSL JO NESMYSL\nJO NESMYSL\nJO JO NESMYSL\n2\nJO x je 5\n"
    )


def test_if_without_else(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
PAKLIZE (jedna > dva) {
    ZARVI("ne") TECKA
}
ZARVI("konec") TECKA
"""
    assert run_source(source, capsys) == "konec\n"


def test_switch_without_fall_through(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
PR KILA LIMIT = tri TECKA
KILA i TECKA
SERIE i = -jedna DO ctyri {
    COPAK (i) {
        DYZ -jedna: ZARVI("minus") TECKA
        DYZ LIMIT: ZARVI("limit") TECKA
        DYZ nula: ZARVI("nula") TECKA
                  ZARVI("dvakrat") TECKA
    }
}
"""
    assert run_source(source, capsys) == "minus\nnula\ndvakrat\nlimit\n"


def test_switch_default_and_single_evaluation(capsys: pytest.CaptureFixture[str]) -> None:
    # dalsi() counts its calls: evaluated again for every DYZ it would return 2 and match
    source = """
KILA volani = nula TECKA
CVIK KILA dalsi() {
    volani = volani + jedna TECKA
    VPAL volani TECKA
}
COPAK (dalsi()) {
    DYZ dva: ZARVI("dva") TECKA
    DYZ tri: ZARVI("tri") TECKA
    VOSTATNI: ZARVI("jinak", volani) TECKA
}
"""
    assert run_source(source, capsys) == "jinak 1\n"


def test_while_with_break_and_continue(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
KILA i = nula TECKA
DOKAVAD (i < deset) {
    i = i + jedna TECKA
    PAKLIZE (i % dva == nula) {
        JEDEM TECKA
    }
    PAKLIZE (i > sedm) {
        KASLU NA TO TECKA
    }
    ZARVI(i) TECKA
}
"""
    assert run_source(source, capsys) == "1\n3\n5\n7\n"


def test_for_computes_bounds_once_and_continues_with_step(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # changing `konec` in the body does not shorten the loop; JEDEM must still add the step
    source = """
KILA i, konec = sest TECKA
SERIE i = jedna DO konec PO dva {
    konec = nula TECKA
    PAKLIZE (i == tri) {
        JEDEM TECKA
    }
    ZARVI(i) TECKA
}
ZARVI(i) TECKA
"""
    assert run_source(source, capsys) == "1\n5\n7\n"


def test_for_bounds_are_computed_before_the_variable_changes(
    capsys: pytest.CaptureFixture[str],
) -> None:
    # the end bound is the old i (3), not the start value just stored into i
    source = """
KILA i = tri, pocet = nula TECKA
SERIE i = jedna DO i {
    pocet = pocet + jedna TECKA
}
ZARVI(pocet, i) TECKA
"""
    assert run_source(source, capsys) == "3 4\n"


def test_do_loops(capsys: pytest.CaptureFixture[str]) -> None:
    # JEDEM must go to the condition: in both loops it comes when the condition ends the loop,
    # a jump to the start of the body would print one more number
    source = """
KILA n = nula TECKA
MAKEJ {
    n = n + jedna TECKA
    PAKLIZE (n == tri) {
        JEDEM TECKA
    }
    ZARVI(n) TECKA
} AZ (n >= tri) TECKA
MAKEJ {
    ZARVI("jednou") TECKA
} DOKAVAD (NESMYSL) TECKA
MAKEJ {
    n = n + jedna TECKA
    PAKLIZE (n > sest) {
        KASLU NA TO TECKA
    }
} DOKAVAD (JO) TECKA
MAKEJ {
    n = n + jedna TECKA
    PAKLIZE (n == devet) {
        JEDEM TECKA
    }
    ZARVI(n) TECKA
} DOKAVAD (n < devet) TECKA
ZARVI(n) TECKA
"""
    assert run_source(source, capsys) == "1\n2\njednou\n8\n9\n"


def test_procedures_and_functions(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
KILA pocet = nula TECKA
CVIK zvys(KILA kolik) {
    pocet = pocet + kolik TECKA
}
CVIK KILA dvojnasobek(KILA x) {
    zvys(jedna) TECKA
    VPAL x * dva TECKA
}
CVIK KILA rozdil(KILA a, KILA b) {
    VPAL a - b TECKA
}
CVIK vypis(KILA x) {
    PAKLIZE (x < nula) {
        VPAL TECKA
    }
    ZARVI(x) TECKA
}
CVIK TAKJAK kladne(KILA x) {
    VPAL x > nula TECKA
}
zvys(pet) TECKA
dvojnasobek(tri) TECKA
ZARVI(pocet, dvojnasobek(dvojnasobek(dva))) TECKA
ZARVI(pocet, rozdil(deset, tri)) TECKA
vypis(-jedna) TECKA
vypis(dva) TECKA
ZARVI(kladne(dva), kladne(-dva)) TECKA
"""
    assert run_source(source, capsys) == "6 8\n8 7\n2\nJO NESMYSL\n"


def test_scopes_and_shadowing(capsys: pytest.CaptureFixture[str]) -> None:
    source = """
KILA x = jedna TECKA
CVIK KILA f(KILA n) {
    KILA x = n * deset TECKA
    PAKLIZE (n > nula) {
        KILA x = x + jedna TECKA
        ZARVI(x) TECKA
    }
    VPAL x TECKA
}
ZARVI(f(dva), x) TECKA
"""
    assert run_source(source, capsys) == "21\n20 1\n"


def test_discarded_results_do_not_fill_the_stack() -> None:
    # every call leaving one cell on the stack would overflow it long before the end
    source = """
KILA i TECKA
CVIK KILA f(KILA x) {
    VPAL x TECKA
}
SERIE i = jedna DO dvacet tisic {
    f(i) TECKA
}
"""
    Interpreter(compile_source(source)).run()


def test_read(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("3\n-10\n"))
    source = """
KILA a, b TECKA
SEZER(a) TECKA
SEZER(b) TECKA
ZARVI(a + b) TECKA
"""
    assert run_source(source, capsys) == "-7\n"


def test_runtime_error_points_to_source_line() -> None:
    error = run_error("KILA nic = nula TECKA\nZARVI(jedna / nic) TECKA")
    assert (error.code, error.line) == ("DIVISION_BY_ZERO", 3)


def test_endless_recursion_overflows_stack() -> None:
    source = """
CVIK KILA donekonecna(KILA n) {
    VPAL donekonecna(n + jedna) TECKA
}
ZARVI(donekonecna(nula)) TECKA
"""
    assert run_error(source).code == "STACK_OVERFLOW"
