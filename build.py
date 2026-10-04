"""Build a standalone dist/grznar.exe with Nuitka (onefile). Runs on Windows only."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> int:
    if sys.platform != "win32":
        print("build.py běží jen na Windows. Jinde použij workflow build-exe.yml.")
        return 1
    command = [
        sys.executable, "-m", "nuitka",
        "--onefile",
        "--assume-yes-for-downloads",
        "--output-dir=dist",
        "--output-filename=grznar.exe",
        str(ROOT / "src" / "grznar" / "__main__.py"),
    ]
    # Nuitka must find the grznar package even when it is not installed
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    return subprocess.run(command, cwd=ROOT, env=env).returncode


if __name__ == "__main__":
    raise SystemExit(main())
