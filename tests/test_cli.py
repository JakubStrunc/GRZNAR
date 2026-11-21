"""Tests of cli.main(): error format, exit codes, file errors and the instruction listing."""

from pathlib import Path

import pytest

from grznar.cli import EXIT_COMPILE_ERROR, EXIT_OK, EXIT_RUNTIME_ERROR, format_instruction, main
from grznar.errors import message
from grznar.synthesis.instructions import Instruction, Op


def write_program(directory: Path, items: str, name: str = "program.grz") -> Path:
    """Write a program whose items start on line 2 (JDEM NA TO is line 1)."""
    path = directory / name
    path.write_text(f"JDEM NA TO\n{items}\nHOTOVO VOLE\n", encoding="utf-8")
    return path


def test_program_runs(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = write_program(tmp_path, "ZARVI(jedna + dva) TECKA")
    assert main([str(path)]) == EXIT_OK
    assert capsys.readouterr().out == "3\n"


def test_compile_error_has_line_and_column(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_program(tmp_path, "ZARVI(y) TECKA")
    assert main([str(path)]) == EXIT_COMPILE_ERROR
    text = message("UNDECLARED_IDENTIFIER", False, {"name": "y"})
    assert capsys.readouterr().err == f"chyba UNDECLARED_IDENTIFIER, řádek 2, sloupec 7: {text}\n"


def test_polite_messages(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = write_program(tmp_path, "KILA x TECKA\nKILA x TECKA")
    assert main([str(path), "--slusne"]) == EXIT_COMPILE_ERROR
    text = message("DUPLICATE_DECLARATION", True, {"name": "x"})
    assert capsys.readouterr().err == f"chyba DUPLICATE_DECLARATION, řádek 3, sloupec 6: {text}\n"


def test_runtime_error_has_only_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = write_program(tmp_path, "KILA nic = nula TECKA\nZARVI(jedna / nic) TECKA")
    assert main([str(path)]) == EXIT_RUNTIME_ERROR
    text = message("DIVISION_BY_ZERO", False)
    assert capsys.readouterr().err == f"chyba DIVISION_BY_ZERO, řádek 3: {text}\n"


def test_too_deep_nesting_is_an_error_not_a_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_program(tmp_path, "ZARVI(" + "(" * 500 + "jedna" + ")" * 500 + ") TECKA")
    assert main([str(path)]) == EXIT_COMPILE_ERROR
    text = message("NESTING_TOO_DEEP", False)
    assert capsys.readouterr().err == f"chyba NESTING_TOO_DEEP: {text}\n"


def test_missing_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "nic.grz"
    assert main([str(path)]) == EXIT_COMPILE_ERROR
    text = message("FILE_NOT_FOUND", False, {"path": path})
    assert capsys.readouterr().err == f"chyba FILE_NOT_FOUND: {text}\n"


def test_wrong_extension(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = write_program(tmp_path, "ZARVI(jedna) TECKA", name="program.txt")
    assert main([str(path)]) == EXIT_COMPILE_ERROR
    assert capsys.readouterr().err.startswith("chyba WRONG_FILE_EXTENSION: ")


@pytest.mark.parametrize("kind", ["directory", "not utf-8"])
def test_unreadable_file(tmp_path: Path, capsys: pytest.CaptureFixture[str], kind: str) -> None:
    path = tmp_path / "program.grz"
    if kind == "directory":
        path.mkdir()
    else:
        path.write_bytes(b"JDEM NA TO\nZARVI(\"\xff\") TECKA\nHOTOVO VOLE\n")
    assert main([str(path)]) == EXIT_COMPILE_ERROR
    assert capsys.readouterr().err.startswith("chyba FILE_NOT_READABLE: ")


def test_byte_order_mark_is_skipped(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "program.grz"
    path.write_bytes("﻿JDEM NA TO\nZARVI(jedna) TECKA\nHOTOVO VOLE\n".encode())
    assert main([str(path)]) == EXIT_OK
    assert capsys.readouterr().out == "1\n"


def test_instruction_listing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = write_program(tmp_path, "ZARVI(jedna + dva) TECKA")
    # without optimization, otherwise jedna + dva is folded into LIT 3 and there is no OPR
    assert main([str(path), "--vypis-instrukce", "--bez-optimalizace"]) == EXIT_OK
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "   0  INT 0 3       ř. 1"
    assert lines[3] == "   3  OPR 0 2       ř. 2    ADD"
    assert lines[-1] == "3"  # the program output follows the listing


def test_long_instruction_keeps_a_gap() -> None:
    instruction = Instruction(Op.LIT, 0, -999_999, line=3)
    assert format_instruction(1, instruction) == "   1  LIT 0 -999999  ř. 3"


@pytest.mark.parametrize("argv", [[], ["program.grz", "--slusnee"], ["a.grz", "b.grz"]])
def test_wrong_arguments(argv: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    assert main(argv) == EXIT_COMPILE_ERROR
    err = capsys.readouterr().err
    assert err.startswith(f"chyba WRONG_ARGUMENTS: {message('WRONG_ARGUMENTS', False)}\n")
    assert "použití: grznar" in err


def test_wrong_arguments_polite(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--slusne"]) == EXIT_COMPILE_ERROR
    assert message("WRONG_ARGUMENTS", True) in capsys.readouterr().err


def test_help_is_czech(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as caught:
        main(["--help"])
    assert caught.value.code == 0
    out = capsys.readouterr().out
    assert out.startswith("použití: grznar")
    for english in ("usage", "options", "positional", "show this help"):
        assert english not in out
