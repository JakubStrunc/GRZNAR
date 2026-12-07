"""Hand-built AST for every program in examples/, keyed by the file name without .grz.

Written by hand from the source, not copied from the parser, so a parser test can compare
its output with it. Positions follow the convention in ast_nodes.py (first token,
operator for binary and unary operations). `data_type` of expressions is filled in as if
semantics.py had already run; the parser alone leaves it None.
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

INT = DataType.INT
BOOL = DataType.BOOL
STRING = DataType.STRING

LOOPS_AST = Program(
    [
        # KILA i = jedna TECKA
        VariableDeclaration(
            INT,
            [VariableInit("i", Number(1, line=5, column=10, data_type=INT), line=5, column=6)],
            line=5,
            column=1,
        ),
        # KILA soucet = nula TECKA
        VariableDeclaration(
            INT,
            [
                VariableInit(
                    "soucet", Number(0, line=6, column=15, data_type=INT), line=6, column=6
                )
            ],
            line=6,
            column=1,
        ),
        # KILA r, s, n TECKA
        VariableDeclaration(
            INT,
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
                Variable("i", line=10, column=10, data_type=INT),
                Number(10, line=10, column=15, data_type=INT),
                line=10,
                column=12,
                data_type=BOOL,
            ),
            Block(
                [
                    Assignment(
                        [Variable("soucet", line=11, column=5, data_type=INT)],
                        BinaryOperation(
                            "+",
                            Variable("soucet", line=11, column=14, data_type=INT),
                            Variable("i", line=11, column=23, data_type=INT),
                            line=11,
                            column=21,
                            data_type=INT,
                        ),
                        line=11,
                        column=5,
                    ),
                    Assignment(
                        [Variable("i", line=12, column=5, data_type=INT)],
                        BinaryOperation(
                            "+",
                            Variable("i", line=12, column=9, data_type=INT),
                            Number(1, line=12, column=13, data_type=INT),
                            line=12,
                            column=11,
                            data_type=INT,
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
        PrintStatement(
            [Variable("soucet", line=14, column=7, data_type=INT)], line=14, column=1
        ),
        # SERIE i = pet DO jedna PO -jedna { ... }
        ForStatement(
            Variable("i", line=17, column=7, data_type=INT),
            Number(5, line=17, column=11, data_type=INT),
            Number(1, line=17, column=18, data_type=INT),
            -1,
            Block(
                [
                    PrintStatement(
                        [Variable("i", line=18, column=11, data_type=INT)], line=18, column=5
                    )
                ],
                line=17,
                column=34,
            ),
            line=17,
            column=1,
        ),
        # SERIE r = jedna DO tri { SERIE s = jedna DO tri { ... } }
        ForStatement(
            Variable("r", line=22, column=7, data_type=INT),
            Number(1, line=22, column=11, data_type=INT),
            Number(3, line=22, column=20, data_type=INT),
            1,
            Block(
                [
                    ForStatement(
                        Variable("s", line=23, column=11, data_type=INT),
                        Number(1, line=23, column=15, data_type=INT),
                        Number(3, line=23, column=24, data_type=INT),
                        1,
                        Block(
                            [
                                IfStatement(
                                    BinaryOperation(
                                        ">",
                                        Variable("s", line=24, column=18, data_type=INT),
                                        Variable("r", line=24, column=22, data_type=INT),
                                        line=24,
                                        column=20,
                                        data_type=BOOL,
                                    ),
                                    Block([BreakStatement(line=25, column=13)], line=24, column=25),
                                    None,
                                    line=24,
                                    column=9,
                                ),
                                PrintStatement(
                                    [
                                        Variable("r", line=27, column=15, data_type=INT),
                                        Variable("s", line=27, column=18, data_type=INT),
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
        Assignment(
            [Variable("n", line=32, column=1, data_type=INT)],
            Number(100, line=32, column=5, data_type=INT),
            line=32,
            column=1,
        ),
        # MAKEJ { ... } DOKAVAD (n > nula) TECKA
        DoStatement(
            Block(
                [
                    PrintStatement(
                        [Variable("n", line=34, column=11, data_type=INT)], line=34, column=5
                    ),
                    Assignment(
                        [Variable("n", line=35, column=5, data_type=INT)],
                        BinaryOperation(
                            "/",
                            Variable("n", line=35, column=9, data_type=INT),
                            Number(3, line=35, column=13, data_type=INT),
                            line=35,
                            column=11,
                            data_type=INT,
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
                Variable("n", line=36, column=12, data_type=INT),
                Number(0, line=36, column=16, data_type=INT),
                line=36,
                column=14,
                data_type=BOOL,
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
        [Call("faktorial", [argument], line=line, column=7, data_type=INT)],
        line=line,
        column=1,
    )


FACTORIAL_AST = Program(
    [
        # PR KILA MAX = sest TECKA
        ConstantDeclaration(
            INT, "MAX", Number(6, line=4, column=15, data_type=INT), line=4, column=1
        ),
        # CVIK KILA faktorial(KILA n) { ... }
        FunctionDeclaration(
            INT,
            "faktorial",
            [Parameter(INT, "n", line=6, column=21)],
            Block(
                [
                    IfStatement(
                        BinaryOperation(
                            "<=",
                            Variable("n", line=7, column=14, data_type=INT),
                            Number(1, line=7, column=19, data_type=INT),
                            line=7,
                            column=16,
                            data_type=BOOL,
                        ),
                        Block(
                            [
                                ReturnStatement(
                                    Number(1, line=8, column=14, data_type=INT), line=8, column=9
                                )
                            ],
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
                            Variable("n", line=10, column=10, data_type=INT),
                            Call(
                                "faktorial",
                                [
                                    BinaryOperation(
                                        "-",
                                        Variable("n", line=10, column=24, data_type=INT),
                                        Number(1, line=10, column=28, data_type=INT),
                                        line=10,
                                        column=26,
                                        data_type=INT,
                                    )
                                ],
                                line=10,
                                column=14,
                                data_type=INT,
                            ),
                            line=10,
                            column=12,
                            data_type=INT,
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
        _print_factorial(Number(0, line=13, column=17, data_type=INT), 13),
        _print_factorial(Number(5, line=14, column=17, data_type=INT), 14),
        _print_factorial(Variable("MAX", line=15, column=17, data_type=INT), 15),
        _print_factorial(Number(10, line=16, column=17, data_type=INT), 16),
    ],
    line=2,
    column=1,
)

BRANCHING_AST = Program(
    [
        # KILA vaha = osmdesat TECKA
        VariableDeclaration(
            INT,
            [
                VariableInit(
                    "vaha", Number(80, line=5, column=13, data_type=INT), line=5, column=6
                )
            ],
            line=5,
            column=1,
        ),
        # KILA bench = sto dvacet TECKA
        VariableDeclaration(
            INT,
            [
                VariableInit(
                    "bench", Number(120, line=6, column=14, data_type=INT), line=6, column=6
                )
            ],
            line=6,
            column=1,
        ),
        # TAKJAK silnej = bench >= vaha TECKA
        VariableDeclaration(
            BOOL,
            [
                VariableInit(
                    "silnej",
                    BinaryOperation(
                        ">=",
                        Variable("bench", line=7, column=17, data_type=INT),
                        Variable("vaha", line=7, column=26, data_type=INT),
                        line=7,
                        column=23,
                        data_type=BOOL,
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
            BOOL,
            [
                VariableInit(
                    "linej", Boolean(False, line=8, column=16, data_type=BOOL), line=8, column=8
                )
            ],
            line=8,
            column=1,
        ),
        # KILA vic TECKA
        VariableDeclaration(INT, [VariableInit("vic", None, line=9, column=6)], line=9, column=1),
        # PAKLIZE (silnej A NE linej) { ... } JINAC { ... }
        IfStatement(
            BinaryOperation(
                "A",
                Variable("silnej", line=11, column=10, data_type=BOOL),
                UnaryOperation(
                    "NE",
                    Variable("linej", line=11, column=22, data_type=BOOL),
                    line=11,
                    column=19,
                    data_type=BOOL,
                ),
                line=11,
                column=17,
                data_type=BOOL,
            ),
            Block(
                [
                    PrintStatement(
                        [String("makáč", line=12, column=11, data_type=STRING)], line=12, column=5
                    )
                ],
                line=11,
                column=29,
            ),
            Block(
                [
                    PrintStatement(
                        [String("kuře", line=14, column=11, data_type=STRING)], line=14, column=5
                    )
                ],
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
                Variable("bench", line=17, column=10, data_type=INT),
                Number(100, line=17, column=18, data_type=INT),
                line=17,
                column=16,
                data_type=BOOL,
            ),
            Block(
                [
                    PrintStatement(
                        [String("začátečník", line=18, column=11, data_type=STRING)],
                        line=18,
                        column=5,
                    )
                ],
                line=17,
                column=23,
            ),
            IfStatement(
                BinaryOperation(
                    "<",
                    Variable("bench", line=19, column=18, data_type=INT),
                    Number(150, line=19, column=26, data_type=INT),
                    line=19,
                    column=24,
                    data_type=BOOL,
                ),
                Block(
                    [
                        PrintStatement(
                            [String("pokročilý", line=20, column=11, data_type=STRING)],
                            line=20,
                            column=5,
                        )
                    ],
                    line=19,
                    column=39,
                ),
                Block(
                    [
                        PrintStatement(
                            [String("profík", line=22, column=11, data_type=STRING)],
                            line=22,
                            column=5,
                        )
                    ],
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
            [
                Variable("silnej", line=25, column=7, data_type=BOOL),
                Variable("linej", line=25, column=15, data_type=BOOL),
            ],
            line=25,
            column=1,
        ),
        # ZARVI(linej NEBO bench == nula) TECKA
        PrintStatement(
            [
                BinaryOperation(
                    "NEBO",
                    Variable("linej", line=26, column=7, data_type=BOOL),
                    BinaryOperation(
                        "==",
                        Variable("bench", line=26, column=18, data_type=INT),
                        Number(0, line=26, column=27, data_type=INT),
                        line=26,
                        column=24,
                        data_type=BOOL,
                    ),
                    line=26,
                    column=13,
                    data_type=BOOL,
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
                        Variable("vaha", line=27, column=11, data_type=INT),
                        Number(80, line=27, column=19, data_type=INT),
                        line=27,
                        column=16,
                        data_type=BOOL,
                    ),
                    line=27,
                    column=7,
                    data_type=BOOL,
                )
            ],
            line=27,
            column=1,
        ),
        # vic = PAKLIZE (vaha > bench) vaha JINAC bench TECKA
        Assignment(
            [Variable("vic", line=29, column=1, data_type=INT)],
            Ternary(
                BinaryOperation(
                    ">",
                    Variable("vaha", line=29, column=16, data_type=INT),
                    Variable("bench", line=29, column=23, data_type=INT),
                    line=29,
                    column=21,
                    data_type=BOOL,
                ),
                Variable("vaha", line=29, column=30, data_type=INT),
                Variable("bench", line=29, column=41, data_type=INT),
                line=29,
                column=7,
                data_type=INT,
            ),
            line=29,
            column=1,
        ),
        # ZARVI(vic) TECKA
        PrintStatement([Variable("vic", line=30, column=7, data_type=INT)], line=30, column=1),
        # COPAK (bench / sto) { DYZ nula: ... DYZ jedna: ... VOSTATNI: ... }
        SwitchStatement(
            BinaryOperation(
                "/",
                Variable("bench", line=32, column=8, data_type=INT),
                Number(100, line=32, column=16, data_type=INT),
                line=32,
                column=14,
                data_type=INT,
            ),
            [
                SwitchCase(
                    Number(0, line=33, column=9, data_type=INT),
                    [
                        PrintStatement(
                            [String("nic", line=33, column=21, data_type=STRING)],
                            line=33,
                            column=15,
                        )
                    ],
                    line=33,
                    column=5,
                ),
                SwitchCase(
                    Number(1, line=34, column=9, data_type=INT),
                    [
                        PrintStatement(
                            [String("stovka", line=34, column=22, data_type=STRING)],
                            line=34,
                            column=16,
                        )
                    ],
                    line=34,
                    column=5,
                ),
            ],
            [
                PrintStatement(
                    [String("víc než stovka", line=35, column=21, data_type=STRING)],
                    line=35,
                    column=15,
                )
            ],
            line=32,
            column=1,
        ),
    ],
    line=3,
    column=1,
)

STRINGS_AST = Program(
    [
        # KECY hlaska = "Ahoj, makáči!" TECKA
        VariableDeclaration(
            STRING,
            [
                VariableInit(
                    "hlaska",
                    String("Ahoj, makáči!", line=3, column=15, data_type=STRING),
                    line=3,
                    column=6,
                )
            ],
            line=3,
            column=1,
        ),
        PrintStatement([Variable("hlaska", line=4, column=7, data_type=STRING)], line=4, column=1),
        # hlaska = "Hotovo" TECKA
        Assignment(
            [Variable("hlaska", line=5, column=1, data_type=STRING)],
            String("Hotovo", line=5, column=10, data_type=STRING),
            line=5,
            column=1,
        ),
        PrintStatement([Variable("hlaska", line=6, column=7, data_type=STRING)], line=6, column=1),
        # KECY zaloha TECKA
        VariableDeclaration(
            STRING, [VariableInit("zaloha", None, line=7, column=6)], line=7, column=1
        ),
        # zaloha = hlaska TECKA
        Assignment(
            [Variable("zaloha", line=8, column=1, data_type=STRING)],
            Variable("hlaska", line=8, column=10, data_type=STRING),
            line=8,
            column=1,
        ),
        # hlaska = "delší text než předtím" TECKA
        Assignment(
            [Variable("hlaska", line=9, column=1, data_type=STRING)],
            String("delší text než předtím", line=9, column=10, data_type=STRING),
            line=9,
            column=1,
        ),
        # ZARVI(hlaska, "/", zaloha) TECKA
        PrintStatement(
            [
                Variable("hlaska", line=10, column=7, data_type=STRING),
                String("/", line=10, column=15, data_type=STRING),
                Variable("zaloha", line=10, column=20, data_type=STRING),
            ],
            line=10,
            column=1,
        ),
        # CVIK KECY vyber(TAKJAK silnej, KECY jinak) { VPAL PAKLIZE ... TECKA }
        FunctionDeclaration(
            STRING,
            "vyber",
            [
                Parameter(BOOL, "silnej", line=11, column=17),
                Parameter(STRING, "jinak", line=11, column=32),
            ],
            Block(
                [
                    ReturnStatement(
                        Ternary(
                            Variable("silnej", line=12, column=19, data_type=BOOL),
                            String("makáč", line=12, column=27, data_type=STRING),
                            Variable("jinak", line=12, column=41, data_type=STRING),
                            line=12,
                            column=10,
                            data_type=STRING,
                        ),
                        line=12,
                        column=5,
                    )
                ],
                line=11,
                column=44,
            ),
            line=11,
            column=1,
        ),
        # ZARVI(vyber(JO, "kuře"), vyber(NESMYSL, zaloha)) TECKA
        PrintStatement(
            [
                Call(
                    "vyber",
                    [
                        Boolean(True, line=14, column=13, data_type=BOOL),
                        String("kuře", line=14, column=17, data_type=STRING),
                    ],
                    line=14,
                    column=7,
                    data_type=STRING,
                ),
                Call(
                    "vyber",
                    [
                        Boolean(False, line=14, column=32, data_type=BOOL),
                        Variable("zaloha", line=14, column=41, data_type=STRING),
                    ],
                    line=14,
                    column=26,
                    data_type=STRING,
                ),
            ],
            line=14,
            column=1,
        ),
    ],
    line=1,
    column=1,
)

AST_EXAMPLES: dict[str, Program] = {
    "cykly": LOOPS_AST,
    "faktorial": FACTORIAL_AST,
    "kecy": STRINGS_AST,
    "vetveni": BRANCHING_AST,
}
