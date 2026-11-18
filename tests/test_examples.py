"""Run every examples/*.grz through the CLI and compare stdout with the matching .out.

Each example runs twice, with and without --bez-optimalizace, and both runs must print
exactly the expected output. An example that reads input (SEZER) gets it from <name>.in,
the others get an empty input, so a test never waits for the keyboard.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = sorted((ROOT / "examples").glob("*.grz"))


@pytest.mark.parametrize("switches", [[], ["--bez-optimalizace"]], ids=["opt", "bez-opt"])
@pytest.mark.parametrize("source", EXAMPLES, ids=lambda source: source.stem)
def test_example(source: Path, switches: list[str]) -> None:
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"}
    input_file = source.with_suffix(".in")
    stdin = input_file.read_text(encoding="utf-8") if input_file.exists() else ""
    result = subprocess.run(
        [sys.executable, "-m", "grznar", str(source), *switches],
        input=stdin,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )
    assert result.returncode == 0, result.stderr
    expected = source.with_suffix(".out").read_text(encoding="utf-8")
    assert result.stdout == expected
