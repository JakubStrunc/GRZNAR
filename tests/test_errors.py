"""Tests of the error message sets."""

from grznar.errors import message


def test_message_fills_parameters() -> None:
    text = message("UNDECLARED_IDENTIFIER", polite=True, params={"name": "x"})
    assert text.startswith("`x`? Tohle nikdo nezná.")


def test_message_keeps_literal_brace() -> None:
    # str.format would fail on the literal `}` in this message
    assert message("MISSING_CLOSING_BRACE", polite=False).startswith("Chybí `}`.")
