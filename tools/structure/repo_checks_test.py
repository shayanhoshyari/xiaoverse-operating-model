"""Exercise repo-checks and its Git hook in disposable repositories."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

STRUCTURE = Path(__file__).resolve().parent
CHECKER = "tools/structure/bin/repo-checks"
HOOK = "tools/structure/git-hooks/pre-commit"


def run(repo, *command, check=False, **kwargs):
    return subprocess.run(
        command, cwd=repo, capture_output=True, text=True, check=check, **kwargs
    )


def write(repo, name, text):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


@pytest.fixture
def repo(tmp_path):
    run(tmp_path, "git", "init", "-q", check=True)
    for name in [CHECKER, HOOK]:
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(STRUCTURE.parents[1] / name, dst)
    (tmp_path / "tools/md-viewer").symlink_to(STRUCTURE.parent / "md-viewer")
    write(
        tmp_path, "md-viewer.toml", '[check]\nignore = [".repos", "archive", "tmp"]\n'
    )
    write(tmp_path, ".gitignore", "tmp/\n")
    return tmp_path


def test_hook_creates_symlink_and_does_not_stage_it(repo):
    write(repo, "realms/example/AGENTS.md", "# Example\n")
    write(repo, "tmp/AGENTS.md", "# Scratch\n")
    run(repo, "git", "add", "realms/example/AGENTS.md", check=True)
    result = run(repo, HOOK)
    assert result.returncode == 1
    assert "stage it and retry" in result.stderr
    shim = repo / "realms/example/CLAUDE.md"
    assert shim.readlink() == Path("AGENTS.md")
    assert not (repo / "tmp/CLAUDE.md").exists()
    staged = run(repo, "git", "diff", "--cached", "--name-only", check=True).stdout
    assert "CLAUDE.md" not in staged
    run(repo, "git", "add", str(shim), check=True)
    run(repo, HOOK, check=True)


def test_checker_runs_through_installed_symlink(repo, tmp_path_factory):
    link = tmp_path_factory.mktemp("installed-bin") / "repo-checks"
    link.symlink_to(repo / CHECKER)
    run(link.parent, str(link), check=True)


def test_hook_uses_staged_paths_to_select_projects_but_reads_worktree(repo):
    name = "projects/first project/note\nname.md"
    write(repo, name, "[broken when staged](absent.md)\n")
    write(repo, "projects/other/note.md", "[unrelated](missing.md)\n")
    run(repo, "git", "add", "--", name, check=True)
    write(repo, name, "# Fixed in the working tree\n")
    run(repo, HOOK, check=True)

    write(repo, name, "[broken in the working tree](missing.md)\n")
    result = run(repo, HOOK)
    assert result.returncode == 1
    assert ":1: missing file: missing.md" in result.stderr
    assert "unrelated" not in result.stderr
    assert "projects/other/note.md" not in result.stderr
    assert "projects/other/note.md" in run(repo, CHECKER).stderr


def test_links_and_uv_sources(repo):
    write(
        repo,
        "README.md",
        "# Home\n[ok](#home)\n[bad](#absent)\n"
        "[tmp](tmp/note.md)\n[archive](plans/archive/note.md)\n"
        "[clone](projects/example/.repos/clone/README.md)\n",
    )
    write(repo, "plans/index.md", "[same plans](archive/note.md#note)\n")
    write(repo, "plans/archive/note.md", "# Note\n[ignored](absent.md)\n")
    write(
        repo,
        "tools/example/pyproject.toml",
        '[tool.uv.sources]\nlib = [{path = "missing"}, {path = "."}]\n',
    )
    write(
        repo,
        "tools/example/bin/check",
        '# /// script\n# [tool.uv.sources]\n# lib = { path = "../missing" }\n# ///\n',
    )
    write(repo, "projects/example/.repos/broken.py", "# /// script\n# invalid\n# ///\n")
    result = run(repo, CHECKER, "--stdin", input="")
    assert result.returncode == 1
    assert "README.md:3: missing anchor" in result.stderr
    assert "README.md:4: links into tmp/" in result.stderr
    assert "README.md:5: links into another folder's archive/" in result.stderr
    assert (
        "tools/example/pyproject.toml: lib: missing uv source directory: missing"
        in result.stderr
    )
    assert (
        "tools/example/bin/check: lib: missing uv source directory: ../missing"
        in result.stderr
    )
    assert "5 problem(s)" in result.stderr


def test_folder_checks_run_only_for_touched_folders(repo):
    for folder in ["realms/example", "projects/example"]:
        write(repo, f"{folder}/xiaoverse.toml", 'check = "check.sh"\n')
        script = write(
            repo,
            f"{folder}/check.sh",
            "#!/bin/sh\ntest -f xiaoverse.toml || exit 2\nexit 7\n",
        )
        script.chmod(0o755)
    run(repo, CHECKER, "--stdin", input="", check=True)
    result = run(repo, CHECKER, "realms/example/deleted.md")
    assert result.returncode == 1
    assert "realms/example/check.sh: folder check exited 7" in result.stderr
    assert "projects/example" not in result.stderr
    assert (
        "projects/example/check.sh: folder check exited 7" in run(repo, CHECKER).stderr
    )


def test_hook_checks_both_projects_when_a_staged_file_moves(repo):
    old = write(repo, "projects/old/move.md", "# Moving\n")
    write(repo, "projects/old/stays.md", "[broken](missing.md)\n")
    run(repo, "git", "add", "projects", check=True)
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    run(
        repo,
        "git",
        "-c",
        "core.hooksPath=/dev/null",
        "commit",
        "-qm",
        "initial",
        env=env,
        check=True,
    )
    new = repo / "projects/new/move.md"
    new.parent.mkdir()
    run(repo, "git", "mv", str(old), str(new), check=True)
    result = run(repo, HOOK)
    assert result.returncode == 1
    assert "projects/old/stays.md:1: missing file" in result.stderr


def test_links_to_unpulled_binary_files_pass(repo):
    write(
        repo,
        "projects/example/comic.md",
        "![page](images/page1.png)\n![nested](images/sub/page2.png)\n"
        "![absent](images/page3.png)\n",
    )
    write(
        repo,
        "projects/example/images/files.toml",
        '["page1.png"]\nsize = 1\n\n["sub/page2.png"]\nsize = 1\n',
    )
    result = run(repo, CHECKER)
    assert "comic.md:3: missing file: images/page3.png" in result.stderr
    assert "1 problem(s)" in result.stderr
