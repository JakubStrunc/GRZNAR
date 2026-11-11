"""Hand-built AST for every program in examples/, keyed by the file name without .grz.

Written by hand from the source, not copied from the parser, so a parser test can compare
its output with it. Positions follow the convention in ast_nodes.py (first token,
operator for binary and unary operations).
"""

from grznar.analysis.ast_nodes import (
    Assignment,
    BinaryOperation,
    Block,
    Boolean,
    BreakStatement,
    Call,
    ConstantDeclaration,
    DataType,
    DoStatement,
    ForStatement,
    FunctionDeclaration,
    IfStatement,
    Number,
    Parameter,
    PrintStatement,
    Program,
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

CYKLY = Program(
    [
        # KILA i = jedna TECKA
        VariableDeclaration(
            DataType.INT,
            [VariableInit("i", Number(1, line=5, column=10), line=5, column=6)],
            line=5,
            column=1,
        ),
        # KILA soucet = nula TECKA
        VariableDeclaration(
            DataType.INT,
            [VariableInit("soucet", Number(0, line=6, column=15), line=6, column=6)],
            line=6,
            column=1,
        ),
        # KILA r, s, n TECKA
        VariableDeclaration(
            DataType.INT,
            [
                VariableInit("r", None, line=7, column=6),
                VariableInit("s", None, line=7, column=9),
                VariableInit("n", None, line=7, column=12),
            ],
            line=7,
            column=1,
        ),
        # DOKAVAD (i <= deset) { ... }
        WhileStatement(
            BinaryOperation(
                "<=",
                Variable("i", line=10, column=10),
                Number(10, line=10, column=15),
                line=10,
                column=12,
            ),
            Block(
                [
                    Assignment(
                        ["soucet"],
                        BinaryOperation(
                            "+",
                            Variable("soucet", line=11, column=14),
                            Variable("i", line=11, column=23),
                            line=11,
                            column=21,
                        ),
                        line=11,
                        column=5,
                    ),
                    Assignment(
                        ["i"],
                        BinaryOperation(
                            "+",
                            Variable("i", line=12, column=9),
                            Number(1, line=12, column=13),
                            line=12,
                            column=11,
                        ),
                        line=12,
                        column=5,
                    ),
                ],
                line=10,
                column=22,
            ),
            line=10,
            column=1,
        ),
        # ZARVI(soucet) TECKA
        PrintStatement([Variable("soucet", line=14, column=7)], line=14, column=1),
        # SERIE i = pet DO jedna PO -jedna { ... }
        ForStatement(
            "i",
            Number(5, line=17, column=11),
            Number(1, line=17, column=18),
            -1,
            Block(
                [PrintStatement([Variable("i", line=18, column=11)], line=18, column=5)],
                line=17,
                column=34,
            ),
            line=17,
            column=1,
        ),
        # SERIE r = jedna DO tri { SERIE s = jedna DO tri { ... } }
        ForStatement(
            "r",
            Number(1, line=22, column=11),
            Number(3, line=22, column=20),
            1,
            Block(
                [
                    ForStatement(
                        "s",
                        Number(1, line=23, column=15),
                        Number(3, line=23, column=24),
                        1,
                        Block(
                            [
                                IfStatement(
                                    BinaryOperation(
                                        ">",
                                        Variable("s", line=24, column=18),
                                        Variable("r", line=24, column=22),
                                        line=24,
                                        column=20,
                                    ),
                                    Block([BreakStatement(line=25, column=13)], line=24, column=25),
                                    None,
                                    line=24,
                                    column=9,
                                ),
                                PrintStatement(
                                    [
                                        Variable("r", line=27, column=15),
                                        Variable("s", line=27, column=18),
                                    ],
                                    line=27,
                                    column=9,
                                ),
                            ],
                            line=23,
                            column=28,
                        ),
                        line=23,
                        column=5,
                    ),
                ],
                line=22,
                column=24,
            ),
            line=22,
            column=1,
        ),
        # n = sto TECKA
        Assignment(["n"], Number(100, line=32, column=5), line=32, column=1),
        # MAKEJ { ... } DOKAVAD (n > nula) TECKA
        DoStatement(
            Block(
                [
                    PrintStatement([Variable("n", line=34, column=11)], line=34, column=5),
                    Assignment(
                        ["n"],
                        BinaryOperation(
                            "/",
                            Variable("n", line=35, column=9),
                            Number(3, line=35, column=13),
                            line=35,
                            column=11,
                        ),
                        line=35,
                        column=5,
                    ),
                ],
                line=33,
                column=7,
            ),
            BinaryOperation(
                ">",
                Variable("n", line=36, column=12),
                Number(0, line=36, column=16),
                line=36,
                column=14,
            ),
            False,
            line=33,
            column=1,
        ),
    ],
    line=3,
    column=1,
)


def _print_factorial(argument: Number | Variable, line: int) -> PrintStatement:
    """ZARVI(faktorial(<argument>)) TECKA on lines 13 to 16, all with the same layout."""
    return PrintStatement(
        [Call("faktorial", [argument], line=line, column=7)], line=line, column=1
    )


FAKTORIAL = Program(
    [
        # PR KILA MAX = sest TECKA
        ConstantDeclaration(
            DataType.INT, "MAX", Number(6, line=4, column=15), line=4, column=1
        ),
        # CVIK KILA faktorial(KILA n) { ... }
        FunctionDeclaration(
            DataType.INT,
            "faktorial",
            [Parameter(DataType.INT, "n", line=6, column=21)],
            Block(
                [
                    IfStatement(
                        BinaryOperation(
                            "<=",
                            Variable("n", line=7, column=14),
                            Number(1, line=7, column=19),
                            line=7,
                            column=16,
                        ),
                        Block(
                            [ReturnStatement(Number(1, line=8, column=14), line=8, column=9)],
                            line=7,
                            column=26,
                        ),
                        None,
                        line=7,
                        column=5,
                    ),
                    # VPAL n * faktorial(n - jedna) TECKA
                    ReturnStatement(
                        BinaryOperation(
                            "*",
                            Variable("n", line=10, column=10),
                            Call(
                                "faktorial",
                                [
                                    BinaryOperation(
                                        "-",
                                        Variable("n", line=10, column=24),
                                        Number(1, line=10, column=28),
                                        line=10,
                                        column=26,
                                    )
                                ],
                                line=10,
                                column=14,
                            ),
                            line=10,
                            column=12,
                        ),
                        line=10,
                        column=5,
                    ),
                ],
                line=6,
                column=29,
            ),
            line=6,
            column=1,
        ),
        _print_factorial(Number(0, line=13, column=17), 13),
        _print_factorial(Number(5, line=14, column=17), 14),
        _print_factorial(Variable("MAX", line=15, column=17), 15),
        _print_factorial(Number(10, line=16, column=17), 16),
    ],
    line=2,
    column=1,
)

VETVENI = Program(
    [
        # KILA vaha = osmdesat TECKA
        VariableDeclaration(
            DataType.INT,
            [VariableInit("vaha", Number(80, line=5, column=13), line=5, column=6)],
            line=5,
            column=1,
        ),
        # KILA bench = sto dvacet TECKA
        VariableDeclaration(
            DataType.INT,
            [VariableInit("bench", Number(120, line=6, column=14), line=6, column=6)],
            line=6,
            column=1,
        ),
        # TAKJAK silnej = bench >= vaha TECKA
        VariableDeclaration(
            DataType.BOOL,
            [
                VariableInit(
                    "silnej",
                    BinaryOperation(
                        ">=",
                        Variable("bench", line=7, column=17),
                        Variable("vaha", line=7, column=26),
                        line=7,
                        column=23,
                    ),
                    line=7,
                    column=8,
                )
            ],
            line=7,
            column=1,
        ),
        # TAKJAK linej = NESMYSL TECKA
        VariableDeclaration(
            DataType.BOOL,
            [VariableInit("linej", Boolean(False, line=8, column=16), line=8, column=8)],
            line=8,
            column=1,
        ),
        # KILA vic TECKA
        VariableDeclaration(
            DataType.INT, [VariableInit("vic", None, line=9, column=6)], line=9, column=1
        ),
        # PAKLIZE (silnej A NE linej) { ... } JINAC { ... }
        IfStatement(
            BinaryOperation(
                "A",
                Variable("silnej", line=11, column=10),
                UnaryOperation("NE", Variable("linej", line=11, column=22), line=11, column=19),
                line=11,
                column=17,
            ),
            Block(
                [PrintStatement([String("makáč", line=12, column=11)], line=12, column=5)],
                line=11,
                column=29,
            ),
            Block(
                [PrintStatement([String("kuře", line=14, column=11)], line=14, column=5)],
                line=13,
                column=9,
            ),
            line=11,
            column=1,
        ),
        # PAKLIZE (bench < sto) { ... } JINAC PAKLIZE (bench < sto padesat) { ... } JINAC { ... }
        IfStatement(
            BinaryOperation(
                "<",
                Variable("bench", line=17, column=10),
                Number(100, line=17, column=18),
                line=17,
                column=16,
            ),
            Block(
                [PrintStatement([String("začátečník", line=18, column=11)], line=18, column=5)],
                line=17,
                column=23,
            ),
            IfStatement(
                BinaryOperation(
                    "<",
                    Variable("bench", line=19, column=18),
                    Number(150, line=19, column=26),
                    line=19,
                    column=24,
                ),
                Block(
                    [PrintStatement([String("pokročilý", line=20, column=11)], line=20, column=5)],
                    line=19,
                    column=39,
                ),
                Block(
                    [PrintStatement([String("profík", line=22, column=11)], line=22, column=5)],
                    line=21,
                    column=9,
                ),
                line=19,
                column=9,
            ),
            line=17,
            column=1,
        ),
        # ZARVI(silnej, linej) TECKA
        PrintStatement(
            [Variable("silnej", line=25, column=7), Variable("linej", line=25, column=15)],
            line=25,
            column=1,
        ),
        # ZARVI(linej NEBO bench == nula) TECKA
        PrintStatement(
            [
                BinaryOperation(
                    "NEBO",
                    Variable("linej", line=26, column=7),
                    BinaryOperation(
                        "==",
                        Variable("bench", line=26, column=18),
                        Number(0, line=26, column=27),
                        line=26,
                        column=24,
                    ),
                    line=26,
                    column=13,
                )
            ],
            line=26,
            column=1,
        ),
        # ZARVI(NE (vaha != osmdesat)) TECKA
        PrintStatement(
            [
                UnaryOperation(
                    "NE",
                    BinaryOperation(
                        "!=",
                        Variable("vaha", line=27, column=11),
                        Number(80, line=27, column=19),
                        line=27,
                        column=16,
                    ),
                    line=27,
                    column=7,
                )
            ],
            line=27,
            column=1,
        ),
        # vic = PAKLIZE (vaha > bench) vaha JINAC bench TECKA
        Assignment(
            ["vic"],
            Ternary(
                BinaryOperation(
                    ">",
                    Variable("vaha", line=29, column=16),
                    Variable("bench", line=29, column=23),
                    line=29,
                    column=21,
                ),
                Variable("vaha", line=29, column=30),
                Variable("bench", line=29, column=41),
                line=29,
                column=7,
            ),
            line=29,
            column=1,
        ),
        # ZARVI(vic) TECKA
        PrintStatement([Variable("vic", line=30, column=7)], line=30, column=1),
        # COPAK (bench / sto) { DYZ nula: ... DYZ jedna: ... VOSTATNI: ... }
        SwitchStatement(
            BinaryOperation(
                "/",
                Variable("bench", line=32, column=8),
                Number(100, line=32, column=16),
                line=32,
                column=14,
            ),
            [
                SwitchCase(
                    Number(0, line=33, column=9),
                    [PrintStatement([String("nic", line=33, column=21)], line=33, column=15)],
                    line=33,
                    column=5,
                ),
                SwitchCase(
                    Number(1, line=34, column=9),
                    [PrintStatement([String("stovka", line=34, column=22)], line=34, column=16)],
                    line=34,
                    column=5,
                ),
            ],
            [PrintStatement([String("víc než stovka", line=35, column=21)], line=35, column=15)],
            line=32,
            column=1,
        ),
    ],
    line=3,
    column=1,
)

AST_EXAMPLES: dict[str, Program] = {
    "cykly": CYKLY,
    "faktorial": FAKTORIAL,
    "vetveni": VETVENI,
}
