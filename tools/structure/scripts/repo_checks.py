# /// script
# requires-python = ">=3.13"
# dependencies = ["md-viewer"]
#
# [tool.uv.sources]
# md-viewer = { path = "../../md-viewer", editable = true }
# ///
"""Check the working tree; bin/repo-checks runs it. See tools/structure/DESIGN.md."""

import argparse
import os
import re
import subprocess
import sys
import tomllib
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path

from md_viewer import Link, link_problem, links_of

DESCRIPTION = "Check the working tree. See the xv-structure-check skill."
REPO = Path(__file__).resolve().parents[3]
SCRIPT_METADATA = re.compile(r"^# /// script\n((?:^#(?: .*|)\n)*?)^# ///$", re.MULTILINE)
LINT_TARGET = re.compile(r"^lint\s*:", re.MULTILINE)
NOT_CODE = {"skills", "mcp", "launchd"}  # tool subfolders that hold no code
Changed = set[Path] | None
Check = Callable[[list[Path], Changed, set[str]], list[str]]
CHECKS: dict[str, list[Check]] = {"always": [], "on-change": []}


def check(mode: str) -> Callable[[Check], Check]:
    def register(function: Check) -> Check:
        CHECKS[mode].append(function)
        return function

    return register


def nul_paths(data: bytes) -> set[Path]:
    return {Path(os.fsdecode(name)) for name in data.split(b"\0") if name}


def worktree_files() -> list[Path]:
    """The repo's own files. Git lists a submodule as one entry, so its contents are left to its own repo."""
    listed = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO,
    )
    return sorted(path for name in nul_paths(listed) if (path := REPO / name).is_file() and not path.is_symlink())


def in_project(path: Path) -> bool:
    parts = path.relative_to(REPO).parts
    return len(parts) >= 3 and parts[0] == "projects"


def touched_folders(changed: Changed, *groups: str) -> set[Path]:
    if changed is None:
        return {
            folder
            for group in groups
            for folder in (REPO / group).glob("*")
            if folder.is_dir() and not folder.is_symlink()
        }
    return {REPO.joinpath(*path.parts[:2]) for path in changed if len(path.parts) >= 3 and path.parts[0] in groups}


def repo_parts(path: Path) -> Iterable[Path]:
    return (part for part in (path, *path.parents) if part != REPO and part.is_relative_to(REPO))


def is_ignored(path: Path, ignore: set[str]) -> bool:
    return any(part.name in ignore or part.relative_to(REPO).as_posix() in ignore for part in repo_parts(path))


def guidance_problems(hook: bool) -> list[str]:
    command = REPO / "tools/agent-structure/bin/structure"
    result = subprocess.run(
        [command, "hook" if hook else "check"],
        cwd=REPO,
        env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if result.returncode:
        return [result.stdout.rstrip() or f"structure exited {result.returncode}"]
    return []


@cache
def manifest_entries(folder: Path) -> frozenset[str]:
    manifest = folder / "files.toml"
    if not manifest.is_file():
        return frozenset()
    return frozenset(tomllib.loads(manifest.read_text(encoding="utf-8")))


def in_manifest(path: Path) -> bool:
    """A binary folder's file that `google-tool files pull` would put back."""
    return any(path.relative_to(folder).as_posix() in manifest_entries(folder) for folder in repo_parts(path.parent))


def repo_link_problem(link: Link, ignore: set[str]) -> str | None:
    in_archive = False
    for parent in repo_parts(link.path):
        if parent.name == "tmp":
            return f"links into tmp/: {link.target}"
        if parent.name == "archive":
            if not link.source.is_relative_to(parent.parent):
                return f"links into another folder's archive/: {link.target}"
            in_archive = True
    if not link.path.exists() and in_manifest(link.path):
        return None
    if in_archive or not is_ignored(link.path, ignore):
        return link_problem(link)
    return None


def uv_source_problems(path: Path, text: str, ignore: set[str]) -> list[str]:
    if path.name == "pyproject.toml":
        metadata = text
    else:
        match = SCRIPT_METADATA.search(text)
        if match is None:
            return []
        metadata = "\n".join(line[2:] for line in match[1].splitlines())
    try:
        data = tomllib.loads(metadata)
    except tomllib.TOMLDecodeError as exc:
        return [f"{path.relative_to(REPO)}: {exc}"]
    problems = []
    for name, source in data.get("tool", {}).get("uv", {}).get("sources", {}).items():
        for spec in source if isinstance(source, list) else [source]:
            if isinstance(spec, dict) and "path" in spec:
                target = spec["path"]
                directory = (path.parent / target).resolve() if isinstance(target, str) else None
                if directory is None or (not is_ignored(directory, ignore) and not directory.is_dir()):
                    problems.append(f"{path.relative_to(REPO)}: {name}: missing uv source directory: {target}")
    return problems


def path_problems(files: Iterable[Path], ignore: set[str]) -> list[str]:
    problems = []
    for path in files:
        if is_ignored(path, ignore):
            continue
        if path.suffix.lower() == ".md":
            for link in links_of(path):
                if problem := repo_link_problem(link, ignore):
                    problems.append(f"{path.relative_to(REPO)}:{link.line}: {problem}")
        elif path.name == "pyproject.toml" or path.suffix in ("", ".py"):
            problems.extend(uv_source_problems(path, path.read_text(encoding="utf-8", errors="replace"), ignore))
    return problems


@check("always")
def paths(files: list[Path], changed: Changed, ignore: set[str]) -> list[str]:
    return path_problems((path for path in files if not in_project(path)), ignore)


@check("on-change")
def project_paths(files: list[Path], changed: Changed, ignore: set[str]) -> list[str]:
    projects = touched_folders(changed, "projects")
    return path_problems(
        (path for path in files if in_project(path) and REPO.joinpath(*path.relative_to(REPO).parts[:2]) in projects),
        ignore,
    )


def has_code(tool: Path, files: list[Path]) -> bool:
    return any(
        path.is_relative_to(tool) and path.suffix.lower() != ".md" and path.relative_to(tool).parts[0] not in NOT_CODE
        for path in files
    )


def run_lint(tool: Path) -> str | None:
    name = tool.relative_to(REPO)
    makefile = tool / "Makefile"
    if not makefile.is_file() or not LINT_TARGET.search(makefile.read_text(encoding="utf-8")):
        return f"{name}: a tool with code needs a check-only `make lint`"
    result = subprocess.run(
        ["make", "--no-print-directory", "lint"],
        cwd=tool,
        env={k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"},  # repo-checks' own environment
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )
    if result.returncode:
        return f"{result.stdout.rstrip()}\n{name}: make lint exited {result.returncode}"
    return None


@check("on-change")
def tool_lint(files: list[Path], changed: Changed, ignore: set[str]) -> list[str]:
    tools = sorted(
        tool
        for tool in touched_folders(changed, "tools")
        if tool.is_dir() and not tool.is_symlink() and has_code(tool, files)
    )
    with ThreadPoolExecutor() as pool:
        return [problem for problem in pool.map(run_lint, tools) if problem]


def main() -> int:
    parser = argparse.ArgumentParser(prog="repo-checks", description=DESCRIPTION)
    parser.add_argument("--hook", action="store_true", help="reconcile guidance and validate the Git index")
    parser.add_argument("--stdin", action="store_true", help="read NUL-separated paths from stdin")
    parser.add_argument(
        "paths",
        nargs="*",
        help="changed repo-relative paths (default: check every folder)",
    )
    args = parser.parse_args()
    if args.stdin and args.paths:
        parser.error("--stdin cannot be used with path arguments")
    changed = nul_paths(sys.stdin.buffer.read()) if args.stdin else ({Path(p) for p in args.paths} or None)
    try:
        files = worktree_files()
        config = tomllib.loads((REPO / "md-viewer.toml").read_text(encoding="utf-8"))
        ignore = {entry.strip("/") for entry in config.get("check", {}).get("ignore", [])}
        problems = guidance_problems(args.hook)
        problems.extend(
            problem
            for mode in ("always", "on-change")
            for run in CHECKS[mode]
            for problem in run(files, changed, ignore)
        )
    except (OSError, tomllib.TOMLDecodeError, subprocess.CalledProcessError) as exc:
        print(f"repo-checks: {exc}", file=sys.stderr)
        return 1
    for problem in problems:
        print(problem, file=sys.stderr)
    if problems:
        print(
            f"repo-checks: {len(problems)} problem(s); see the xv-structure-check skill",
            file=sys.stderr,
        )
    return int(bool(problems))


if __name__ == "__main__":
    sys.exit(main())
