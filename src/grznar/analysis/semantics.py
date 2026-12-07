"""Semantic analyzer checking the AST before synthesis.

Role: analysis phase 3 (semantics), see docs/architektura.md.
Input: Program (AST) from parser.py.
Output: nothing; the same AST with `data_type` filled in on every expression node
    continues to optimizer.py. Errors raise GrznarError.
Responsible for:
    - checking declarations, scopes and types
    - checking VPAL, KASLU NA TO and JEDEM placement, SERIE steps and COPAK labels
    - filling in Expression.data_type (the only change it makes to the AST)
    - managing symbols through SymbolTable from symbol_table.py
Not responsible for:
    - changing the shape of the AST (optimizer.py)
    - generating code (generator.py)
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
    Expression,
    ForStatement,
    FunctionDeclaration,
    IfStatement,
    Node,
    Number,
    ParallelAssignment,
    PrintStatement,
    Program,
    ReadStatement,
    ReturnStatement,
    String,
    SwitchStatement,
    Ternary,
    UnaryOperation,
    Variable,
    VariableDeclaration,
    WhileStatement,
)
from grznar.analysis.symbol_table import Symbol, SymbolKind, SymbolTable
from grznar.errors import GrznarError

INT = DataType.INT
BOOL = DataType.BOOL
STRING = DataType.STRING

ARITHMETIC_OPERATORS = ("+", "-", "*", "/", "%")
LOGICAL_OPERATORS = ("A", "NEBO")
EQUALITY_OPERATORS = ("==", "!=")


def analyze(program: Program) -> None:
    """check the whole program and fill in data_type, GrznarError on a semantic error"""
    analyzer = Analyzer()
    for item in program.items:
        analyzer.item(item)


def always_returns(statements: list[Node]) -> bool:
    """every path ends with VPAL: a VPAL, or PAKLIZE whose all branches return"""
    # ponytail: loops and COPAK never count as returning, a VPAL after them is needed
    for statement in statements:
        match statement:
            case ReturnStatement():
                return True
            case IfStatement(then_block=then_block, else_branch=Block() as else_block):
                if always_returns(then_block.items) and always_returns(else_block.items):
                    return True
            case IfStatement(then_block=then_block, else_branch=IfStatement() as else_if):
                if always_returns(then_block.items) and always_returns([else_if]):
                    return True
    return False


class Analyzer:
    def __init__(self) -> None:
        self.table = SymbolTable()
        self.function: FunctionDeclaration | None = None  # function whose body is checked
        self.loop_depth = 0  # number of enclosing loops

    # --- declarations ---

    def item(self, node: Node) -> None:
        """item of the program or of a block"""
        match node:
            case ConstantDeclaration():
                self._constant_decl(node)
            case VariableDeclaration():
                self._variable_decl(node)
            case FunctionDeclaration():
                self._function_decl(node)
            case _:
                self._statement(node)

    def _constant_decl(self, node: ConstantDeclaration) -> None:
        self._expect_type(node.type, self._expression(node.value), node.value)
        symbol = Symbol(node.name, SymbolKind.CONSTANT, node.type, value=node.value.value)
        self.table.add(symbol, node)

    def _variable_decl(self, node: VariableDeclaration) -> None:
        for variable in node.variables:
            # the initializer is checked first, so `KILA a = a` is undeclared
            if variable.initializer is not None:
                initializer_type = self._expression(variable.initializer)
                self._expect_type(node.type, initializer_type, variable.initializer)
            self.table.add(Symbol(variable.name, SymbolKind.VARIABLE, node.type), variable)

    def _function_decl(self, node: FunctionDeclaration) -> None:
        # the function is added before its body, so it can call itself
        parameter_types = [parameter.type for parameter in node.parameters]
        symbol = Symbol(
            node.name, SymbolKind.FUNCTION, node.return_type, parameters=parameter_types
        )
        self.table.add(symbol, node)
        # parameters and the body share one scope, a body variable cannot hide a parameter
        self.table.enter_scope()
        for parameter in node.parameters:
            self.table.add(Symbol(parameter.name, SymbolKind.VARIABLE, parameter.type), parameter)
        self.function = node
        for item in node.body.items:
            self.item(item)
        self.function = None
        self.table.exit_scope()
        if node.return_type is not None and not always_returns(node.body.items):
            raise GrznarError("MISSING_RETURN", node.line, node.column, name=node.name)

    # --- statements ---

    def _statement(self, node: Node) -> None:
        match node:
            case Assignment():
                value_type = self._expression(node.expression)
                for target in node.targets:
                    self._expect_type(self._target(target), value_type, node.expression)
            case ParallelAssignment():
                self._parallel_assignment(node)
            case CallStatement():
                self._call(node.call)
            case IfStatement():
                self._condition(node.condition)
                self._block(node.then_block)
                if node.else_branch is not None:
                    self._statement(node.else_branch)
            case Block():
                self._block(node)
            case SwitchStatement():
                self._switch(node)
            case WhileStatement():
                self._condition(node.condition)
                self._loop_body(node.body)
            case ForStatement():
                self._expect_type(INT, self._target(node.variable), node.variable)
                self._expect_type(INT, self._expression(node.start), node.start)
                self._expect_type(INT, self._expression(node.end), node.end)
                if node.step == 0:
                    raise GrznarError("ZERO_STEP", node.line, node.column)
                self._loop_body(node.body)
            case DoStatement():
                self._loop_body(node.body)
                self._condition(node.condition)
            case BreakStatement() if self.loop_depth == 0:
                raise GrznarError("BREAK_OUTSIDE_LOOP", node.line, node.column)
            case ContinueStatement() if self.loop_depth == 0:
                raise GrznarError("CONTINUE_OUTSIDE_LOOP", node.line, node.column)
            case BreakStatement() | ContinueStatement():
                pass
            case ReturnStatement():
                self._return(node)
            case PrintStatement():
                for item in node.items:
                    self._expression(item)
            case ReadStatement():
                self._expect_type(INT, self._target(node.variable), node.variable)
            case _:
                raise AssertionError(f"unknown statement node: {node}")

    def _block(self, block: Block) -> None:
        self.table.enter_scope()
        for item in block.items:
            self.item(item)
        self.table.exit_scope()

    def _loop_body(self, block: Block) -> None:
        self.loop_depth += 1
        self._block(block)
        self.loop_depth -= 1

    def _target(self, variable: Variable) -> DataType:
        """variable that gets a value (assignment, SERIE, SEZER), returns its type"""
        symbol = self.table.find(variable.name, variable)
        match symbol.kind:
            case SymbolKind.CONSTANT:
                raise GrznarError(
                    "ASSIGNMENT_TO_CONSTANT", variable.line, variable.column, name=variable.name
                )
            case SymbolKind.FUNCTION:
                raise GrznarError(
                    "NOT_A_VARIABLE", variable.line, variable.column, name=variable.name
                )
        assert symbol.type is not None, "variable without a type"
        variable.data_type = symbol.type
        return symbol.type

    def _parallel_assignment(self, node: ParallelAssignment) -> None:
        if len(node.targets) != len(node.expressions):
            raise GrznarError(
                "PARALLEL_COUNT_MISMATCH",
                node.line,
                node.column,
                expected=len(node.targets),
                found=len(node.expressions),
            )
        # {a, a} = {deset, dvacet} would leave a with one of the two values by chance
        names: set[str] = set()
        for target in node.targets:
            if target.name in names:
                raise GrznarError(
                    "DUPLICATE_TARGET", target.line, target.column, name=target.name
                )
            names.add(target.name)
        # all right sides are computed before any assignment
        value_types = [self._expression(expression) for expression in node.expressions]
        for target, value_type, expression in zip(
            node.targets, value_types, node.expressions, strict=True
        ):
            self._expect_type(self._target(target), value_type, expression)

    def _switch(self, node: SwitchStatement) -> None:
        self._expect_type(INT, self._expression(node.expression), node.expression)
        seen: set[int] = set()
        for case in node.cases:
            value = self._case_label(case.label)
            if value in seen:
                raise GrznarError(
                    "DUPLICATE_CASE", case.label.line, case.label.column, value=value
                )
            seen.add(value)
            for statement in case.statements:
                self._statement(statement)
        for statement in node.default or []:
            self._statement(statement)

    def _case_label(self, label: Node) -> int:
        """value of a DYZ label: a number or a constant PR KILA"""
        match label:
            case Number():
                label.data_type = INT
                return label.value
            case Variable():
                symbol = self.table.find(label.name, label)
                if symbol.kind != SymbolKind.CONSTANT or symbol.type != INT:
                    raise GrznarError(
                        "CASE_LABEL_NOT_CONSTANT", label.line, label.column, name=label.name
                    )
                assert isinstance(symbol.value, int), "KILA constant without an int value"
                label.data_type = INT
                return symbol.value
        raise AssertionError(f"unknown case label: {label}")

    def _return(self, node: ReturnStatement) -> None:
        if self.function is None:
            raise GrznarError("RETURN_OUTSIDE_FUNCTION", node.line, node.column)
        return_type = self.function.return_type
        if node.value is None:
            if return_type is not None:
                raise GrznarError(
                    "MISSING_RETURN", node.line, node.column, name=self.function.name
                )
            return
        if return_type is None:
            raise GrznarError("RETURN_VALUE_IN_PROCEDURE", node.line, node.column)
        self._expect_type(return_type, self._expression(node.value), node.value)

    # --- expressions ---

    def _expect_type(self, expected: DataType, found: DataType, node: Node) -> None:
        if expected != found:
            raise GrznarError(
                "TYPE_MISMATCH", node.line, node.column, expected=expected.value, found=found.value
            )

    def _condition(self, node: Node) -> None:
        """condition of PAKLIZE, DOKAVAD, AZ and the ternary must be TAKJAK"""
        found = self._expression(node)
        if found != BOOL:
            raise GrznarError("CONDITION_NOT_BOOLEAN", node.line, node.column, found=found.value)

    def _expression(self, node: Node) -> DataType:
        """check an expression, store its type in data_type and return it"""
        match node:
            case Number():
                data_type = INT
            case Boolean():
                data_type = BOOL
            case String():
                data_type = STRING
            case Variable():
                symbol = self.table.find(node.name, node)
                if symbol.kind == SymbolKind.FUNCTION:
                    raise GrznarError("NOT_A_VARIABLE", node.line, node.column, name=node.name)
                assert symbol.type is not None, "variable without a type"
                data_type = symbol.type
            case Call():
                result = self._call(node)
                if result is None:
                    # a procedure has no value, so it cannot be used in an expression
                    raise GrznarError(
                        "TYPE_MISMATCH",
                        node.line,
                        node.column,
                        expected="KILA, TAKJAK nebo KECY",
                        found="nic",
                    )
                data_type = result
            case UnaryOperation():
                data_type = INT if node.operator == "-" else BOOL
                self._expect_type(data_type, self._expression(node.operand), node)
            case BinaryOperation():
                data_type = self._binary(node)
            case Ternary():
                self._condition(node.condition)
                data_type = self._expression(node.then_value)
                self._expect_type(data_type, self._expression(node.else_value), node.else_value)
            case _:
                raise AssertionError(f"unknown expression node: {node}")
        assert isinstance(node, Expression)
        node.data_type = data_type
        return data_type

    def _binary(self, node: BinaryOperation) -> DataType:
        """type of a binary operation, wrong operands are reported at the operator"""
        left = self._expression(node.left)
        right = self._expression(node.right)
        if node.operator in EQUALITY_OPERATORS:
            # == and != compare two values of the same type
            self._expect_type(left, right, node)
            if left == STRING:
                # a KECY value is an address, comparing addresses would not compare the texts
                raise GrznarError(
                    "TYPE_MISMATCH",
                    node.line,
                    node.column,
                    expected="KILA nebo TAKJAK",
                    found="KECY",
                )
            return BOOL
        operand_type = BOOL if node.operator in LOGICAL_OPERATORS else INT
        self._expect_type(operand_type, left, node)
        self._expect_type(operand_type, right, node)
        return INT if node.operator in ARITHMETIC_OPERATORS else BOOL

    def _call(self, node: Call) -> DataType | None:
        """check a call, returns the result type, None for a procedure"""
        symbol = self.table.find(node.name, node)
        if symbol.kind != SymbolKind.FUNCTION:
            raise GrznarError("NOT_A_FUNCTION", node.line, node.column, name=node.name)
        if len(node.arguments) != len(symbol.parameters):
            raise GrznarError(
                "WRONG_ARGUMENT_COUNT",
                node.line,
                node.column,
                name=node.name,
                expected=len(symbol.parameters),
                found=len(node.arguments),
            )
        for argument, parameter_type in zip(node.arguments, symbol.parameters, strict=True):
            self._expect_type(parameter_type, self._expression(argument), argument)
        node.data_type = symbol.type
        return symbol.type
