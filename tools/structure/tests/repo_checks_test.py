# /// script
# requires-python = ">=3.13"
# dependencies = ["pytest"]
# ///
"""Exercise repo-checks and its Git hook in disposable repositories."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

STRUCTURE = Path(__file__).resolve().parents[1]
CHECKER = "tools/structure/bin/repo-checks"
SCRIPT = "tools/structure/scripts/repo_checks.py"
TY_SCRIPT = "tools/structure/bin/ty-script"
TY_IMPLEMENTATION = "tools/structure/scripts/ty_script.py"
HOOK = "tools/structure/git-hooks/pre-commit"
GUIDANCE = "tools/agent-structure/bin/structure"


def run(repo, *command, check=False, **kwargs):
    return subprocess.run(command, cwd=repo, capture_output=True, text=True, check=check, **kwargs)


def write(repo, name, text):
    path = repo / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


@pytest.fixture
def repo(tmp_path):
    run(tmp_path, "git", "init", "-q", check=True)
    for name in [CHECKER, SCRIPT, TY_SCRIPT, TY_IMPLEMENTATION, HOOK]:
        dst = tmp_path / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(STRUCTURE.parents[1] / name, dst)
    for name in ("post-sync", "post-checkout", "post-merge", "post-rewrite"):
        shutil.copy2(
            STRUCTURE / "git-hooks" / name, tmp_path / "tools/structure/git-hooks" / name, follow_symlinks=False
        )
    # A copy, so that running the command builds its environment here rather than in the submodule.
    shutil.copytree(
        STRUCTURE.parent / "agent-structure",
        tmp_path / "tools/agent-structure",
        ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", "*_cache", "examples", "tests"),
    )
    write(tmp_path, "tools/structure/Makefile", "lint:\n\t@true\n")
    (tmp_path / "tools/md-viewer").symlink_to(STRUCTURE.parent / "md-viewer")
    write(tmp_path, "md-viewer.toml", '[check]\nignore = [".repos", "archive", "tmp"]\n')
    write(
        tmp_path,
        ".gitignore",
        "/tools/agent-structure/\ntmp/\n.venv/\n__pycache__/\nCLAUDE.md\n**/.agents/skills/\n**/.agents/bin/\n**/.claude/skills\n.structure-links.json\n"
        "**/.mcp.json\n**/.codex/config.toml\n**/.agents/mcp_config.json\n.structure-mcp.json\n",
    )
    write(tmp_path, "structure.toml", '[skills]\nprefix = "xv-"\n')
    run(tmp_path, "git", "add", ".gitignore", "structure.toml", check=True)
    return tmp_path


def test_hook_creates_symlink_and_does_not_stage_it(repo):
    write(repo, "realms/example/AGENTS.md", "# Description\n\nExample\n")
    write(repo, "tmp/AGENTS.md", "# Scratch\n")
    run(repo, "git", "add", "realms/example/AGENTS.md", check=True)
    result = run(repo, HOOK)
    assert result.returncode == 0, result.stderr
    shim = repo / "realms/example/CLAUDE.md"
    assert shim.readlink() == Path("AGENTS.md")
    assert not (repo / "tmp/CLAUDE.md").exists()
    staged = run(repo, "git", "diff", "--cached", "--name-only", check=True).stdout
    assert "CLAUDE.md" not in staged
    run(repo, HOOK, check=True)


def test_post_operation_hooks_reconcile_outputs(repo):
    def git(*args):
        return run(repo, "git", *args, check=True).stdout.strip()

    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.com")
    write(repo, "structure.toml", '[skills]\nprefix = "xv-"\n[binaries]\ndirectories = ["commands/bin"]\n')
    write(repo, "note.md", "base\n")
    git("add", "structure.toml", "note.md")
    git("commit", "-qm", "base")
    git("branch", "base")
    git("switch", "-qc", "added")
    write(repo, "local/AGENTS.md", "---\nextra-mcp: [test]\n---\n# Description\nUse `xv-one`.\n")
    write(repo, "skills/xv-one/SKILL.md", "---\nname: xv-one\ndescription: One\nvisibility: public\n---\n")
    write(repo, "commands/mcp/test.json", '{"command":"one","visibility":"public"}\n')
    write(repo, "commands/bin/one", "#!/bin/sh\nexit 0\n").chmod(0o755)
    git("add", "local", "skills", "commands")
    git("commit", "-qm", "add requirements")
    added = git("rev-parse", "HEAD")
    run(repo, GUIDANCE, "sync", check=True)
    generated = [
        "local/CLAUDE.md",
        "local/.agents/skills/xv-one",
        "local/.claude/skills",
        ".agents/bin/one",
        "local/.mcp.json",
        "local/.codex/config.toml",
        "local/.agents/mcp_config.json",
    ]

    def verify(present):
        for name in generated:
            path = repo / name
            assert (path.exists() or path.is_symlink()) == present, name
        run(repo, GUIDANCE, "check", check=True)
        assert git("diff", "--cached", "--name-only") == ""

    verify(True)
    git("switch", "-qc", "removed")
    git("rm", "-qr", "local/AGENTS.md", "skills", "commands")
    git("commit", "-qm", "remove requirements")
    git("config", "core.hooksPath", "tools/structure/git-hooks")
    git("switch", "base")
    verify(False)
    write(repo, "note.md", "staged change\n")
    git("add", "note.md")
    staged = git("diff", "--cached")
    git("switch", "added")
    assert git("diff", "--cached") == staged
    git("restore", "--staged", "--worktree", "note.md")
    verify(True)
    git("switch", "base")
    git("merge", "--ff-only", "added")
    verify(True)
    git("merge", "--ff-only", "removed")
    verify(False)

    git("switch", "-qc", "upstream", f"{added}^")
    write(repo, "note.md", "upstream\n")
    git("add", "note.md")
    git("-c", "core.hooksPath=/dev/null", "commit", "-qm", "upstream change")
    git("switch", "added")
    git("rebase", "upstream")
    verify(True)
    git("switch", "removed")
    git("rebase", "--onto", "added", added)
    verify(False)

    # A failed post-checkout sync reports the conflict and preserves the real file.
    conflict = write(repo, "local/CLAUDE.md", "handwritten\n")
    unrelated = repo / "tmp/keep"
    unrelated.parent.mkdir()
    unrelated.symlink_to(repo / "note.md")
    result = run(repo, "git", "switch", "added")
    assert result.returncode == 0
    assert "retry tools/agent-structure/bin/structure sync" in result.stderr
    assert conflict.read_text() == "handwritten\n"
    assert unrelated.is_symlink()
    assert git("diff", "--cached", "--name-only") == ""
    conflict.unlink()
    run(repo, GUIDANCE, "sync", check=True)
    verify(True)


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
    assert "tools/example/pyproject.toml: lib: missing uv source directory: missing" in result.stderr
    assert "tools/example/bin/check: lib: missing uv source directory: ../missing" in result.stderr
    assert "5 problem(s)" in result.stderr


def test_guidance_exclusions(repo):
    write(repo, "structure.toml", '[guidance]\nexclude = ["projects/demo/example"]\n')
    write(repo, "projects/demo/example/AGENTS.md", "# Example\n")
    write(repo, "projects/demo/example/sub/AGENTS.md", "# Sub\n")
    write(repo, "projects/demo/AGENTS.md", "# Description\n\nDemo\n")
    run(repo, "git", "add", "structure.toml", "projects/demo", check=True)
    run(repo, HOOK, check=True)
    assert (repo / "projects/demo/CLAUDE.md").readlink() == Path("AGENTS.md")
    assert not (repo / "projects/demo/example/CLAUDE.md").exists()
    assert not (repo / "projects/demo/example/sub/CLAUDE.md").exists()
    run(repo, CHECKER, check=True)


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
        "![page](images/page1.png)\n![nested](images/sub/page2.png)\n![absent](images/page3.png)\n",
    )
    write(
        repo,
        "projects/example/images/files.toml",
        '["page1.png"]\nsize = 1\n\n["sub/page2.png"]\nsize = 1\n',
    )
    result = run(repo, CHECKER)
    assert "comic.md:3: missing file: images/page3.png" in result.stderr
    assert "1 problem(s)" in result.stderr


@pytest.mark.parametrize("submodule", ["agent-structure", "md-viewer"])
def test_missing_submodule_is_named(repo, submodule):
    path = repo / "tools" / submodule
    path.unlink() if path.is_symlink() else shutil.rmtree(path)
    path.mkdir()
    result = run(repo, CHECKER)
    assert result.returncode == 1
    assert f"tools/{submodule} is missing; run: git submodule update --init" in result.stderr


def test_tool_lint_needs_a_target_for_code(repo):
    write(repo, "tools/py/scripts/run.py", "print()\n")
    write(repo, "tools/sh/statusline.sh", "echo hi\n")
    write(repo, "tools/docs/README.md", "# Docs\n")
    write(repo, "tools/docs/skills/xv-docs/SKILL.md", "---\nname: xv-docs\ndescription: Docs\n---\n# Skill\n")
    write(repo, "tools/docs/mcp/server.json", '{"command": "server"}\n')
    write(repo, "tools/docs/launchd/com.example.plist", "<plist/>\n")
    result = run(repo, CHECKER)
    assert result.returncode == 1
    assert "tools/py: a tool with code needs a check-only `make lint`" in result.stderr
    assert "tools/sh: a tool with code needs a check-only `make lint`" in result.stderr
    assert "tools/docs" not in result.stderr
    assert "2 problem(s)" in result.stderr

    write(repo, "tools/sh/Makefile", "lint:\n\tsh -n statusline.sh\n")
    run(repo, CHECKER, "tools/sh/statusline.sh", check=True)
    write(repo, "tools/sh/statusline.sh", "if then\n")
    result = run(repo, CHECKER, "tools/sh/statusline.sh")
    assert result.returncode == 1
    assert "tools/sh: make lint exited 2" in result.stderr
    assert "tools/py" not in result.stderr


def test_tool_lint_skips_a_deleted_tool(repo):
    run(repo, CHECKER, "tools/gone/scripts/old.py", "tools/gone", check=True)


def test_stale_project_lock_fails_unchanged(repo):
    tool = repo / "tools/project"
    write(repo, "tools/project/pyproject.toml", '[project]\nname = "p"\nversion = "1"\nrequires-python = ">=3.12"\n')
    write(repo, "tools/project/Makefile", "lint:\n\tuv run --quiet --locked python -c pass\n")
    run(tool, "uv", "lock", "--quiet", check=True)
    write(repo, "tools/project/main.py", "print()\n")
    run(repo, "git", "add", "tools/project", check=True)
    run(repo, HOOK, check=True)

    write(repo, "tools/project/pyproject.toml", '[project]\nname = "p"\nversion = "2"\nrequires-python = ">=3.12"\n')
    lock = (tool / "uv.lock").read_text()
    result = run(repo, HOOK)
    assert result.returncode == 1
    assert "tools/project: make lint exited" in result.stderr
    assert (tool / "uv.lock").read_text() == lock
    assert run(tool, "make", "lint").returncode != 0
    assert (tool / "uv.lock").read_text() == lock


def test_script_without_a_lockfile_passes(repo):
    write(
        repo,
        "tools/script/scripts/hello.py",
        '# /// script\n# requires-python = ">=3.12"\n# dependencies = []\n# ///\nprint()\n',
    )
    write(repo, "tools/script/scripts/bare.py", "print()\n")
    write(repo, "tools/script/Makefile", "lint:\n\tTY=true ../structure/bin/ty-script scripts/hello.py\n")
    run(repo, "git", "add", "tools/script", check=True)
    run(repo, HOOK, check=True)
    assert not (repo / "tools/script/scripts/hello.py.lock").exists()

    write(repo, "tools/script/Makefile", "lint:\n\tTY=true ../structure/bin/ty-script scripts/*.py\n")
    result = run(repo, HOOK)
    assert result.returncode == 1
    assert "scripts/bare.py: no PEP 723 script header" in result.stderr


def test_commit_checks_guidance_in_worktree_and_index(repo):
    guide = "realms/example/AGENTS.md"
    skill = "catalog/xv-proof/SKILL.md"
    parent_guide = "realms/AGENTS.md"
    base = "# Description\n\nExample.\n"
    proof = "---\nname: xv-proof\ndescription: Proofread.\nvisibility: public\n---\n"
    write(repo, guide, base)
    write(repo, parent_guide, base)
    write(repo, skill, proof)
    run(repo, "git", "config", "user.name", "Test", check=True)
    run(repo, "git", "config", "user.email", "test@example.com", check=True)
    run(repo, "git", "config", "core.hooksPath", "tools/structure/git-hooks", check=True)
    run(repo, "git", "add", guide, parent_guide, skill, check=True)
    run(repo, "git", "commit", "-qm", "initial", check=True)

    cases = [
        ("unknown skill xv-proff", {guide: base + "\nUse `xv-proff`.\n"}),
        ("unknown skill xv-proff", {guide: "---\nextra-skills: [xv-proff]\n---\n" + base}),
        ("duplicate extra-skills", {guide: "---\nextra-skills: [xv-proof]\nextra-skills: [xv-proof]\n---\n" + base}),
        ("unexpected section", {guide: base + "\n# Unknown\n"}),
        (
            "may not depend on",
            {
                parent_guide: "---\nextra-skills: [xv-proof]\n---\n" + base,
                skill: proof.replace("visibility: public", "visibility: [realms/example/AGENTS.md]"),
            },
        ),
        (
            "dependency cycle",
            {
                skill: proof + "\nUse `xv-other`.\n",
                "catalog/xv-other/SKILL.md": proof.replace("xv-proof", "xv-other") + "\nUse `xv-proof`.\n",
            },
        ),
    ]
    for error, edits in cases:
        for path, content in edits.items():
            write(repo, path, content)
        run(repo, "git", "add", *edits, check=True)
        result = run(repo, "git", "commit", "-qm", "invalid guidance")
        assert result.returncode != 0
        assert error in result.stderr, result.stderr
        run(repo, "git", "restore", "--staged", *edits, check=True)
        for path in edits:
            if path in (guide, parent_guide, skill):
                run(repo, "git", "restore", path, check=True)
            else:
                (repo / path).unlink()

    # A staged reference cannot rely on an untracked skill.
    write(repo, guide, "---\nextra-skills: [xv-other]\n---\n" + base)
    other = "catalog/xv-other/SKILL.md"
    write(repo, other, proof.replace("xv-proof", "xv-other"))
    run(repo, "git", "add", guide, check=True)
    result = run(repo, "git", "commit", "-qm", "untracked prerequisite")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    run(repo, "git", "add", other, check=True)
    run(repo, "git", "commit", "-qm", "tracked prerequisite", check=True)

    # Only the staged configuration excludes the prerequisite.
    write(repo, "structure.toml", '[guidance]\nexclude = ["catalog/xv-other"]\n')
    run(repo, "git", "add", "structure.toml", check=True)
    write(repo, "structure.toml", '[skills]\nprefix = "xv-"\n')
    result = run(repo, "git", "commit", "-qm", "staged exclusion")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    run(repo, "git", "restore", "--staged", "structure.toml", check=True)

    # Names from HEAD remain known even with a missing staged prefix.
    (repo / other).unlink()
    run(repo, "git", "add", other, check=True)
    write(repo, other, proof.replace("xv-proof", "xv-other"))
    result = run(repo, "git", "commit", "-qm", "deleted prerequisite")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    run(repo, "git", "restore", "--staged", other, check=True)
    write(repo, guide, base)
    run(repo, "git", "add", guide, check=True)
    run(repo, "git", "commit", "-qm", "remove requirement", check=True)
    assert not (repo / "realms/example/.agents/skills/xv-other").exists()
    assert "CLAUDE.md" not in run(repo, "git", "ls-files", check=True).stdout


def test_mcp_guidance_and_staged_design_cycle(repo):
    root_guide = "AGENTS.md"
    child_guide = "realms/example/AGENTS.md"
    base = "# Description\n\nExample.\n"
    root_mcp = "catalog/mcp/browser.json"
    child_mcp = "catalog/mcp/notion.json"
    browser_spec = '{"command": "example-browser", "visibility": ["AGENTS.md"]}\n'
    notion_spec = '{"type": "http", "url": "https://example.invalid", "visibility": ["realms/example/AGENTS.md"]}\n'
    root_text = "---\nextra-mcp: [browser]\n---\n" + base
    child_text = "---\nextra-mcp: [notion]\n---\n" + base
    write(repo, root_guide, root_text)
    write(repo, child_guide, base)
    write(repo, root_mcp, browser_spec)
    run(repo, "git", "config", "user.name", "Test", check=True)
    run(repo, "git", "config", "user.email", "test@example.com", check=True)
    run(repo, "git", "config", "core.hooksPath", "tools/structure/git-hooks", check=True)
    run(repo, "git", "add", root_guide, child_guide, root_mcp, check=True)
    run(repo, "git", "commit", "-qm", "initial MCP", check=True)

    write(repo, child_mcp, notion_spec)
    write(repo, child_guide, child_text)
    run(repo, "git", "add", child_guide, check=True)
    result = run(repo, "git", "commit", "-qm", "unstaged MCP")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    assert "unknown MCP notion" in result.stderr
    run(repo, "git", "add", child_mcp, check=True)
    run(repo, "git", "commit", "-qm", "complete MCP", check=True)

    context = run(repo, GUIDANCE, "context", "realms/example", check=True).stdout
    assert "mcp: browser:" in context and "mcp: notion:" in context
    assert "realms/example/AGENTS.md" in run(repo, GUIDANCE, "why", "realms/example", "notion", check=True).stdout
    assert (repo / "realms/example/.mcp.json").is_file()
    assert (repo / "realms/example/.codex/config.toml").is_file()
    assert (repo / "realms/example/.agents/mcp_config.json").is_file()
    tracked = run(repo, "git", "ls-files", check=True).stdout
    assert ".mcp.json" not in tracked and ".structure-mcp.json" not in tracked

    write(repo, root_guide, "---\nextra-mcp: [browser, notion]\n---\n" + base)
    run(repo, "git", "add", root_guide, check=True)
    write(repo, root_guide, root_text)
    result = run(repo, "git", "commit", "-qm", "invalid staged MCP visibility")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    assert "AGENTS.md may not depend on mcp notion; add AGENTS.md to its visibility" in result.stderr
    run(repo, "git", "restore", "--staged", root_guide, check=True)

    skill = "catalog/xv-proof/SKILL.md"
    design = "catalog/DESIGN.md"
    write(
        repo,
        skill,
        "---\nname: xv-proof\ndescription: Proofread\nvisibility: [catalog/DESIGN.md]\n---\n[Design](../DESIGN.md)\n",
    )
    good_design = "---\nvisibility: [catalog/xv-proof/SKILL.md]\n---\n# Design\n"
    write(repo, design, good_design + "\nUse `xv-proof`.\n")
    run(repo, "git", "add", skill, design, check=True)
    result = run(repo, "git", "commit", "-qm", "working tree cycle")
    assert result.returncode != 0 and "dependency cycle" in result.stderr
    write(repo, design, good_design)
    result = run(repo, "git", "commit", "-qm", "staged cycle")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    assert "dependency cycle" in result.stderr
    run(repo, "git", "add", design, check=True)
    run(repo, "git", "commit", "-qm", "acyclic", check=True)

    # A staged design without its explicit exception cannot be a dependency of a skill,
    # even while the working-tree design still permits it.
    write(repo, design, "# Design\n")
    run(repo, "git", "add", design, check=True)
    write(repo, design, good_design)
    result = run(repo, "git", "commit", "-qm", "staged default design visibility")
    assert result.returncode != 0 and "Git index validation failed" in result.stderr
    assert f"{skill} may not depend on design {design}; add {skill} to its visibility" in result.stderr
    run(repo, "git", "restore", "--staged", design, check=True)

    write(repo, child_guide, base)
    run(repo, "git", "add", child_guide, check=True)
    run(repo, "git", "commit", "-qm", "remove MCP requirement", check=True)
    assert not (repo / "realms/example/.mcp.json").exists()
    assert not (repo / "realms/example/.codex/config.toml").exists()
    assert not (repo / "realms/example/.agents/mcp_config.json").exists()
    assert (repo / ".mcp.json").exists()
