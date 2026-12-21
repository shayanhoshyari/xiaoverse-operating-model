# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Type-check PEP 723 scripts in their own environments.

Usage: ty-script FILE...
Set TY to override the ty command, for example TY="uvx ty@1.5.0".
"""

import os
import subprocess
import sys


def check_script(file: str, ty: list[str]) -> bool:
    try:
        with open(file, encoding="utf-8", errors="replace", newline="\n") as source:
            has_header = any(line.rstrip("\n") == "# /// script" for line in source)
    except OSError:
        has_header = False
    if not has_header:
        print(f"{file}: no PEP 723 script header", file=sys.stderr)
        return False

    try:
        subprocess.run(["uv", "sync", "--quiet", "--script", file], check=True)
        python = subprocess.check_output(
            ["uv", "python", "find", "--script", file], stderr=subprocess.DEVNULL, text=True
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        print(f"{file}: could not build its environment", file=sys.stderr)
        return False

    try:
        return (
            subprocess.run(
                [*ty, "check", "--python", python, "--extra-search-path", os.path.dirname(file) or ".", file]
            ).returncode
            == 0
        )
    except OSError as error:
        print(f"{file}: {error}", file=sys.stderr)
        return False


def main(files: list[str]) -> int:
    ty = (os.environ.get("TY") or "ty").split()
    status = 0
    for file in files:
        if not check_script(file, ty):
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
