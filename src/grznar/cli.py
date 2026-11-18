"""Command line interface running the whole compiler pipeline.

Role: glue between all phases, see docs/architektura.md (Přehled).
Input: command line arguments and the .grz source file.
Output: program output on stdout, errors on stderr, exit code (EXIT_OK, EXIT_COMPILE_ERROR,
    EXIT_RUNTIME_ERROR).
Responsible for:
    - Czech switches and help (--slusne, --vypis-instrukce, --bez-optimalizace)
    - reading the source file (utf-8-sig) and reporting file errors as GrznarError
    - running lexer -> parser -> semantics -> optimizer -> generator -> interpreter
    - switching stdout and stderr to UTF-8
    - printing errors as `chyba <KÓD>, řádek <ř>, sloupec <s>: <hláška>` (docs/chybove-hlasky.md)
    - the readable instruction listing for --vypis-instrukce
Not responsible for:
    - any translation logic (analysis/, synthesis/, interpreter.py)
    - message texts (errors.py)
"""

import argparse
import sys
from pathlib import Path

from grznar.analysis.lexer import tokenize
from grznar.analysis.parser import Parser
from grznar.analysis.semantics import analyze
from grznar.errors import GrznarError, message
from grznar.interpreter import Interpreter
from grznar.synthesis.generator import generate
from grznar.synthesis.instructions import Instruction, Op, OprCode
from grznar.synthesis.optimizer import optimize

EXIT_OK = 0
EXIT_COMPILE_ERROR = 1  # also file errors, the program did not start
EXIT_RUNTIME_ERROR = 2
SOURCE_SUFFIX = ".grz"


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="grznar", description="Překladač jazyka Grznar++ do PL/0."
    )
    parser.add_argument("source", metavar="soubor", type=Path, help="zdrojový soubor .grz")
    parser.add_argument(
        "--slusne", dest="polite", action="store_true", help="slušné chybové hlášky"
    )
    parser.add_argument(
        "--vypis-instrukce",
        dest="print_instructions",
        action="store_true",
        help="před spuštěním vypíše instrukce PL/0",
    )
    parser.add_argument(
        "--bez-optimalizace",
        dest="no_optimization",
        action="store_true",
        help="vynechá optimalizaci AST",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    # Czech messages must print correctly on any OS console (Windows defaults to cp1250/cp852)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    args = build_argument_parser().parse_args(argv)
    try:
        source = read_source(args.source)
        instructions = compile_source(source, optimized=not args.no_optimization)
    except GrznarError as error:
        print(format_error(error, args.polite), file=sys.stderr)
        return EXIT_COMPILE_ERROR
    if args.print_instructions:
        for index, instruction in enumerate(instructions):
            print(format_instruction(index, instruction))
    try:
        Interpreter(instructions).run()
    except GrznarError as error:
        print(format_error(error, args.polite), file=sys.stderr)
        return EXIT_RUNTIME_ERROR
    return EXIT_OK


def read_source(path: Path) -> str:
    """Read the source file; utf-8-sig skips the BOM that Windows Notepad writes."""
    if path.suffix.lower() != SOURCE_SUFFIX:
        raise GrznarError("WRONG_FILE_EXTENSION", 0, 0)
    if not path.exists():
        raise GrznarError("FILE_NOT_FOUND", 0, 0, path=path)
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        # a directory, missing permissions, or a file that is not UTF-8
        raise GrznarError("FILE_NOT_READABLE", 0, 0, path=path) from None


def compile_source(source: str, optimized: bool) -> list[Instruction]:
    """Run all phases before the interpreter, GrznarError on a compile error."""
    program = Parser(tokenize(source)).parse()
    analyze(program)
    if optimized:
        program = optimize(program)
    return generate(program)


def format_error(error: GrznarError, polite: bool) -> str:
    """`chyba KÓD, řádek ř, sloupec s: hláška`; a missing position (0) is left out.

    Runtime errors know only the line, file errors have no position at all.
    """
    position = ""
    if error.line > 0:
        position += f", řádek {error.line}"
    if error.column > 0:
        position += f", sloupec {error.column}"
    return f"chyba {error.code}{position}: {message(error.code, polite, error.params)}"


def format_instruction(index: int, instruction: Instruction) -> str:
    """One line of --vypis-instrukce: index, instruction, source line and the OPR name.

    e.g. `   5  OPR 0 13     ř. 7   LE`
    """
    text = f"{index:4}  {str(instruction):<13}ř. {instruction.line:<4}"
    if instruction.op == Op.OPR:
        text += OprCode(instruction.address).name
    return text.rstrip()
