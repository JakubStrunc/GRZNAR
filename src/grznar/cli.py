"""Command line interface running the whole compiler pipeline.

Role: glue between all phases, see docs/architektura.md (Přehled).
Input: command line arguments and the .grz source file.
Output: program output on stdout, errors on stderr, exit code (0 OK, 1 GrznarError).
Responsible for:
    - Czech switches and help (--slusne, --vypis-instrukce, --bez-optimalizace)
    - running lexer -> parser -> semantics -> optimizer -> generator -> interpreter
    - switching stdout and stderr to UTF-8
    - catching GrznarError and printing `file:line:column: message`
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
from grznar.synthesis.optimizer import optimize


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
    source = args.source.read_text(encoding="utf-8")
    try:
        tokens = tokenize(source)
        program = Parser(tokens).parse()
        analyze(program)
        if not args.no_optimization:
            program = optimize(program)
        instructions = generate(program)
        if args.print_instructions:
            for index, instruction in enumerate(instructions):
                print(f"{index:4} {instruction}")
        Interpreter(instructions).run()
    except GrznarError as error:
        text = message(error.code, args.polite, error.params)
        print(f"{args.source}:{error.line}:{error.column}: {text}", file=sys.stderr)
        return 1
    return 0
