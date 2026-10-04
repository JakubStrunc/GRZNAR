"""Root package of the Grznar++ to PL/0 compiler with its own interpreter.

Role: package root, see docs/architektura.md (Přehled).
Input: nothing, the package is imported by __main__.py, cli.py and the tests.
Output: `__version__`.
Responsible for:
    - marking src/grznar as a package
    - holding the package version
Not responsible for:
    - any compiler logic (analysis/, synthesis/, interpreter.py)
"""

__version__ = "0.1.0"
