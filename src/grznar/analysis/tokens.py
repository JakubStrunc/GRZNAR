"""Token types and the Token data class of Grznar++.

Role: interface between the lexer and the parser (AGENTS.md, rule 1), see docs/architektura.md.
Produced by: analysis/lexer.py.
Consumed by: analysis/parser.py.
Responsible for:
    - the TokenType enum (identifiers, literals, keywords, operators, delimiters, EOF)
    - the Token data class with its position (line and column from 1) and literal value
    - tables of keywords and operators (source word -> TokenType) used by the lexer,
      and TOKEN_WORDS (TokenType -> source word) for parser error messages
Not responsible for:
    - recognizing tokens in the source text (lexer.py)
    - number words and character sets (lexer_words.py)
    - any logic, it holds data only
"""

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """Kind of token. Keywords follow docs/klicova-slova.md, the comment shows the source word.

    Multi-word keywords (JDEM NA TO, HOTOVO VOLE, KASLU NA TO) are a single token.
    The filler word PROSTE and comments never become tokens.
    """

    # identifiers and literals
    IDENTIFIER = auto()
    NUMBER = auto()  # number words, value in Token.value (int)
    STRING = auto()  # "..." literal of KECY, content in Token.value (str)

    # program structure
    PROGRAM_START = auto()  # JDEM NA TO
    PROGRAM_END = auto()  # HOTOVO VOLE
    STATEMENT_END = auto()  # TECKA

    # declarations and types
    CONSTANT = auto()  # PR
    INT_TYPE = auto()  # KILA
    BOOL_TYPE = auto()  # TAKJAK
    STRING_TYPE = auto()  # KECY
    FUNCTION = auto()  # CVIK

    # boolean literals
    TRUE = auto()  # JO
    FALSE = auto()  # NESMYSL

    # statements
    IF = auto()  # PAKLIZE (also the ternary operator)
    ELSE = auto()  # JINAC
    SWITCH = auto()  # COPAK
    CASE = auto()  # DYZ
    DEFAULT = auto()  # VOSTATNI
    WHILE = auto()  # DOKAVAD (while, and the condition of do-while)
    FOR = auto()  # SERIE
    FOR_TO = auto()  # DO (SERIE i = a DO b)
    FOR_STEP = auto()  # PO
    LOOP_DO = auto()  # MAKEJ
    LOOP_UNTIL = auto()  # AZ
    BREAK = auto()  # KASLU NA TO
    CONTINUE = auto()  # JEDEM
    RETURN = auto()  # VPAL
    PRINT = auto()  # ZARVI
    READ = auto()  # SEZER

    # logical operators
    AND = auto()  # A
    OR = auto()  # NEBO
    NOT = auto()  # NE

    # operators
    PLUS = auto()  # +
    MINUS = auto()  # -
    STAR = auto()  # *
    SLASH = auto()  # /
    PERCENT = auto()  # %
    ASSIGN = auto()  # =
    EQUAL = auto()  # ==
    NOT_EQUAL = auto()  # !=
    LESS = auto()  # <
    LESS_EQUAL = auto()  # <=
    GREATER = auto()  # >
    GREATER_EQUAL = auto()  # >=

    # delimiters
    LEFT_PAREN = auto()  # (
    RIGHT_PAREN = auto()  # )
    LEFT_BRACE = auto()  # {
    RIGHT_BRACE = auto()  # }
    COMMA = auto()  # ,
    COLON = auto()  # :

    # end of input
    EOF = auto()


@dataclass(frozen=True)
class Token:
    """A single token with its position in the source file (lines and columns from 1).

    `text` is the source text of the token (for a NUMBER all its words, e.g. "sto pet").
    `value` is the computed value: int for NUMBER, str without quotes and escapes for STRING,
    None for other tokens.
    """

    type: TokenType
    text: str
    line: int
    column: int
    value: int | str | None = None


# single-word keywords
KEYWORDS: dict[str, TokenType] = {
    "TECKA": TokenType.STATEMENT_END,
    "PR": TokenType.CONSTANT,
    "KILA": TokenType.INT_TYPE,
    "TAKJAK": TokenType.BOOL_TYPE,
    "KECY": TokenType.STRING_TYPE,
    "CVIK": TokenType.FUNCTION,
    "JO": TokenType.TRUE,
    "NESMYSL": TokenType.FALSE,
    "PAKLIZE": TokenType.IF,
    "JINAC": TokenType.ELSE,
    "COPAK": TokenType.SWITCH,
    "DYZ": TokenType.CASE,
    "VOSTATNI": TokenType.DEFAULT,
    "DOKAVAD": TokenType.WHILE,
    "SERIE": TokenType.FOR,
    "DO": TokenType.FOR_TO,
    "PO": TokenType.FOR_STEP,
    "MAKEJ": TokenType.LOOP_DO,
    "AZ": TokenType.LOOP_UNTIL,
    "JEDEM": TokenType.CONTINUE,
    "VPAL": TokenType.RETURN,
    "ZARVI": TokenType.PRINT,
    "SEZER": TokenType.READ,
    "A": TokenType.AND,
    "NEBO": TokenType.OR,
    "NE": TokenType.NOT,
}

# multi-word keywords (first word -> the remaining words, token type)
MULTI_WORD_KEYWORDS: dict[str, tuple[tuple[str, ...], TokenType]] = {
    "JDEM": (("NA", "TO"), TokenType.PROGRAM_START),
    "HOTOVO": (("VOLE",), TokenType.PROGRAM_END),
    "KASLU": (("NA", "TO"), TokenType.BREAK),
}

TWO_CHAR_OPERATORS: dict[str, TokenType] = {
    "==": TokenType.EQUAL,
    "!=": TokenType.NOT_EQUAL,
    "<=": TokenType.LESS_EQUAL,
    ">=": TokenType.GREATER_EQUAL,
}

ONE_CHAR_OPERATORS: dict[str, TokenType] = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "%": TokenType.PERCENT,
    "=": TokenType.ASSIGN,
    "<": TokenType.LESS,
    ">": TokenType.GREATER,
    "(": TokenType.LEFT_PAREN,
    ")": TokenType.RIGHT_PAREN,
    "{": TokenType.LEFT_BRACE,
    "}": TokenType.RIGHT_BRACE,
    ",": TokenType.COMMA,
    ":": TokenType.COLON,
}

# source word of each token type, used in parser error messages
TOKEN_WORDS: dict[TokenType, str] = (
    {token_type: word for word, token_type in KEYWORDS.items()}
    | {
        token_type: " ".join((first, *rest))
        for first, (rest, token_type) in MULTI_WORD_KEYWORDS.items()
    }
    | {token_type: text for text, token_type in TWO_CHAR_OPERATORS.items()}
    | {token_type: text for text, token_type in ONE_CHAR_OPERATORS.items()}
    | {
        TokenType.IDENTIFIER: "identifikátor",
        TokenType.NUMBER: "číslo",
        TokenType.STRING: "řetězec",
        TokenType.EOF: "konec souboru",
    }
)
