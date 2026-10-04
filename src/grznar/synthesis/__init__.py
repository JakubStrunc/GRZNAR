"""Synthesis part of the compiler: from a checked AST to PL/0 instructions.

Role: synthesis package (optimizer -> generator), see docs/architektura.md.
Input: nothing, the subpackage only groups the synthesis modules.
Output: nothing, cli.py imports the modules directly.
Responsible for:
    - grouping optimizer.py, instructions.py, generator.py
Not responsible for:
    - checking the program (analysis/)
    - executing instructions (interpreter.py)
"""
