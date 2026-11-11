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

from grznar.analysis.ast_nodes import (
    Assignment,
    Block,
    Boolean,
    BreakStatement,
    Call,
    CallStatement,
    ConstantDeclaration,
    ContinueStatement,
    DataType,
    DoStatement,
    ForStatement,
    FunctionDeclaration,
    IfStatement,
    Node,
    Number,
    ParallelAssignment,
    Parameter,
    PrintStatement,
    Program,
    ReadStatement,
    ReturnStatement,
    SwitchCase,
    SwitchStatement,
    VariableDeclaration,
    VariableInit,
    WhileStatement,
)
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

    def _peek(self) -> Token:
        """Return the token after the current one (the grammar needs two tokens of lookahead)."""
        raise NotImplementedError

    def _expect(self, token_type: TokenType) -> Token:
        """Check the current token's type, advance and return it; otherwise GrznarError."""
        raise NotImplementedError

    # --- program and declarations ---

    def _program(self) -> Program:
        raise NotImplementedError

    def _item(self) -> Node:
        raise NotImplementedError

    def _type(self) -> DataType:
        raise NotImplementedError

    def _constant_decl(self) -> ConstantDeclaration:
        raise NotImplementedError

    def _constant_value(self) -> Number | Boolean:
        raise NotImplementedError

    def _variable_decl(self) -> VariableDeclaration:
        raise NotImplementedError

    def _variable_init(self) -> VariableInit:
        raise NotImplementedError

    def _function_decl(self) -> FunctionDeclaration:
        raise NotImplementedError

    def _parameter(self) -> Parameter:
        raise NotImplementedError

    def _block(self) -> Block:
        raise NotImplementedError

    def _block_item(self) -> Node:
        raise NotImplementedError

    # --- statements ---

    def _statement(self) -> Node:
        raise NotImplementedError

    def _assignment(self) -> Assignment:
        raise NotImplementedError

    def _call_statement(self) -> CallStatement:
        raise NotImplementedError

    def _parallel_assignment(self) -> ParallelAssignment:
        raise NotImplementedError

    def _if_statement(self) -> IfStatement:
        raise NotImplementedError

    def _switch_statement(self) -> SwitchStatement:
        raise NotImplementedError

    def _switch_case(self) -> SwitchCase:
        raise NotImplementedError

    def _case_label(self) -> Node:
        raise NotImplementedError

    def _switch_default(self) -> list[Node]:
        raise NotImplementedError

    def _while_statement(self) -> WhileStatement:
        raise NotImplementedError

    def _for_statement(self) -> ForStatement:
        raise NotImplementedError

    def _do_statement(self) -> DoStatement:
        raise NotImplementedError

    def _break_statement(self) -> BreakStatement:
        raise NotImplementedError

    def _continue_statement(self) -> ContinueStatement:
        raise NotImplementedError

    def _return_statement(self) -> ReturnStatement:
        raise NotImplementedError

    def _print_statement(self) -> PrintStatement:
        raise NotImplementedError

    def _print_item(self) -> Node:
        raise NotImplementedError

    def _read_statement(self) -> ReadStatement:
        raise NotImplementedError

    # --- expressions, from the lowest priority to the highest ---

    def _expression(self) -> Node:
        raise NotImplementedError

    def _ternary(self) -> Node:
        raise NotImplementedError

    def _or_expression(self) -> Node:
        raise NotImplementedError

    def _and_expression(self) -> Node:
        raise NotImplementedError

    def _not_expression(self) -> Node:
        raise NotImplementedError

    def _comparison(self) -> Node:
        raise NotImplementedError

    def _additive(self) -> Node:
        raise NotImplementedError

    def _term(self) -> Node:
        raise NotImplementedError

    def _unary(self) -> Node:
        raise NotImplementedError

    def _primary(self) -> Node:
        raise NotImplementedError

    def _call(self) -> Call:
        raise NotImplementedError
