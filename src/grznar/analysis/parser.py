"""Hand-written recursive descent parser building the AST from tokens.

Role: analysis phase 2 (parser), see docs/architektura.md.
Input: list of Token from lexer.py.
Output: Program (AST root) passed to semantics.py.
Responsible for:
    - one method per rule in docs/gramatika.ebnf (`block` -> `_block`)
    - building nodes from ast_nodes.py with their source positions
    - raising GrznarError on a syntax error
Not responsible for:
    - checking declarations, scopes and types (semantics.py)
    - parser generators or parsing libraries (forbidden, AGENTS.md, rule 2)
"""

from grznar.analysis.ast_nodes import Block, Node, Program
from grznar.analysis.tokens import Token, TokenType


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    def parse(self) -> Program:
        """Parse the whole input. Raises GrznarError on a syntax error."""
        raise NotImplementedError

    # --- helpers ---

    def _current(self) -> Token:
        """Return the token at the current position without advancing."""
        raise NotImplementedError

    def _expect(self, token_type: TokenType) -> Token:
        """Check the current token's type, advance and return it; otherwise GrznarError."""
        raise NotImplementedError

    # --- grammar rules ---

    def _program(self) -> Program:
        raise NotImplementedError

    def _block(self) -> Block:
        raise NotImplementedError

    def _statement(self) -> Node:
        raise NotImplementedError

    def _expression(self) -> Node:
        raise NotImplementedError

    def _term(self) -> Node:
        raise NotImplementedError

    def _factor(self) -> Node:
        raise NotImplementedError
