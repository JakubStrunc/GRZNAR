"""

Word and character tables used by the lexer

"""

import string

from grznar.analysis.tokens import TokenType

LETTERS = set(string.ascii_letters + "_")
DIGITS = set(string.digits)
WHITESPACE = set(" \t\r\n")

FILLER_WORD = "PROSTE"

# single-word keywords
KEYWORDS: dict[str, TokenType] = {
    "TECKA": TokenType.STATEMENT_END,
    "PR": TokenType.CONSTANT,
    "KILA": TokenType.INT_TYPE,
    "TAKJAK": TokenType.BOOL_TYPE,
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

# words that may appear only inside a multi-word keyword
CONTINUATION_WORDS: dict[str, str] = {
    "NA": "JDEM NA TO",
    "TO": "JDEM NA TO",
    "VOLE": "HOTOVO VOLE",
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

# number words
UNITS: dict[str, int] = {
    "jedna": 1, "jeden": 1, "jedno": 1, "dva": 2, "dve": 2, "tri": 3, "ctyri": 4,
    "pet": 5, "sest": 6, "sedm": 7, "osm": 8, "devet": 9,
}
TEENS: dict[str, int] = {
    "deset": 10, "jedenact": 11, "dvanact": 12, "trinact": 13, "ctrnact": 14,
    "patnact": 15, "sestnact": 16, "sedmnact": 17, "osmnact": 18, "devatenact": 19,
}
TENS: dict[str, int] = {
    "dvacet": 20, "tricet": 30, "ctyricet": 40, "padesat": 50,
    "sedesat": 60, "sedmdesat": 70, "osmdesat": 80, "devadesat": 90,
}
# hundreds written as two words
HUNDRED_FORMS: dict[str, set[str]] = {
    "ste": {"dve"},
    "sta": {"tri", "ctyri"},
    "set": {"pet", "sest", "sedm", "osm", "devet"},
}
NUMBER_WORDS = (
    {"nula", "sto", "tisic", "tisice"} | set(UNITS) | set(TEENS) | set(TENS) | set(HUNDRED_FORMS)
)
