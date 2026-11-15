"""
Lexical analyzer turning Grznar++ source text into a list of tokens.

Input: source text of a .grz file from cli.py.
Output: list of Token ending with TokenType.EOF, passed to parser.py.
Responsible for:
    - recognizing tokens and tracking line and column
    - mapping words to TokenType (tables in tokens.py and lexer_words.py),
      joining multi-word keywords
    - composing consecutive number words into one NUMBER token with its value
    - reading string literals (escapes \\" and \\\\)
    - skipping whitespace, comments and the filler word PROSTE
    - raising GrznarError on lexical errors (docs/chybove-hlasky.md, section 1)
Not responsible for:
    - deciding whether the tokens form a valid program (parser.py)
    - reserved words used as identifiers
"""

from grznar.analysis.lexer_words import (
    CONTINUATION_WORDS,
    DIGITS,
    FILLER_WORD,
    HUNDRED_FORMS,
    LETTERS,
    NUMBER_WORDS,
    TEENS,
    TENS,
    UNITS,
    WHITESPACE,
)
from grznar.analysis.tokens import (
    KEYWORDS,
    MULTI_WORD_KEYWORDS,
    ONE_CHAR_OPERATORS,
    TWO_CHAR_OPERATORS,
    Token,
    TokenType,
)
from grznar.errors import GrznarError


class Lexer:
    """hand-written lexer, reads the source character by character"""

    def __init__(self, source: str) -> None:
        self.source = source
        self.position = 0
        self.line = 1
        self.column = 1

    def tokenize(self) -> list[Token]:
        """return all tokens, the last one is EOF"""
        tokens: list[Token] = []
        while True:
            self._skip_whitespace_and_comments()
            if self._at_end():
                tokens.append(Token(TokenType.EOF, "", self.line, self.column))
                return tokens
            token = self._next_token()
            if token is not None:
                tokens.append(token)

    def _next_token(self) -> Token | None:
        """read one token, None for the filler word"""
        line, column = self.line, self.column
        char = self._current()
        if char in LETTERS:
            return self._word(line, column)
        if char == '"':
            return self._string(line, column)
        # two-character operators first (<= is not < and =)
        two_chars = self.source[self.position : self.position + 2]
        if two_chars in TWO_CHAR_OPERATORS:
            self._advance()
            self._advance()
            return Token(TWO_CHAR_OPERATORS[two_chars], two_chars, line, column)
        if char in ONE_CHAR_OPERATORS:
            self._advance()
            return Token(ONE_CHAR_OPERATORS[char], char, line, column)
        raise GrznarError("UNKNOWN_CHARACTER", line, column, char=char)

    # characters

    def _at_end(self) -> bool:
        return self.position >= len(self.source)

    def _current(self) -> str:
        """current character, "" at the end"""
        return self.source[self.position] if not self._at_end() else ""

    def _peek(self) -> str:
        """next character, "" at the end"""
        next_position = self.position + 1
        return self.source[next_position] if next_position < len(self.source) else ""

    def _advance(self) -> str:
        """consume one character, update line and column"""
        char = self.source[self.position]
        self.position += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _save(self) -> tuple[int, int, int]:
        """remember the position for _restore"""
        return self.position, self.line, self.column

    def _restore(self, state: tuple[int, int, int]) -> None:
        self.position, self.line, self.column = state

    # skipping

    def _skip_whitespace(self) -> None:
        while self._current() in WHITESPACE:
            self._advance()

    def _skip_whitespace_and_comments(self) -> None:
        while not self._at_end():
            char = self._current()
            if char in WHITESPACE:
                self._advance()
            elif char == "/" and self._peek() == "/":
                while not self._at_end() and self._current() != "\n":
                    self._advance()
            elif char == "/" and self._peek() == "*":
                line, column = self.line, self.column
                self._advance()
                self._advance()
                while not (self._current() == "*" and self._peek() == "/"):
                    if self._at_end():
                        raise GrznarError("UNTERMINATED_COMMENT", line, column)
                    self._advance()
                self._advance()
                self._advance()
            else:
                return

    # words: keywords, identifiers, numbers

    def _read_word(self) -> str:
        """read letters, digits and underscores"""
        start = self.position
        while self._current() in LETTERS or self._current() in DIGITS:
            self._advance()
        return self.source[start : self.position]

    def _word(self, line: int, column: int) -> Token | None:
        word = self._read_word()
        if word == FILLER_WORD:
            return None
        if word in NUMBER_WORDS:
            return self._number(word, line, column)
        if word in MULTI_WORD_KEYWORDS:
            return self._multi_word_keyword(word, line, column)
        if word in CONTINUATION_WORDS:
            expected = CONTINUATION_WORDS[word]
            raise GrznarError("UNEXPECTED_TOKEN", line, column, expected=expected, found=word)
        if word in KEYWORDS:
            return Token(KEYWORDS[word], word, line, column)
        return Token(TokenType.IDENTIFIER, word, line, column)

    def _multi_word_keyword(self, first: str, line: int, column: int) -> Token:
        """rest of a multi-word keyword, only whitespace between the words"""
        rest, token_type = MULTI_WORD_KEYWORDS[first]
        full_text = " ".join((first, *rest))
        for expected_word in rest:
            self._skip_whitespace()
            if self._at_end():
                raise GrznarError("UNEXPECTED_END_OF_FILE", self.line, self.column)
            found_line, found_column = self.line, self.column
            if self._current() in LETTERS:
                found = self._read_word()
            else:
                found = self._current()
            if found != expected_word:
                raise GrznarError(
                    "UNEXPECTED_TOKEN",
                    found_line,
                    found_column,
                    expected=full_text,
                    found=found,
                )
        return Token(token_type, full_text, line, column)

    def _number(self, first: str, line: int, column: int) -> Token:
        """join consecutive number words into one NUMBER"""
        words = [first]
        while True:
            state = self._save()
            self._skip_whitespace()
            if self._current() not in LETTERS:
                self._restore(state)
                break
            word = self._read_word()
            if word not in NUMBER_WORDS:
                # not a number word, read it again as the next token
                self._restore(state)
                break
            words.append(word)
        text = " ".join(words)
        value = self._number_value(words, line, column, text)
        return Token(TokenType.NUMBER, text, line, column, value)

    def _number_value(self, words: list[str], line: int, column: int, text: str) -> int:
        """value of number words: [0..999] [tisic | tisice] [0..999]"""
        # 1. nula only alone
        if words == ["nula"]:
            return 0

        # 2. first part 0..999 (number of thousands if tisic follows)
        first_part, position = self._below_thousand(words, 0)
        first_words = words[:position]

        # 3. thousands, the word form must match the first part
        if position < len(words) and words[position] in ("tisic", "tisice"):
            thousand_word = words[position]
            if thousand_word == "tisice":
                # dva / tri / ctyri tisice
                valid = first_words in (["dva"], ["tri"], ["ctyri"])
            elif first_words == []:
                # tisic alone is 1000
                valid = True
                first_part = 1
            else:
                # pet tisic, dvacet dva tisic, but not dva tisic
                valid = first_words not in (
                    ["jedna"], ["jeden"], ["jedno"], ["dva"], ["dve"], ["tri"], ["ctyri"]
                )
            if not valid:
                raise GrznarError("INVALID_NUMBER", line, column, text=text)
            second_part, position = self._below_thousand(words, position + 1)
            value = first_part * 1000 + second_part
        else:
            value = first_part

        # 4. no word left over, a second tisic would mean millions
        if position < len(words):
            if words[position] in ("tisic", "tisice"):
                raise GrznarError("NUMBER_TOO_LARGE", line, column, text=text)
            raise GrznarError("INVALID_NUMBER", line, column, text=text)
        return value

    def _below_thousand(self, words: list[str], position: int) -> tuple[int, int]:
        """read 0..999 from words[position:], return (value, next position)"""
        value = 0

        # hundreds: sto, dve ste, tri sta, pet set
        if position < len(words) and words[position] == "sto":
            value = 100
            position += 1
        elif position + 1 < len(words) and words[position + 1] in HUNDRED_FORMS:
            unit, form = words[position], words[position + 1]
            if unit in HUNDRED_FORMS[form]:
                value = UNITS[unit] * 100
                position += 2

        # below hundred: teen, tens with optional unit, or unit
        if position < len(words):
            word = words[position]
            if word in TEENS:
                value += TEENS[word]
                position += 1
            elif word in TENS:
                value += TENS[word]
                position += 1
                if position < len(words) and words[position] in UNITS:
                    value += UNITS[words[position]]
                    position += 1
            elif word in UNITS:
                value += UNITS[word]
                position += 1

        return value, position

    # strings

    def _string(self, line: int, column: int) -> Token:
        """read "..." with escapes \\" and \\\\, must end on the same line"""
        start = self.position
        self._advance()  # opening quote
        content: list[str] = []
        while True:
            char = self._current()
            if char in ("", "\n"):
                raise GrznarError("UNTERMINATED_STRING", line, column)
            if char == '"':
                self._advance()
                break
            if char == "\\":
                escaped = self._peek()
                if escaped in ("", "\n"):
                    raise GrznarError("UNTERMINATED_STRING", line, column)
                if escaped not in ('"', "\\"):
                    raise GrznarError("UNKNOWN_CHARACTER", self.line, self.column, char="\\")
                self._advance()  # backslash
            content.append(self._advance())
        text = self.source[start : self.position]
        return Token(TokenType.STRING, text, line, column, "".join(content))


def tokenize(source: str) -> list[Token]:
    """shortcut for Lexer(source).tokenize()"""
    return Lexer(source).tokenize()
