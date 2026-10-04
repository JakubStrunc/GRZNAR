"""Lexical analyzer turning Grznar++ source text into a list of tokens.

Role: analysis phase 1 (lexer), see docs/architektura.md.
Input: source text of a .grz file from cli.py.
Output: list of Token ending with TokenType.EOF, passed to parser.py.
Responsible for:
    - recognizing tokens and tracking line and column
    - skipping whitespace and comments
    - raising GrznarError on an unknown character
Not responsible for:
    - deciding whether the tokens form a valid program (parser.py)
"""

from grznar.analysis.tokens import Token


class Lexer:
    """Hand-written lexer, walks the source character by character and tracks line and column."""

    def __init__(self, source: str) -> None:
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1

    def tokenize(self) -> list[Token]:
        """Return all tokens of the source, the last one is always TokenType.EOF.

        Raises GrznarError on an unknown character.
        """
        raise NotImplementedError

    def _next_token(self) -> Token:
        """Skip whitespace and comments and read one token."""
        raise NotImplementedError


def tokenize(source: str) -> list[Token]:
    """Shortcut for Lexer(source).tokenize()."""
    return Lexer(source).tokenize()
