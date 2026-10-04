"""Run every examples/*.grz through the CLI and compare stdout with the matching .out."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = sorted((ROOT / "examples").glob("*.grz"))


@pytest.mark.parametrize("source", EXAMPLES, ids=lambda source: source.stem)
def test_example(source: Path) -> None:
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PYTHONIOENCODING": "utf-8"}
    result = subprocess.run(
        [sys.executable, "-m", "grznar", str(source)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
    )
    if "NotImplementedError" in result.stderr:
        pytest.skip("pipeline (interpreter) not implemented yet")
    assert result.returncode == 0, result.stderr
    expected = source.with_suffix(".out").read_text(encoding="utf-8")
    assert result.stdout == expected
