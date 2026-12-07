"""Code generator translating the AST into PL/0 instructions.

Role: synthesis phase 2 (generator), see docs/architektura.md.
Input: Program (AST) from optimizer.py, or from semantics.py with --bez-optimalizace.
Output: list of Instruction passed to interpreter.py (and printed by cli.py).
Responsible for:
    - assigning addresses and levels to variables (it does not use the symbol table)
    - the calling convention shared with interpreter.py (architektura.md, Paměť a volání)
    - choosing the output by Expression.data_type in ZARVI (number, JO / NESMYSL, text)
    - storing KECY texts in the record of the main block
    - generating jumps and backpatching their targets
    - emitting instructions while walking the AST with `match`
    - filling Instruction.line from the node, so runtime errors point to the source
Not responsible for:
    - checking semantics, it assumes the AST passed semantics.py
    - executing the code (interpreter.py)

Layout of the generated code (CVIK is declared only in the main block, so there are just
two depths: 0 for the main block, 1 inside a function):

    INT 0 size      record of the main block, size filled in at the end
    ...             items of the main block in source order
    JMP 0 after     each CVIK in between: the main block jumps over its body
    INT 0 size      entry of the function (target of CAL), size filled in after the body
    ...             body
    RET 0 0         end of a procedure (a function always ends with VPAL)
    ...             (after) the main block continues
    RET 0 0         end of the program

KECY: a text is stored in the record of the main block as a length cell followed by one
cell per character (code point). A KECY value is the address of the length cell; the main
block's record starts at stack index 0, so its address there is also the absolute index that
`WRI 0 2` reads. Texts are never changed in place, a KECY assignment only stores another
address, so two variables can share one text and changing one of them leaves the other as it was.

Backpatching: a jump forward is emitted with address 0, its index is remembered and the
address is filled in by _patch once the target is generated. The same is done for the
size in INT, which is known only after all variables of the record are allocated.
"""

from dataclasses import dataclass, field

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
    VariableInit,
    WhileStatement,
)
from grznar.synthesis.instructions import Instruction, Op, OprCode, WriteMode

RECORD_SIZE = 3  # static link, dynamic link and return address, variables follow
MAIN_DEPTH = 0
FUNCTION_DEPTH = 1

# binary operators that are a single OPR; A and NEBO are composed in _binary
OPERATIONS: dict[str, OprCode] = {
    "+": OprCode.ADD,
    "-": OprCode.SUB,
    "*": OprCode.MUL,
    "/": OprCode.DIV,
    "%": OprCode.MOD,
    "==": OprCode.EQ,
    "!=": OprCode.NE,
    "<": OprCode.LT,
    "<=": OprCode.LE,
    ">": OprCode.GT,
    ">=": OprCode.GE,
}


@dataclass
class VariableInfo:
    """Variable or parameter: where it lives."""

    depth: int  # MAIN_DEPTH for a global, FUNCTION_DEPTH inside CVIK
    address: int  # offset from the base of the record, negative for a parameter


@dataclass
class ConstantInfo:
    """Constant PR: has no cell, every use becomes LIT."""

    value: int  # TAKJAK as 1 (JO) or 0 (NESMYSL)


@dataclass
class FunctionInfo:
    """CVIK: where its code starts and how to call it."""

    address: int  # index of its first instruction
    parameter_count: int
    has_result: bool  # False for a procedure


type ScopeEntry = VariableInfo | ConstantInfo | FunctionInfo


@dataclass
class Loop:
    """KASLU NA TO and JEDEM jumps of one loop, their targets are filled in after the body."""

    break_jumps: list[int] = field(default_factory=list)
    continue_jumps: list[int] = field(default_factory=list)


class Generator:
    def __init__(self) -> None:
        self.code: list[Instruction] = []
        self.scopes: list[dict[str, ScopeEntry]] = [{}]
        self.depth = MAIN_DEPTH
        self.next_address = RECORD_SIZE  # first free cell of the current record
        self.main_next_address = RECORD_SIZE  # first free cell of the main block inside CVIK
        self.strings: dict[str, int] = {}  # KECY text -> its address in the main record
        self.result_address: int | None = None  # where VPAL stores the value of a function
        self.loops: list[Loop] = []  # enclosing loops, the innermost last

    def generate(self, program: Program) -> list[Instruction]:
        """Generate instructions for the whole program."""
        record = self._emit(Op.INT, 0, 0, program.line)
        for item in program.items:
            self._item(item)
        self._emit(Op.RET, 0, 0, program.line)
        self._patch(record, self.next_address)
        return self.code

    # --- emitting and backpatching ---

    def _emit(self, op: Op, level: int, address: int, line: int) -> int:
        """Append an instruction and return its index (for backpatching jumps later)."""
        self.code.append(Instruction(op, level, address, line))
        return len(self.code) - 1

    def _patch(self, index: int, address: int) -> None:
        """Fill in the address of an instruction emitted before the address was known."""
        old = self.code[index]
        self.code[index] = Instruction(old.op, old.level, address, old.line)

    def _patch_all(self, indexes: list[int], address: int) -> None:
        for index in indexes:
            self._patch(index, address)

    def _here(self) -> int:
        """Index of the next instruction, i.e. the target of a jump to this point."""
        return len(self.code)

    # --- names and memory ---

    def _lookup(self, name: str) -> ScopeEntry:
        """Find a name from the innermost scope, the same way as SymbolTable.find."""
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise AssertionError(f"{name} is not declared, semantics.py should have reported it")

    def _allocate(self) -> int:
        """Reserve one cell in the current record and return its address.

        Addresses are not reused after a block ends, so the record is as large as the
        number of all variables declared in the function (or in the main block).
        """
        address = self.next_address
        self.next_address += 1
        return address

    def _allocate_static(self, size: int) -> int:
        """Reserve cells in the record of the main block, which lives until the program ends."""
        if self.depth == MAIN_DEPTH:
            address = self.next_address
            self.next_address += size
        else:
            address = self.main_next_address
            self.main_next_address += size
        return address

    def _level(self, info: VariableInfo) -> int:
        """Static links LOD/STO has to follow: 0 in its own record, 1 from CVIK to a global."""
        return self.depth - info.depth

    def _load(self, variable: Variable) -> None:
        """Push the value of a variable, or LIT for a constant PR."""
        match self._lookup(variable.name):
            case ConstantInfo(value=value):
                self._emit(Op.LIT, 0, value, variable.line)
            case VariableInfo() as info:
                self._emit(Op.LOD, self._level(info), info.address, variable.line)
            case _:
                raise AssertionError(f"{variable.name} is a function, not a value")

    def _store(self, variable: Variable) -> None:
        """Pop the top of the stack into a variable."""
        info = self._lookup(variable.name)
        assert isinstance(info, VariableInfo), f"{variable.name} is not a variable"
        self._emit(Op.STO, self._level(info), info.address, variable.line)

    # --- declarations ---

    def _item(self, node: Node) -> None:
        """Item of the program or of a block."""
        match node:
            case ConstantDeclaration():
                self.scopes[-1][node.name] = ConstantInfo(int(node.value.value))
            case VariableDeclaration():
                for variable in node.variables:
                    self._variable_init(variable, node.type)
            case FunctionDeclaration():
                self._function(node)
            case _:
                self._statement(node)

    def _variable_init(self, variable: VariableInit, data_type: DataType) -> None:
        # the value is generated before the name is added, so in `KILA x = x + jedna`
        # inside a block the right side is still the outer x (the same as in semantics.py)
        if variable.initializer is None and data_type == DataType.STRING:
            self._string(String("", line=variable.line, column=variable.column))
        elif variable.initializer is None:
            self._emit(Op.LIT, 0, 0, variable.line)  # no value given: nula / NESMYSL
        else:
            self._expression(variable.initializer)
        address = self._allocate()
        self.scopes[-1][variable.name] = VariableInfo(self.depth, address)
        self._emit(Op.STO, 0, address, variable.line)

    def _function(self, node: FunctionDeclaration) -> None:
        """CVIK: body with its own record, parameters below the record (architektura.md)."""
        skip = self._emit(Op.JMP, 0, 0, node.line)
        count = len(node.parameters)
        info = FunctionInfo(self._here(), count, node.return_type is not None)
        self.scopes[-1][node.name] = info  # before the body, so the function can call itself

        self.main_next_address = self.next_address
        self.depth = FUNCTION_DEPTH
        self.next_address = RECORD_SIZE
        self.result_address = -count - 1 if info.has_result else None
        record = self._emit(Op.INT, 0, 0, node.line)
        # the caller pushed the arguments in order, so the last one is at -1, the first at
        # -count; parameters and the body share one scope (as in semantics.py)
        parameters = {
            parameter.name: VariableInfo(FUNCTION_DEPTH, index - count)
            for index, parameter in enumerate(node.parameters)
        }
        self.scopes.append(parameters)
        for item in node.body.items:
            self._item(item)
        if not info.has_result:
            self._emit(Op.RET, 0, 0, node.body.line)
        self.scopes.pop()
        self._patch(record, self.next_address)

        self.depth = MAIN_DEPTH
        self.next_address = self.main_next_address
        self.result_address = None
        self._patch(skip, self._here())

    # --- statements ---

    def _statement(self, node: Node) -> None:
        match node:
            case Assignment():
                self._assignment(node)
            case ParallelAssignment():
                # all right sides first; the last value is on top, so store from the last target
                for expression in node.expressions:
                    self._expression(expression)
                for target in reversed(node.targets):
                    self._store(target)
            case CallStatement():
                self._call(node.call, keep_result=False)
            case IfStatement():
                self._if(node)
            case Block():
                self._block(node)
            case SwitchStatement():
                self._switch(node)
            case WhileStatement():
                self._while(node)
            case ForStatement():
                self._for(node)
            case DoStatement():
                self._do(node)
            case BreakStatement():
                self.loops[-1].break_jumps.append(self._emit(Op.JMP, 0, 0, node.line))
            case ContinueStatement():
                self.loops[-1].continue_jumps.append(self._emit(Op.JMP, 0, 0, node.line))
            case ReturnStatement():
                if node.value is not None:
                    assert self.result_address is not None, "VPAL with a value in a procedure"
                    self._expression(node.value)
                    self._emit(Op.STO, 0, self.result_address, node.line)
                self._emit(Op.RET, 0, 0, node.line)
            case PrintStatement():
                self._print(node)
            case ReadStatement():
                self._emit(Op.REA, 0, 0, node.line)
                self._store(node.variable)
            case _:
                raise AssertionError(f"unknown statement node: {node}")

    def _block(self, block: Block) -> None:
        """Block with its own scope; its variables still live in the current record."""
        self.scopes.append({})
        for item in block.items:
            self._item(item)
        self.scopes.pop()

    def _assignment(self, node: Assignment) -> None:
        """`a = b = c = x`: x is computed once and stored into c, then copied from c.

        PL/0 cannot duplicate the top of the stack, so the other targets load c back.
        """
        self._expression(node.expression)
        last = node.targets[-1]
        self._store(last)
        for target in node.targets[:-1]:
            self._load(last)
            self._store(target)

    def _if(self, node: IfStatement) -> None:
        """PAKLIZE (c) {then} JINAC else:  c, JMC else, then, JMP end, else, end."""
        self._expression(node.condition)
        skip_then = self._emit(Op.JMC, 0, 0, node.line)
        self._block(node.then_block)
        if node.else_branch is None:
            self._patch(skip_then, self._here())
            return
        skip_else = self._emit(Op.JMP, 0, 0, node.line)
        self._patch(skip_then, self._here())
        self._statement(node.else_branch)  # Block, or IfStatement for JINAC PAKLIZE
        self._patch(skip_else, self._here())

    def _switch(self, node: SwitchStatement) -> None:
        """COPAK: compare the value with every DYZ, after a branch jump to the end.

        There is no fall-through into the next DYZ. The value is computed once and kept in
        a hidden variable, because every comparison takes it from the stack and PL/0 cannot
        duplicate the top of the stack.
        """
        value = self._allocate()
        self._expression(node.expression)
        self._emit(Op.STO, 0, value, node.line)
        end_jumps: list[int] = []
        for case in node.cases:
            self._emit(Op.LOD, 0, value, case.line)
            self._expression(case.label)  # Number, or Variable of a constant PR
            self._emit(Op.OPR, 0, OprCode.EQ.value, case.line)
            next_case = self._emit(Op.JMC, 0, 0, case.line)
            for statement in case.statements:
                self._statement(statement)
            end_jumps.append(self._emit(Op.JMP, 0, 0, case.line))
            self._patch(next_case, self._here())
        for statement in node.default or []:
            self._statement(statement)
        self._patch_all(end_jumps, self._here())

    def _loop_body(self, body: Block) -> Loop:
        """Generate a loop body and return its KASLU NA TO / JEDEM jumps for backpatching."""
        loop = Loop()
        self.loops.append(loop)
        self._block(body)
        self.loops.pop()
        return loop

    def _while(self, node: WhileStatement) -> None:
        """DOKAVAD (c) {body}:  start: c, JMC end, body, JMP start, end."""
        start = self._here()
        self._expression(node.condition)
        exit_jump = self._emit(Op.JMC, 0, 0, node.line)
        loop = self._loop_body(node.body)
        self._patch_all(loop.continue_jumps, start)
        self._emit(Op.JMP, 0, start, node.line)
        self._patch(exit_jump, self._here())
        self._patch_all(loop.break_jumps, self._here())

    def _for(self, node: ForStatement) -> None:
        """SERIE i = a DO b PO k {body}, both bounds computed once before the loop:

            a, b computed, then end = b (hidden variable) and i = a
            test: i <= end (i >= end for a negative k), JMC exit
            body
            next: i = i + k (target of JEDEM), JMP test
            exit:
        """
        # b is on top of a, so it is stored first; i gets its value only after both bounds
        # are known, so `SERIE i = jedna DO i` uses the old value of i as the end
        self._expression(node.start)
        self._expression(node.end)
        end = self._allocate()
        self._emit(Op.STO, 0, end, node.line)
        self._store(node.variable)

        test = self._here()
        self._load(node.variable)
        self._emit(Op.LOD, 0, end, node.line)
        comparison = OprCode.LE if node.step > 0 else OprCode.GE
        self._emit(Op.OPR, 0, comparison.value, node.line)
        exit_jump = self._emit(Op.JMC, 0, 0, node.line)

        loop = self._loop_body(node.body)
        self._patch_all(loop.continue_jumps, self._here())
        self._load(node.variable)
        self._emit(Op.LIT, 0, node.step, node.line)
        self._emit(Op.OPR, 0, OprCode.ADD.value, node.line)
        self._store(node.variable)
        self._emit(Op.JMP, 0, test, node.line)
        self._patch(exit_jump, self._here())
        self._patch_all(loop.break_jumps, self._here())

    def _do(self, node: DoStatement) -> None:
        """MAKEJ {body} DOKAVAD (c) repeats while c holds, MAKEJ {body} AZ (c) until c holds.

        start: body, c (target of JEDEM), then
            AZ:      JMC start           (c false: repeat)
            DOKAVAD: JMC exit, JMP start (c false: leave, otherwise repeat)
        """
        start = self._here()
        loop = self._loop_body(node.body)
        self._patch_all(loop.continue_jumps, self._here())
        self._expression(node.condition)
        if node.until:
            self._emit(Op.JMC, 0, start, node.line)
        else:
            exit_jump = self._emit(Op.JMC, 0, 0, node.line)
            self._emit(Op.JMP, 0, start, node.line)
            self._patch(exit_jump, self._here())
        self._patch_all(loop.break_jumps, self._here())

    def _print(self, node: PrintStatement) -> None:
        """ZARVI: items separated by a space, a newline at the end."""
        for index, item in enumerate(node.items):
            if index > 0:
                self._print_text(" ", node.line)
            match item:
                case String():
                    self._print_text(item.value, item.line)
                case Expression(data_type=DataType.BOOL):
                    self._print_boolean(item)
                case Expression(data_type=DataType.STRING):
                    self._expression(item)
                    self._emit(Op.WRI, 0, WriteMode.STRING.value, item.line)
                case _:
                    self._expression(item)
                    self._emit(Op.WRI, 0, WriteMode.NUMBER.value, item.line)
        self._print_text("\n", node.line)

    def _print_text(self, text: str, line: int) -> None:
        """Print a fixed text character by character (LIT code point, WRI 0 1)."""
        for character in text:
            self._emit(Op.LIT, 0, ord(character), line)
            self._emit(Op.WRI, 0, WriteMode.CHARACTER.value, line)

    def _print_boolean(self, item: Expression) -> None:
        """TAKJAK is 1 / 0 on the stack, but prints as JO / NESMYSL."""
        self._expression(item)
        false_jump = self._emit(Op.JMC, 0, 0, item.line)
        self._print_text("JO", item.line)
        end_jump = self._emit(Op.JMP, 0, 0, item.line)
        self._patch(false_jump, self._here())
        self._print_text("NESMYSL", item.line)
        self._patch(end_jump, self._here())

    # --- expressions ---

    def _expression(self, node: Node) -> None:
        """Generate code that leaves the value of the expression on top of the stack."""
        match node:
            case Number():
                self._emit(Op.LIT, 0, node.value, node.line)
            case Boolean():
                self._emit(Op.LIT, 0, int(node.value), node.line)
            case String():
                self._string(node)
            case Variable():
                self._load(node)
            case Call():
                self._call(node, keep_result=True)
            case UnaryOperation(operator="-"):
                self._expression(node.operand)
                self._emit(Op.OPR, 0, OprCode.NEG.value, node.line)
            case UnaryOperation(operator="NE"):
                # TAKJAK is 1 / 0, so NE x is x == 0
                self._expression(node.operand)
                self._emit(Op.LIT, 0, 0, node.line)
                self._emit(Op.OPR, 0, OprCode.EQ.value, node.line)
            case BinaryOperation():
                self._binary(node)
            case Ternary():
                self._ternary(node)
            case _:
                raise AssertionError(f"unknown expression node: {node}")

    def _string(self, node: String) -> None:
        """KECY literal: write the text into its cells in the main record, push its address.

        Each distinct text gets its cells once. The text is written at the place where the
        literal is used, because a function using it may run before the main block reaches
        any other use of the same text.
        """
        address = self.strings.get(node.value)
        if address is None:
            address = self._allocate_static(len(node.value) + 1)
            self.strings[node.value] = address
        level = self.depth - MAIN_DEPTH
        # ponytail: the text is written again on every evaluation (same cells, same codes),
        # an init section at the program start would write each text only once
        cells = [len(node.value), *(ord(character) for character in node.value)]
        for offset, code in enumerate(cells):
            self._emit(Op.LIT, 0, code, node.line)
            self._emit(Op.STO, level, address + offset, node.line)
        self._emit(Op.LIT, 0, address, node.line)  # main record at 0: address = stack index

    def _binary(self, node: BinaryOperation) -> None:
        """Both operands are always computed, A and NEBO have no short-circuit evaluation."""
        self._expression(node.left)
        self._expression(node.right)
        match node.operator:
            case "A":
                # 1 * 1 is the only product that is 1
                self._emit(Op.OPR, 0, OprCode.MUL.value, node.line)
            case "NEBO":
                # the sum is 0, 1 or 2, comparing it with 0 gives back 1 / 0
                self._emit(Op.OPR, 0, OprCode.ADD.value, node.line)
                self._emit(Op.LIT, 0, 0, node.line)
                self._emit(Op.OPR, 0, OprCode.NE.value, node.line)
            case operator:
                self._emit(Op.OPR, 0, OPERATIONS[operator].value, node.line)

    def _ternary(self, node: Ternary) -> None:
        """PAKLIZE (c) a JINAC b:  c, JMC else, a, JMP end, else: b, end."""
        self._expression(node.condition)
        else_jump = self._emit(Op.JMC, 0, 0, node.line)
        self._expression(node.then_value)
        end_jump = self._emit(Op.JMP, 0, 0, node.line)
        self._patch(else_jump, self._here())
        self._expression(node.else_value)
        self._patch(end_jump, self._here())

    def _call(self, node: Call, keep_result: bool) -> None:
        """Call by the convention in architektura.md (Paměť a volání):

            INT 0 1    cell for the result, only for a function
            arguments  pushed in order
            CAL        level = depth of the caller, functions are declared in the main block
            INT 0 -n   drop the arguments, and the result too when nobody uses it
        """
        info = self._lookup(node.name)
        assert isinstance(info, FunctionInfo), f"{node.name} is not a function"
        if info.has_result:
            self._emit(Op.INT, 0, 1, node.line)
        for argument in node.arguments:
            self._expression(argument)
        self._emit(Op.CAL, self.depth - MAIN_DEPTH, info.address, node.line)
        dropped = info.parameter_count
        if info.has_result and not keep_result:
            dropped += 1
        if dropped > 0:
            self._emit(Op.INT, 0, -dropped, node.line)


def generate(program: Program) -> list[Instruction]:
    """Shortcut for Generator().generate(program)."""
    return Generator().generate(program)
