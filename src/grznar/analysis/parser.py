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
    BinaryOperation,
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
    String,
    SwitchCase,
    SwitchStatement,
    Ternary,
    UnaryOperation,
    Variable,
    VariableDeclaration,
    VariableInit,
    WhileStatement,
)
from grznar.analysis.tokens import (
    KEYWORDS,
    MULTI_WORD_KEYWORDS,
    TOKEN_WORDS,
    Token,
    TokenType,
)
from grznar.errors import GrznarError

# tokens reported as RESERVED_WORD_AS_IDENTIFIER when a name is expected
RESERVED_TYPES = (
    set(KEYWORDS.values())
    | {token_type for _, token_type in MULTI_WORD_KEYWORDS.values()}
    | {TokenType.NUMBER}
)

COMPARISON_TYPES = (
    TokenType.EQUAL,
    TokenType.NOT_EQUAL,
    TokenType.LESS,
    TokenType.LESS_EQUAL,
    TokenType.GREATER,
    TokenType.GREATER_EQUAL,
)

TYPE_TOKENS = (TokenType.INT_TYPE, TokenType.BOOL_TYPE, TokenType.STRING_TYPE)


def number_value(token: Token) -> int:
    """value of a NUMBER token"""
    assert isinstance(token.value, int), "NUMBER token without an int value"
    return token.value


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.position = 0

    def parse(self) -> Program:
        """parse the whole input, GrznarError on a syntax error"""
        return self._program()

    # --- helpers ---

    def _current(self) -> Token:
        """token at the current position"""
        return self.tokens[self.position]

    def _peek(self) -> Token:
        """token after the current one, EOF stays EOF"""
        return self.tokens[min(self.position + 1, len(self.tokens) - 1)]

    def _advance(self) -> Token:
        """return the current token and move past it"""
        token = self._current()
        self.position += 1
        return token

    def _after_previous(self) -> tuple[int, int]:
        """line and column just after the last consumed token, where a missing token belongs"""
        # ponytail: a multi-word token split over lines is measured by its text joined with
        # single spaces, so the column is only approximate there; store the end in Token if needed
        previous = self.tokens[self.position - 1]
        return previous.line, previous.column + len(previous.text)

    def _expect(self, token_type: TokenType) -> Token:
        """consume a token of the given type, otherwise GrznarError"""
        token = self._current()
        if token.type == token_type:
            return self._advance()
        # a missing TECKA, ) or } is reported right after the token it should follow,
        # not at the next token, which may be lines below
        match token_type:
            case TokenType.STATEMENT_END:
                raise GrznarError("MISSING_TECKA", *self._after_previous())
            case TokenType.RIGHT_PAREN:
                raise GrznarError("MISSING_CLOSING_PAREN", *self._after_previous())
            case TokenType.RIGHT_BRACE:
                raise GrznarError("MISSING_CLOSING_BRACE", *self._after_previous())
            case TokenType.IDENTIFIER if token.type in RESERVED_TYPES:
                raise GrznarError(
                    "RESERVED_WORD_AS_IDENTIFIER", token.line, token.column, name=token.text
                )
        raise self._unexpected(TOKEN_WORDS[token_type])

    def _unexpected(self, expected: str) -> GrznarError:
        """error for the current token when `expected` was wanted"""
        token = self._current()
        if token.type == TokenType.EOF:
            return GrznarError("UNEXPECTED_END_OF_FILE", token.line, token.column)
        return GrznarError(
            "UNEXPECTED_TOKEN", token.line, token.column, expected=expected, found=token.text
        )

    # --- program and declarations ---

    def _program(self) -> Program:
        start = self._current()
        if start.type != TokenType.PROGRAM_START:
            raise GrznarError("MISSING_MAIN", start.line, start.column)
        self._advance()
        items: list[Node] = []
        while self._current().type != TokenType.PROGRAM_END:
            token = self._current()
            if token.type == TokenType.EOF:
                raise GrznarError("MISSING_PROGRAM_END", token.line, token.column)
            items.append(self._item())
        self._advance()
        token = self._current()
        if token.type != TokenType.EOF:
            raise GrznarError("CODE_AFTER_END", token.line, token.column)
        return Program(items, line=start.line, column=start.column)

    def _item(self) -> Node:
        match self._current().type:
            case TokenType.CONSTANT:
                return self._constant_decl()
            case TokenType.INT_TYPE | TokenType.BOOL_TYPE | TokenType.STRING_TYPE:
                return self._variable_decl()
            case TokenType.FUNCTION:
                return self._function_decl()
            case _:
                return self._statement()

    def _type(self) -> DataType:
        match self._current().type:
            case TokenType.INT_TYPE:
                self._advance()
                return DataType.INT
            case TokenType.BOOL_TYPE:
                self._advance()
                return DataType.BOOL
            case TokenType.STRING_TYPE:
                self._advance()
                return DataType.STRING
            case _:
                raise self._unexpected("KILA, TAKJAK nebo KECY")

    def _constant_decl(self) -> ConstantDeclaration:
        start = self._expect(TokenType.CONSTANT)
        data_type = self._type()
        name = self._expect(TokenType.IDENTIFIER)
        self._expect(TokenType.ASSIGN)
        value = self._constant_value()
        self._expect(TokenType.STATEMENT_END)
        return ConstantDeclaration(
            data_type, name.text, value, line=start.line, column=start.column
        )

    def _constant_value(self) -> Number | Boolean:
        """literal value, a leading minus is folded into the Number"""
        token = self._current()
        match token.type:
            case TokenType.MINUS:
                self._advance()
                number = self._expect(TokenType.NUMBER)
                return Number(-number_value(number), line=token.line, column=token.column)
            case TokenType.NUMBER:
                self._advance()
                return Number(number_value(token), line=token.line, column=token.column)
            case TokenType.TRUE:
                self._advance()
                return Boolean(True, line=token.line, column=token.column)
            case TokenType.FALSE:
                self._advance()
                return Boolean(False, line=token.line, column=token.column)
            case _:
                raise self._unexpected("číslo, JO nebo NESMYSL")

    def _variable_decl(self) -> VariableDeclaration:
        start = self._current()
        data_type = self._type()
        variables = [self._variable_init()]
        while self._current().type == TokenType.COMMA:
            self._advance()
            variables.append(self._variable_init())
        self._expect(TokenType.STATEMENT_END)
        return VariableDeclaration(data_type, variables, line=start.line, column=start.column)

    def _variable_init(self) -> VariableInit:
        name = self._expect(TokenType.IDENTIFIER)
        initializer = None
        if self._current().type == TokenType.ASSIGN:
            self._advance()
            initializer = self._expression()
        return VariableInit(name.text, initializer, line=name.line, column=name.column)

    def _function_decl(self) -> FunctionDeclaration:
        start = self._expect(TokenType.FUNCTION)
        return_type = None
        if self._current().type in TYPE_TOKENS:
            return_type = self._type()
        name = self._expect(TokenType.IDENTIFIER)
        self._expect(TokenType.LEFT_PAREN)
        parameters: list[Parameter] = []
        if self._current().type != TokenType.RIGHT_PAREN:
            parameters.append(self._parameter())
            while self._current().type == TokenType.COMMA:
                self._advance()
                parameters.append(self._parameter())
        self._expect(TokenType.RIGHT_PAREN)
        body = self._block()
        return FunctionDeclaration(
            return_type, name.text, parameters, body, line=start.line, column=start.column
        )

    def _parameter(self) -> Parameter:
        start = self._current()
        data_type = self._type()
        name = self._expect(TokenType.IDENTIFIER)
        return Parameter(data_type, name.text, line=start.line, column=start.column)

    def _block(self) -> Block:
        start = self._expect(TokenType.LEFT_BRACE)
        items: list[Node] = []
        # HOTOVO VOLE or EOF inside a block means a missing }
        while self._current().type not in (
            TokenType.RIGHT_BRACE,
            TokenType.PROGRAM_END,
            TokenType.EOF,
        ):
            items.append(self._block_item())
        self._expect(TokenType.RIGHT_BRACE)
        return Block(items, line=start.line, column=start.column)

    def _block_item(self) -> Node:
        if self._current().type in TYPE_TOKENS:
            return self._variable_decl()
        return self._statement()

    # --- statements ---

    def _statement(self) -> Node:
        token = self._current()
        match token.type:
            # identifier needs a second token: `=` assignment, `(` call (not LL(1))
            case TokenType.IDENTIFIER if self._peek().type == TokenType.LEFT_PAREN:
                return self._call_statement()
            case TokenType.IDENTIFIER:
                return self._assignment()
            case TokenType.LEFT_BRACE:
                return self._parallel_assignment()
            case TokenType.IF:
                return self._if_statement()
            case TokenType.SWITCH:
                return self._switch_statement()
            case TokenType.WHILE:
                return self._while_statement()
            case TokenType.FOR:
                return self._for_statement()
            case TokenType.LOOP_DO:
                return self._do_statement()
            case TokenType.BREAK:
                return self._break_statement()
            case TokenType.CONTINUE:
                return self._continue_statement()
            case TokenType.RETURN:
                return self._return_statement()
            case TokenType.PRINT:
                return self._print_statement()
            case TokenType.READ:
                return self._read_statement()
            case _ if self._peek().type == TokenType.ASSIGN:
                raise GrznarError(
                    "INVALID_ASSIGNMENT_TARGET", token.line, token.column, found=token.text
                )
            case _:
                raise self._unexpected("příkaz")

    def _variable(self) -> Variable:
        """identifier used as a variable (assignment target, SERIE, SEZER)"""
        name = self._expect(TokenType.IDENTIFIER)
        return Variable(name.text, line=name.line, column=name.column)

    def _assignment(self) -> Assignment:
        targets = [self._variable()]
        self._expect(TokenType.ASSIGN)
        # another target is an identifier followed by `=`, otherwise the expression starts
        while (
            self._current().type == TokenType.IDENTIFIER
            and self._peek().type == TokenType.ASSIGN
        ):
            targets.append(self._variable())
            self._advance()
        expression = self._expression()
        self._expect(TokenType.STATEMENT_END)
        return Assignment(targets, expression, line=targets[0].line, column=targets[0].column)

    def _call_statement(self) -> CallStatement:
        call = self._call()
        self._expect(TokenType.STATEMENT_END)
        return CallStatement(call, line=call.line, column=call.column)

    def _parallel_assignment(self) -> ParallelAssignment:
        start = self._expect(TokenType.LEFT_BRACE)
        targets = [self._variable()]
        while self._current().type == TokenType.COMMA:
            self._advance()
            targets.append(self._variable())
        self._expect(TokenType.RIGHT_BRACE)
        self._expect(TokenType.ASSIGN)
        self._expect(TokenType.LEFT_BRACE)
        expressions = [self._expression()]
        while self._current().type == TokenType.COMMA:
            self._advance()
            expressions.append(self._expression())
        self._expect(TokenType.RIGHT_BRACE)
        self._expect(TokenType.STATEMENT_END)
        return ParallelAssignment(targets, expressions, line=start.line, column=start.column)

    def _condition(self) -> Node:
        """`( expression )` after PAKLIZE, COPAK, DOKAVAD and AZ"""
        self._expect(TokenType.LEFT_PAREN)
        condition = self._expression()
        self._expect(TokenType.RIGHT_PAREN)
        return condition

    def _if_statement(self) -> IfStatement:
        start = self._expect(TokenType.IF)
        condition = self._condition()
        then_block = self._block()
        else_branch: IfStatement | Block | None = None
        if self._current().type == TokenType.ELSE:
            self._advance()
            if self._current().type == TokenType.IF:
                else_branch = self._if_statement()
            else:
                else_branch = self._block()
        return IfStatement(
            condition, then_block, else_branch, line=start.line, column=start.column
        )

    def _switch_statement(self) -> SwitchStatement:
        start = self._expect(TokenType.SWITCH)
        expression = self._condition()
        self._expect(TokenType.LEFT_BRACE)
        cases: list[SwitchCase] = []
        while self._current().type == TokenType.CASE:
            cases.append(self._switch_case())
        default = None
        if self._current().type == TokenType.DEFAULT:
            default = self._switch_default()
            token = self._current()
            if token.type == TokenType.DEFAULT:
                raise GrznarError("DUPLICATE_DEFAULT", token.line, token.column)
        self._expect(TokenType.RIGHT_BRACE)
        return SwitchStatement(expression, cases, default, line=start.line, column=start.column)

    def _switch_case(self) -> SwitchCase:
        start = self._expect(TokenType.CASE)
        label = self._case_label()
        self._expect(TokenType.COLON)
        statements = self._case_statements()
        return SwitchCase(label, statements, line=start.line, column=start.column)

    def _case_label(self) -> Node:
        """number (a leading minus is folded in) or a constant name"""
        token = self._current()
        match token.type:
            case TokenType.MINUS:
                self._advance()
                number = self._expect(TokenType.NUMBER)
                return Number(-number_value(number), line=token.line, column=token.column)
            case TokenType.NUMBER:
                self._advance()
                return Number(number_value(token), line=token.line, column=token.column)
            case TokenType.IDENTIFIER:
                return self._variable()
            case _:
                raise self._unexpected("číslo nebo konstanta")

    def _switch_default(self) -> list[Node]:
        self._expect(TokenType.DEFAULT)
        self._expect(TokenType.COLON)
        return self._case_statements()

    def _case_statements(self) -> list[Node]:
        """statements of one branch, up to the next DYZ, VOSTATNI or }"""
        statements: list[Node] = []
        while self._current().type not in (
            TokenType.CASE,
            TokenType.DEFAULT,
            TokenType.RIGHT_BRACE,
            TokenType.PROGRAM_END,
            TokenType.EOF,
        ):
            statements.append(self._statement())
        return statements

    def _while_statement(self) -> WhileStatement:
        start = self._expect(TokenType.WHILE)
        condition = self._condition()
        body = self._block()
        return WhileStatement(condition, body, line=start.line, column=start.column)

    def _for_statement(self) -> ForStatement:
        start = self._expect(TokenType.FOR)
        variable = self._variable()
        self._expect(TokenType.ASSIGN)
        first = self._expression()
        self._expect(TokenType.FOR_TO)
        last = self._expression()
        step = 1
        if self._current().type == TokenType.FOR_STEP:
            self._advance()
            sign = 1
            if self._current().type == TokenType.MINUS:
                self._advance()
                sign = -1
            step = sign * number_value(self._expect(TokenType.NUMBER))
        body = self._block()
        return ForStatement(variable, first, last, step, body, line=start.line, column=start.column)

    def _do_statement(self) -> DoStatement:
        start = self._expect(TokenType.LOOP_DO)
        body = self._block()
        match self._current().type:
            case TokenType.WHILE:
                until = False
            case TokenType.LOOP_UNTIL:
                until = True
            case _:
                raise self._unexpected("DOKAVAD nebo AZ")
        self._advance()
        condition = self._condition()
        self._expect(TokenType.STATEMENT_END)
        return DoStatement(body, condition, until, line=start.line, column=start.column)

    def _break_statement(self) -> BreakStatement:
        start = self._expect(TokenType.BREAK)
        self._expect(TokenType.STATEMENT_END)
        return BreakStatement(line=start.line, column=start.column)

    def _continue_statement(self) -> ContinueStatement:
        start = self._expect(TokenType.CONTINUE)
        self._expect(TokenType.STATEMENT_END)
        return ContinueStatement(line=start.line, column=start.column)

    def _return_statement(self) -> ReturnStatement:
        start = self._expect(TokenType.RETURN)
        value = None
        if self._current().type != TokenType.STATEMENT_END:
            value = self._expression()
        self._expect(TokenType.STATEMENT_END)
        return ReturnStatement(value, line=start.line, column=start.column)

    def _print_statement(self) -> PrintStatement:
        start = self._expect(TokenType.PRINT)
        self._expect(TokenType.LEFT_PAREN)
        items = [self._expression()]
        while self._current().type == TokenType.COMMA:
            self._advance()
            items.append(self._expression())
        self._expect(TokenType.RIGHT_PAREN)
        self._expect(TokenType.STATEMENT_END)
        return PrintStatement(items, line=start.line, column=start.column)

    def _read_statement(self) -> ReadStatement:
        start = self._expect(TokenType.READ)
        self._expect(TokenType.LEFT_PAREN)
        variable = self._variable()
        self._expect(TokenType.RIGHT_PAREN)
        self._expect(TokenType.STATEMENT_END)
        return ReadStatement(variable, line=start.line, column=start.column)

    # --- expressions, from the lowest priority to the highest ---

    def _expression(self) -> Node:
        return self._ternary()

    def _ternary(self) -> Node:
        """PAKLIZE in an expression is always the ternary, never the if statement"""
        if self._current().type != TokenType.IF:
            return self._or_expression()
        start = self._advance()
        condition = self._condition()
        then_value = self._expression()
        self._expect(TokenType.ELSE)
        else_value = self._expression()
        return Ternary(condition, then_value, else_value, line=start.line, column=start.column)

    def _or_expression(self) -> Node:
        left = self._and_expression()
        while self._current().type == TokenType.OR:
            operator = self._advance()
            right = self._and_expression()
            left = BinaryOperation(
                operator.text, left, right, line=operator.line, column=operator.column
            )
        return left

    def _and_expression(self) -> Node:
        left = self._not_expression()
        while self._current().type == TokenType.AND:
            operator = self._advance()
            right = self._not_expression()
            left = BinaryOperation(
                operator.text, left, right, line=operator.line, column=operator.column
            )
        return left

    def _not_expression(self) -> Node:
        if self._current().type != TokenType.NOT:
            return self._comparison()
        operator = self._advance()
        operand = self._not_expression()
        return UnaryOperation(operator.text, operand, line=operator.line, column=operator.column)

    def _comparison(self) -> Node:
        """at most one comparison, a < b < c stops before the second <"""
        left = self._additive()
        if self._current().type not in COMPARISON_TYPES:
            return left
        operator = self._advance()
        right = self._additive()
        return BinaryOperation(
            operator.text, left, right, line=operator.line, column=operator.column
        )

    def _additive(self) -> Node:
        left = self._term()
        while self._current().type in (TokenType.PLUS, TokenType.MINUS):
            operator = self._advance()
            right = self._term()
            left = BinaryOperation(
                operator.text, left, right, line=operator.line, column=operator.column
            )
        return left

    def _term(self) -> Node:
        left = self._unary()
        while self._current().type in (TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            operator = self._advance()
            right = self._unary()
            left = BinaryOperation(
                operator.text, left, right, line=operator.line, column=operator.column
            )
        return left

    def _unary(self) -> Node:
        if self._current().type != TokenType.MINUS:
            return self._primary()
        operator = self._advance()
        operand = self._unary()
        return UnaryOperation(operator.text, operand, line=operator.line, column=operator.column)

    def _primary(self) -> Node:
        token = self._current()
        match token.type:
            case TokenType.NUMBER:
                self._advance()
                return Number(number_value(token), line=token.line, column=token.column)
            case TokenType.TRUE:
                self._advance()
                return Boolean(True, line=token.line, column=token.column)
            case TokenType.FALSE:
                self._advance()
                return Boolean(False, line=token.line, column=token.column)
            case TokenType.STRING:
                self._advance()
                assert isinstance(token.value, str), "STRING token without a str value"
                return String(token.value, line=token.line, column=token.column)
            case TokenType.IDENTIFIER if self._peek().type == TokenType.LEFT_PAREN:
                return self._call()
            case TokenType.IDENTIFIER:
                self._advance()
                return Variable(token.text, line=token.line, column=token.column)
            case TokenType.LEFT_PAREN:
                self._advance()
                expression = self._expression()
                self._expect(TokenType.RIGHT_PAREN)
                return expression
            case _:
                raise self._unexpected("výraz")

    def _call(self) -> Call:
        name = self._expect(TokenType.IDENTIFIER)
        self._expect(TokenType.LEFT_PAREN)
        arguments: list[Node] = []
        if self._current().type != TokenType.RIGHT_PAREN:
            arguments.append(self._expression())
            while self._current().type == TokenType.COMMA:
                self._advance()
                arguments.append(self._expression())
        self._expect(TokenType.RIGHT_PAREN)
        return Call(name.text, arguments, line=name.line, column=name.column)
