# /// script
# requires-python = ">=3.12"
# dependencies = ["pytest"]
# ///
"""Tests for repo-install, using a synthetic repo and tool.

Run from tools/structure: make test

Offline, and never touches the real home or launchd: every run gets a temporary HOME and a PATH
holding only fake claude, launchctl and uv commands (below) plus /usr/bin and /bin, so the real
ones cannot be reached.
"""

import json
import os
import shutil
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

STRUCTURE = Path(__file__).resolve().parents[1]

# One fake for every outside command, picked by the name it is run as. State lives under HOME,
# where the real tools keep it, so install reads it back the same way.
FAKE = textwrap.dedent(
    """\
    import json, os, sys
    from pathlib import Path

    home = Path(os.environ["HOME"])
    name, args = Path(sys.argv[0]).name, sys.argv[1:]
    if name == "uv":  # uv run [OPTIONS] --script FILE ARGS, from a shebang
        os.execv(sys.executable, [sys.executable, *args[args.index("--script") + 1:]])
    with open(home / "calls.log", "a") as log:
        log.write(" ".join([name, *args]) + "\\n")

    def load(path):
        return json.loads(path.read_text()) if path.exists() else {}

    if name == "launchctl":
        path = home / "launchctl.json"
        loaded = set(load(path).get("loaded", []))
        verb = args[0]
        if verb == "print":  # a test sets the job's pid in launchctl.json's "pids"
            label = args[1].rsplit("/", 1)[1]
            if label not in loaded:
                sys.exit(1)
            if label in load(path).get("pids", {}):
                print(f"\tpid = {load(path)['pids'][label]}")
            sys.exit(0)
        if verb == "bootstrap":
            loaded.add(Path(args[2]).stem)
        if verb == "bootout":
            loaded.discard(args[1].rsplit("/", 1)[1])
        path.write_text(json.dumps({**load(path), "loaded": sorted(loaded)}))
        sys.exit(0)

    """
)
FAKE_NAMES = ["claude", "launchctl", "uv"]

PLIST = """<plist><dict>
  <key>Label</key><string>com.example.foo</string>
  <string>{{UV}} {{DIR}}/bin/foo {{REPO}} {{HOME}} {{PATH}}</string>
</dict></plist>
"""


@pytest.fixture
def env(tmp_path: Path) -> dict[str, str]:
    """A temporary HOME, and the fakes on PATH."""
    home = tmp_path / "home"
    home.mkdir()
    fakebin = tmp_path / "fakebin"
    fakebin.mkdir()
    (fakebin / "fake.py").write_text(f"#!{sys.executable}\n{FAKE}")
    for name in FAKE_NAMES:
        (fakebin / name).symlink_to(fakebin / "fake.py")
    (fakebin / "fake.py").chmod(0o755)
    return {"HOME": str(home), "PATH": f"{fakebin}:/usr/bin:/bin", "TMPDIR": str(tmp_path)}


@pytest.fixture
def tool(tmp_path: Path) -> Path:
    """A made-up tool with a LaunchAgent."""
    tool = tmp_path / "foo"
    (tool / "launchd").mkdir(parents=True)
    (tool / "launchd" / "com.example.foo.plist").write_text(PLIST)
    return tool.resolve()


def run(script: Path, env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    """Run it as a user would, through its shebang (uv is the fake, which runs this Python)."""
    return subprocess.run([str(script), *args], env=env, capture_output=True, text=True, check=False)


def loaded(home: Path) -> list[str]:
    path = home / "launchctl.json"
    return json.loads(path.read_text())["loaded"] if path.exists() else []


def make_repo(tool: Path, tmp_path: Path, env: dict[str, str]) -> tuple[Path, Path]:
    """A repo holding the real repo-install and the made-up tool; returns (repo, install)."""
    repo = (tmp_path / "repo").resolve()
    structure = repo / "tools" / "structure"
    structure.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
    (structure / "bin").mkdir()
    install = structure / "bin" / "repo-install"
    shutil.copy2(STRUCTURE / "bin/repo-install", install)
    (structure / "scripts").mkdir()
    shutil.copy2(STRUCTURE / "scripts/repo_install.py", structure / "scripts/repo_install.py")
    sync = repo / "tools/agent-structure/bin/structure"
    sync.parent.mkdir(parents=True)
    sync.write_text('#!/bin/sh\n[ "$1" = sync ]\n')
    sync.chmod(0o755)
    shutil.move(tool, structure.parent)
    return repo, install


def test_repo_install_sets_up_a_checkout(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    repo, install = make_repo(tool, tmp_path, env)
    sibling = repo / "tools" / tool.name
    first = run(install, env)
    assert first.returncode == 0, first.stderr
    home = Path(env["HOME"])
    assert not (home / ".local").exists()  # nothing is linked into the home folder
    assert not [c for c in (home / "calls.log").read_text().splitlines() if c.startswith("claude")]
    assert loaded(home) == ["com.example.foo"]
    plist = (home / "Library" / "LaunchAgents" / "com.example.foo.plist").read_text()
    assert f"{sibling}/bin/foo {repo}" in plist
    assert str(repo / ".agents/bin") in plist
    git_config = ["git", "-C", str(repo), "config", "--local"]
    assert (
        subprocess.check_output([*git_config, "--get", "core.hooksPath"], env=env, text=True).strip()
        == "tools/structure/git-hooks"
    )

    again = run(install, env)
    assert again.returncode == 0, again.stderr
    assert again.stdout.startswith("up to date"), again.stdout

    subprocess.run([*git_config, "core.hooksPath", "custom-hooks"], env=env, check=True)
    assert run(install, env).returncode == 0
    assert (
        subprocess.check_output([*git_config, "--get", "core.hooksPath"], env=env, text=True).strip() == "custom-hooks"
    )


def change_plist_inside_job(tool: Path, tmp_path: Path, env: dict[str, str]) -> tuple[Path, Path]:
    """Install once, then make this test's process the job's, and change the job's template."""
    repo, install = make_repo(tool, tmp_path, env)
    assert run(install, env).returncode == 0
    state = Path(env["HOME"]) / "launchctl.json"
    state.write_text(json.dumps({**json.loads(state.read_text()), "pids": {"com.example.foo": os.getpid()}}))
    template = repo / "tools" / tool.name / "launchd" / "com.example.foo.plist"
    template.write_text(template.read_text() + "<!-- changed -->\n")
    return install, Path(env["HOME"]) / "Library" / "LaunchAgents" / "com.example.foo.plist"


def test_repo_install_refuses_to_reload_a_job_it_runs_inside(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    install, dst = change_plist_inside_job(tool, tmp_path, env)
    before = dst.read_text()
    calls = (Path(env["HOME"]) / "calls.log").read_text()

    r = run(install, env)
    assert r.returncode != 0
    assert "com.example.foo" in r.stderr and "--force" in r.stderr
    assert dst.read_text() == before  # left as it was, so the next run still sees the change
    new_calls = (Path(env["HOME"]) / "calls.log").read_text()[len(calls) :]
    assert "bootout" not in new_calls and "bootstrap" not in new_calls


def test_repo_install_force_reloads_from_a_detached_process(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    install, dst = change_plist_inside_job(tool, tmp_path, env)
    home = Path(env["HOME"])
    calls = (home / "calls.log").read_text()

    r = run(install, env, "--force")
    assert r.returncode == 0, r.stderr
    assert "<!-- changed -->" in dst.read_text()
    log = Path(r.stdout.split("Log: ")[1].strip())
    assert log.parent == tmp_path and "this session will end" in r.stdout
    assert "bootout" not in (home / "calls.log").read_text()[len(calls) :]  # not yet: it waits 2 s

    for _ in range(50):
        if "loaded com.example.foo" in log.read_text():
            break
        time.sleep(0.2)
    new_calls = (home / "calls.log").read_text()[len(calls) :].splitlines()
    assert [c.split()[1] for c in new_calls if c.split()[1] in ("bootout", "bootstrap")] == ["bootout", "bootstrap"]
    assert loaded(home) == ["com.example.foo"]


def test_repo_install_names_a_missing_submodule(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    repo, install = make_repo(tool, tmp_path, env)
    shutil.rmtree(repo / "tools/agent-structure")
    r = run(install, env)
    assert r.returncode == 1
    assert "tools/agent-structure is missing; run: git submodule update --init" in r.stderr
