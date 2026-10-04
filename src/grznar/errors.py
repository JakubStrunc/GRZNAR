"""Compiler error class and user-facing error messages.

Role: error reporting shared by all phases, see docs/architektura.md (Chyby).
Input: error codes raised as GrznarError by any phase.
Output: Czech message text for cli.py through message().
Responsible for:
    - GrznarError(code, line, column)
    - MESSAGES_RUDE and MESSAGES_POLITE with the same keys (checked by an assert)
    - choosing the message set (polite with --slusne)
Not responsible for:
    - catching and printing errors (cli.py)
    - internal compiler errors, which are not GrznarError and stay in English
"""


class GrznarError(Exception):
    """Error in the compiled program. `code` is a key into the message dicts."""

    def __init__(self, code: str, line: int, column: int) -> None:
        super().__init__(code)
        self.code = code
        self.line = line
        self.column = column


MESSAGES_RUDE: dict[str, str] = {
    "UNKNOWN_CHARACTER": "Co je tohle za znak, vole?",
    "UNEXPECTED_TOKEN": "Tady jsi něco posral, čekal jsem něco jinýho.",
    "UNDECLARED_VARIABLE": "Tuhle proměnnou jsi nikdy nedeklaroval, vole.",
    "DIVISION_BY_ZERO": "Nulou dělit nebudu, nejsem debil.",
}

MESSAGES_POLITE: dict[str, str] = {
    "UNKNOWN_CHARACTER": "Neznámý znak ve zdrojovém kódu.",
    "UNEXPECTED_TOKEN": "Neočekávaný token.",
    "UNDECLARED_VARIABLE": "Použití nedeklarované proměnné.",
    "DIVISION_BY_ZERO": "Dělení nulou.",
}

assert MESSAGES_RUDE.keys() == MESSAGES_POLITE.keys(), "both message sets must have the same keys"


def message(code: str, polite: bool) -> str:
    """Return the message for an error code from the chosen set."""
    return (MESSAGES_POLITE if polite else MESSAGES_RUDE)[code]
