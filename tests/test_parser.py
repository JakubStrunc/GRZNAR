from pathlib import Path

import pytest

from fixtures.ast_examples import AST_EXAMPLES
from grznar.analysis.lexer import tokenize
from grznar.analysis.parser import Parser
from grznar.analysis.semantics import analyze
from grznar.analysis.tokens import Token, TokenType
from grznar.errors import GrznarError

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def test_nonsense_input_raises_grznar_error() -> None:
    tokens = [
        Token(TokenType.RIGHT_PAREN, ")", 1, 1),
        Token(TokenType.EOF, "", 1, 2),
    ]
    try:
        with pytest.raises(GrznarError):
            Parser(tokens).parse()
    except NotImplementedError:
        pytest.skip("parser not implemented yet")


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
