"""Token types and the Token data class of Grznar++.

Role: interface between the lexer and the parser (AGENTS.md, rule 1), see docs/architektura.md.
Produced by: analysis/lexer.py.
Consumed by: analysis/parser.py.
Responsible for:
    - the TokenType enum (identifiers, literals, keywords, operators, delimiters, EOF)
    - the Token data class with its position (line and column from 1)
Not responsible for:
    - recognizing tokens in the source text (lexer.py)
    - any logic, it holds data only
"""

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """Kind of token. Keywords are added according to docs/gramatika.ebnf."""

    # identifiers and literals
    IDENTIFIER = auto()
    NUMBER = auto()

    # keywords – add according to the grammar

    # operators
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    ASSIGN = auto()
    EQUAL = auto()
    NOT_EQUAL = auto()
    LESS = auto()
    LESS_EQUAL = auto()
    GREATER = auto()
    GREATER_EQUAL = auto()

    # delimiters
    LEFT_PAREN = auto()
    RIGHT_PAREN = auto()
    LEFT_BRACE = auto()
    RIGHT_BRACE = auto()
    SEMICOLON = auto()
    COMMA = auto()

    # end of input
    EOF = auto()


@dataclass(frozen=True)
class Token:
    """A single token with its position in the source file (lines and columns from 1)."""

    type: TokenType
    text: str
    line: int
    column: int
