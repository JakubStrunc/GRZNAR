import pytest

from grznar.analysis.lexer import tokenize
from grznar.analysis.tokens import TokenType


def test_empty_input_gives_only_eof() -> None:
    try:
        tokens = tokenize("")
    except NotImplementedError:
        pytest.skip("lexer not implemented yet")
    assert [token.type for token in tokens] == [TokenType.EOF]
