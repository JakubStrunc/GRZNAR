"""Tests of the lexer: every token type, number words, strings and lexical errors."""

from pathlib import Path

import pytest

from grznar.analysis.lexer import tokenize
from grznar.analysis.tokens import Token, TokenType
from grznar.errors import GrznarError

EXAMPLES = sorted((Path(__file__).resolve().parent.parent / "examples").glob("*.grz"))


def single_token(source: str) -> Token:
    """Tokenize a source that holds exactly one token (plus EOF) and return it."""
    tokens = tokenize(source)
    assert len(tokens) == 2, tokens
    assert tokens[1].type == TokenType.EOF
    return tokens[0]


def lexical_error(source: str) -> GrznarError:
    with pytest.raises(GrznarError) as info:
        tokenize(source)
    return info.value


# --- every token type ---

TOKEN_CASES: list[tuple[str, TokenType]] = [
    ("objem", TokenType.IDENTIFIER),
    ("pet", TokenType.NUMBER),
    ('"ahoj"', TokenType.STRING),
    ("JDEM NA TO", TokenType.PROGRAM_START),
    ("HOTOVO VOLE", TokenType.PROGRAM_END),
    ("TECKA", TokenType.STATEMENT_END),
    ("PR", TokenType.CONSTANT),
    ("KILA", TokenType.INT_TYPE),
    ("TAKJAK", TokenType.BOOL_TYPE),
    ("KECY", TokenType.STRING_TYPE),
    ("CVIK", TokenType.FUNCTION),
    ("JO", TokenType.TRUE),
    ("NESMYSL", TokenType.FALSE),
    ("PAKLIZE", TokenType.IF),
    ("JINAC", TokenType.ELSE),
    ("COPAK", TokenType.SWITCH),
    ("DYZ", TokenType.CASE),
    ("VOSTATNI", TokenType.DEFAULT),
    ("DOKAVAD", TokenType.WHILE),
    ("SERIE", TokenType.FOR),
    ("DO", TokenType.FOR_TO),
    ("PO", TokenType.FOR_STEP),
    ("MAKEJ", TokenType.LOOP_DO),
    ("AZ", TokenType.LOOP_UNTIL),
    ("KASLU NA TO", TokenType.BREAK),
    ("JEDEM", TokenType.CONTINUE),
    ("VPAL", TokenType.RETURN),
    ("ZARVI", TokenType.PRINT),
    ("SEZER", TokenType.READ),
    ("A", TokenType.AND),
    ("NEBO", TokenType.OR),
    ("NE", TokenType.NOT),
    ("+", TokenType.PLUS),
    ("-", TokenType.MINUS),
    ("*", TokenType.STAR),
    ("/", TokenType.SLASH),
    ("%", TokenType.PERCENT),
    ("=", TokenType.ASSIGN),
    ("==", TokenType.EQUAL),
    ("!=", TokenType.NOT_EQUAL),
    ("<", TokenType.LESS),
    ("<=", TokenType.LESS_EQUAL),
    (">", TokenType.GREATER),
    (">=", TokenType.GREATER_EQUAL),
    ("(", TokenType.LEFT_PAREN),
    (")", TokenType.RIGHT_PAREN),
    ("{", TokenType.LEFT_BRACE),
    ("}", TokenType.RIGHT_BRACE),
    (",", TokenType.COMMA),
    (":", TokenType.COLON),
]


@pytest.mark.parametrize(("source", "token_type"), TOKEN_CASES, ids=[c[0] for c in TOKEN_CASES])
def test_single_token(source: str, token_type: TokenType) -> None:
    token = single_token(source)
    assert token.type == token_type
    assert (token.line, token.column) == (1, 1)


def test_cases_cover_every_token_type() -> None:
    covered = {token_type for _, token_type in TOKEN_CASES}
    assert covered == set(TokenType) - {TokenType.EOF}


def test_empty_input_gives_only_eof() -> None:
    assert [token.type for token in tokenize("")] == [TokenType.EOF]


def test_keywords_only_in_upper_case() -> None:
    assert single_token("kila").type == TokenType.IDENTIFIER
    assert single_token("Kila").type == TokenType.IDENTIFIER
    assert single_token("KILA").type == TokenType.INT_TYPE
    assert single_token("na").type == TokenType.IDENTIFIER
    # KURVA is no longer part of JDEM NA TO, so it is an ordinary identifier
    assert single_token("KURVA").type == TokenType.IDENTIFIER


def test_identifier_with_digits_and_underscore() -> None:
    assert single_token("x2").text == "x2"
    assert single_token("_pocet_serii").text == "_pocet_serii"
    # whole words are compared, so a keyword prefix does not split the identifier
    assert single_token("NESMYSLx").type == TokenType.IDENTIFIER


# --- multi-word keywords ---


def test_multi_word_keyword_is_one_token_across_whitespace() -> None:
    token = single_token("JDEM  NA\n\tTO")
    assert token.type == TokenType.PROGRAM_START
    assert token.text == "JDEM NA TO"
    assert (token.line, token.column) == (1, 1)


def test_jdem_and_jedem_are_different_words() -> None:
    types = [token.type for token in tokenize("JEDEM TECKA")]
    assert types == [TokenType.CONTINUE, TokenType.STATEMENT_END, TokenType.EOF]


def test_incomplete_multi_word_keyword() -> None:
    error = lexical_error("JDEM NA x")
    assert (error.code, error.line, error.column) == ("UNEXPECTED_TOKEN", 1, 9)
    assert error.params == {"expected": "JDEM NA TO", "found": "x"}


def test_filler_between_multi_word_keyword_parts_is_not_allowed() -> None:
    error = lexical_error("KASLU PROSTE NA TO")
    assert (error.code, error.line, error.column) == ("UNEXPECTED_TOKEN", 1, 7)
    assert error.params["found"] == "PROSTE"


def test_lone_part_of_multi_word_keyword() -> None:
    error = lexical_error("x = VOLE")
    assert (error.code, error.line, error.column) == ("UNEXPECTED_TOKEN", 1, 5)
    assert error.params == {"expected": "HOTOVO VOLE", "found": "VOLE"}


def test_multi_word_keyword_cut_by_end_of_file() -> None:
    error = lexical_error("x\nHOTOVO ")
    assert (error.code, error.line, error.column) == ("UNEXPECTED_END_OF_FILE", 2, 8)


# --- numbers ---

NUMBER_CASES: list[tuple[str, int]] = [
    ("nula", 0),
    ("jedna", 1),
    ("dvacet tri", 23),
    ("sto pet", 105),
    ("tri sta ctyricet dva", 342),
    ("tisic devet set devadesat devet", 1999),
    ("dvacet pet tisic", 25000),
    ("dve ste", 200),
    ("dva tisice", 2000),
    ("pet tisic", 5000),
    ("jedenact tisic sto", 11100),
    ("devet set devadesat devet tisic devet set devadesat devet", 999_999),
]


@pytest.mark.parametrize(("source", "value"), NUMBER_CASES, ids=[c[0] for c in NUMBER_CASES])
def test_number_words(source: str, value: int) -> None:
    token = single_token(source)
    assert token.type == TokenType.NUMBER
    assert token.value == value
    assert token.text == source


def test_number_words_across_lines_and_followed_by_keyword() -> None:
    tokens = tokenize("x = sto\n  pet TECKA")
    number = tokens[2]
    assert (number.type, number.value, number.text) == (TokenType.NUMBER, 105, "sto pet")
    assert (number.line, number.column) == (1, 5)
    assert tokens[3].type == TokenType.STATEMENT_END
    assert (tokens[3].line, tokens[3].column) == (2, 7)


def test_minus_is_a_separate_token() -> None:
    types = [token.type for token in tokenize("-sedm")]
    assert types == [TokenType.MINUS, TokenType.NUMBER, TokenType.EOF]


@pytest.mark.parametrize(
    "source",
    ["dvacet dvacet", "sto sto", "tri dvacet", "deset pet", "dva tisic", "pet tisice", "ste",
     "nula pet", "dva ste"],
)
def test_invalid_number(source: str) -> None:
    error = lexical_error(f"x = {source} TECKA")
    assert (error.code, error.line, error.column) == ("INVALID_NUMBER", 1, 5)
    assert error.params == {"text": source}


@pytest.mark.parametrize("source", ["tisic tisic", "sto tisic dva tisice"])
def test_number_too_large(source: str) -> None:
    error = lexical_error(f"\n  {source}")
    assert (error.code, error.line, error.column) == ("NUMBER_TOO_LARGE", 2, 3)
    assert error.params == {"text": source}


# --- strings ---


def test_string_value_without_quotes_and_with_escapes() -> None:
    token = single_token(r'"řekl \"makej\" a \\ dál"')
    assert token.type == TokenType.STRING
    assert token.value == 'řekl "makej" a \\ dál'
    assert token.text == r'"řekl \"makej\" a \\ dál"'


def test_unterminated_string_at_end_of_file() -> None:
    error = lexical_error('ZARVI("ahoj')
    assert (error.code, error.line, error.column) == ("UNTERMINATED_STRING", 1, 7)


def test_unterminated_string_at_end_of_line() -> None:
    error = lexical_error('x\n  "ahoj\n" TECKA')
    assert (error.code, error.line, error.column) == ("UNTERMINATED_STRING", 2, 3)


def test_unknown_escape_in_string() -> None:
    error = lexical_error(r'"a\nb"')
    assert (error.code, error.line, error.column) == ("UNKNOWN_CHARACTER", 1, 3)
    assert error.params == {"char": "\\"}


# --- skipping ---


def test_comments_and_filler_are_skipped() -> None:
    source = "// řádkový\nPROSTE ZARVI /* blokový\nkomentář */ x // konec"
    tokens = tokenize(source)
    assert [token.type for token in tokens] == [
        TokenType.PRINT,
        TokenType.IDENTIFIER,
        TokenType.EOF,
    ]
    assert (tokens[0].line, tokens[0].column) == (2, 8)
    assert (tokens[1].line, tokens[1].column) == (3, 13)


def test_unterminated_comment() -> None:
    error = lexical_error("x\n  /* bez konce")
    assert (error.code, error.line, error.column) == ("UNTERMINATED_COMMENT", 2, 3)


# --- operators and positions ---


def test_two_char_operators_before_one_char() -> None:
    types = [token.type for token in tokenize("a<=b==c < =")]
    assert types == [
        TokenType.IDENTIFIER,
        TokenType.LESS_EQUAL,
        TokenType.IDENTIFIER,
        TokenType.EQUAL,
        TokenType.IDENTIFIER,
        TokenType.LESS,
        TokenType.ASSIGN,
        TokenType.EOF,
    ]


@pytest.mark.parametrize(
    ("source", "char", "column"),
    [("x = 42", "4", 5), ("počet", "č", 3), ("a ! b", "!", 3), ("a ; b", ";", 3)],
)
def test_unknown_character(source: str, char: str, column: int) -> None:
    error = lexical_error(source)
    assert (error.code, error.line, error.column) == ("UNKNOWN_CHARACTER", 1, column)
    assert error.params == {"char": char}


def test_positions_and_eof() -> None:
    tokens = tokenize("KILA x = pet TECKA\n\nZARVI(x) TECKA\n")
    positions = [(token.type, token.line, token.column) for token in tokens]
    assert positions == [
        (TokenType.INT_TYPE, 1, 1),
        (TokenType.IDENTIFIER, 1, 6),
        (TokenType.ASSIGN, 1, 8),
        (TokenType.NUMBER, 1, 10),
        (TokenType.STATEMENT_END, 1, 14),
        (TokenType.PRINT, 3, 1),
        (TokenType.LEFT_PAREN, 3, 6),
        (TokenType.IDENTIFIER, 3, 7),
        (TokenType.RIGHT_PAREN, 3, 8),
        (TokenType.STATEMENT_END, 3, 10),
        (TokenType.EOF, 4, 1),
    ]


# --- examples ---


@pytest.mark.parametrize("source", EXAMPLES, ids=lambda source: source.stem)
def test_example_tokenizes(source: Path) -> None:
    tokens = tokenize(source.read_text(encoding="utf-8"))
    assert tokens[0].type == TokenType.PROGRAM_START
    assert tokens[-2].type == TokenType.PROGRAM_END
    assert tokens[-1].type == TokenType.EOF
