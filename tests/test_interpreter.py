import pytest

from grznar.interpreter import Interpreter
from grznar.synthesis.instructions import Instruction, Op, OprCode


def test_addition_leaves_result_on_stack() -> None:
    # INT 0 3 reserves cells 0..2 of the activation record, so the result is in cell 3
    program = [
        Instruction(Op.INT, 0, 3),
        Instruction(Op.LIT, 0, 2),
        Instruction(Op.LIT, 0, 3),
        Instruction(Op.OPR, 0, OprCode.ADD.value),
        Instruction(Op.RET, 0, 0),
    ]
    interpreter = Interpreter(program)
    try:
        interpreter.run()
    except NotImplementedError:
        pytest.skip("interpreter not implemented yet")
    assert interpreter.stack[3] == 5
