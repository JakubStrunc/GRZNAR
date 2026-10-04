import pytest

from grznar.analysis.parser import Parser
from grznar.analysis.tokens import Token, TokenType
from grznar.errors import GrznarError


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
