"""Entry point for `python -m grznar` and for the Nuitka exe build.

Role: program entry point, see docs/architektura.md (Moduly).
Input: command line arguments from the operating system.
Output: process exit code returned by cli.main().
Responsible for:
    - calling cli.main() and passing its result to SystemExit
Not responsible for:
    - parsing arguments and running the phases (cli.py)
"""

from grznar.cli import main

raise SystemExit(main())
