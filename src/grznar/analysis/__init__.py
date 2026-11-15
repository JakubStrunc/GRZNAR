"""Analysis part of the compiler: from source text to a checked AST.

Role: analysis package (lexer -> parser -> semantics), see docs/architektura.md.
Input: nothing, the subpackage only groups the analysis modules.
Output: nothing, cli.py imports the modules directly.
Responsible for:
    - grouping lexer.py, lexer_words.py, tokens.py, parser.py, ast_nodes.py, symbol_table.py,
      semantics.py
Not responsible for:
    - optimization and code generation (synthesis/)
    - running the phases (cli.py)
"""
