"""Run every examples/*.grz through the CLI and compare stdout with the matching .out.

Each example runs twice, with and without --bez-optimalizace, and both runs must print
exactly the expected output.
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
    result = subprocess.run(
        [sys.executable, "-m", "grznar", str(source), *switches],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )
    assert result.returncode == 0, result.stderr
    expected = source.with_suffix(".out").read_text(encoding="utf-8")
    assert result.stdout == expected
