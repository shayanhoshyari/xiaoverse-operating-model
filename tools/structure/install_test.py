"""Tests for the repo-wide installer and each published tool's install pair.

Run from the repo root: uv run --quiet --with pytest pytest tools/structure/install_test.py

Offline, and never touches the real home, harness configs or launchd: every run gets a temporary
HOME and a PATH holding only fake claude, codex, agy, launchctl and uv commands (below) plus
/usr/bin, so the real ones cannot be reached.
"""

import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

TOOLS_DIR = Path(__file__).resolve().parent.parent
PUBLISHED = ["google", "microsoft", "agent-server", "md-viewer"]
REGISTERED = ["install", "uninstall", "bin", "skills", "mcp", "launchd"]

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

    def split(rest):  # [--env K=V]... NAME -- CMD ARGS, or NAME [--env K=V]... -- CMD ARGS
        env, words = {}, []
        while rest[0] != "--":
            if rest[0] == "--env":
                k, v = rest[1].split("=", 1)
                env[k] = v
                rest = rest[2:]
            else:
                words.append(rest.pop(0))
        return words[0], {"command": rest[1], "args": rest[2:], "env": env}

    if name == "launchctl":
        path = home / "launchctl.json"
        loaded = set(load(path).get("loaded", []))
        verb = args[0]
        if verb == "print":
            sys.exit(0 if args[1].rsplit("/", 1)[1] in loaded else 1)
        if verb == "bootstrap":
            loaded.add(Path(args[2]).stem)
        if verb == "bootout":
            loaded.discard(args[1].rsplit("/", 1)[1])
        path.write_text(json.dumps({"loaded": sorted(loaded)}))
        sys.exit(0)

    store = {
        "claude": home / ".claude.json",
        "codex": home / ".codex" / "fake.json",
        "agy": home / ".gemini" / "config" / "mcp_config.json",
    }[name]
    data = load(store)
    servers = data.setdefault("mcpServers", {})
    assert args[0] == "mcp", args
    verb, rest = args[1], [a for a in args[2:] if a not in ("-s", "user")]
    if verb == "get":
        if rest[0] not in servers:
            sys.exit(1)
        print(json.dumps({"transport": servers[rest[0]]}))
        sys.exit(0)
    if verb == "add-json":
        servers[rest[0]] = json.loads(rest[1])
    elif verb == "add":
        server, entry = split(rest)
        servers[server] = entry
    elif verb == "remove":
        if servers.pop(rest[0], None) is None:
            sys.exit(1)
    store.write_text(json.dumps(data))
    """
)
FAKE_NAMES = ["claude", "codex", "agy", "launchctl", "uv"]

PLIST = """<plist><dict>
  <key>Label</key><string>com.example.foo</string>
  <string>{{UV}} {{DIR}}/bin/foo {{REPO}} {{HOME}} {{PATH}}</string>
</dict></plist>
"""


@pytest.fixture
def env(tmp_path: Path) -> dict[str, str]:
    """A temporary HOME, with config folders for all three harnesses, and the fakes on PATH."""
    home = tmp_path / "home"
    for folder in [".claude", ".codex", ".gemini/config"]:
        (home / folder).mkdir(parents=True)
    fakebin = tmp_path / "fakebin"
    fakebin.mkdir()
    (fakebin / "fake.py").write_text(f"#!{sys.executable}\n{FAKE}")
    for name in FAKE_NAMES:
        (fakebin / name).symlink_to(fakebin / "fake.py")
    (fakebin / "fake.py").chmod(0o755)
    return {"HOME": str(home), "PATH": f"{fakebin}:/usr/bin", "TMPDIR": str(tmp_path)}


@pytest.fixture
def tool(tmp_path: Path) -> Path:
    """A made-up tool with one of each thing install handles, and the real install pair."""
    tool = tmp_path / "foo"
    tool.mkdir()
    for script in ["install", "uninstall"]:
        shutil.copy2(TOOLS_DIR / "google" / script, tool / script)
    (tool / "bin").mkdir()
    (tool / "bin" / "foo").write_text("#!/bin/sh\n")
    (tool / "skills" / "xv-foo").mkdir(parents=True)
    (tool / "skills" / "xv-foo" / "SKILL.md").write_text("---\nname: xv-foo\n---\n")
    (tool / "mcp").mkdir()
    (tool / "mcp" / "foo-mcp.json").write_text(json.dumps({"command": "foo", "args": ["serve"], "env": {"A": "1"}}))
    (tool / "launchd").mkdir()
    (tool / "launchd" / "com.example.foo.plist").write_text(PLIST)
    return tool.resolve()


def run(script: Path, env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    """Run it as a user would, through its shebang (uv is the fake, which runs this Python)."""
    return subprocess.run([str(script), *args], env=env, capture_output=True, text=True, check=False)


def links(home: Path) -> list[Path]:
    return sorted(p for p in home.rglob("*") if p.is_symlink())


def servers(home: Path) -> dict[str, dict]:
    """Each harness's entry for foo-mcp, as the fakes store it."""
    stores = {
        "claude": home / ".claude.json",
        "codex": home / ".codex" / "fake.json",
        "agy": home / ".gemini" / "config" / "mcp_config.json",
    }
    out = {}
    for name, path in stores.items():
        data = json.loads(path.read_text()) if path.exists() else {}
        entry = data.get("mcpServers", {}).get("foo-mcp")
        if entry:
            out[name] = {k: entry[k] for k in ("command", "args", "env")}
    return out


def loaded(home: Path) -> list[str]:
    path = home / "launchctl.json"
    return json.loads(path.read_text())["loaded"] if path.exists() else []


# ---- repo-wide install -----------------------------------------------------------------------


def test_repo_install_discovers_tools_and_realm_exports(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    repo = (tmp_path / "repo").resolve()
    structure = repo / "tools" / "structure"
    structure.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], env=env, check=True)
    install = structure / "install"
    shutil.copy2(TOOLS_DIR / "structure" / "install", install)
    sibling = Path(shutil.move(tool, structure.parent))
    realm = repo / "realms" / "example"
    realm_skill = realm / ".agents" / "skills" / "xv-example"
    realm_skill.mkdir(parents=True)
    (realm_skill / "SKILL.md").write_text("---\nname: xv-example\n---\n")
    (realm / "xiaoverse.toml").write_text('global_skills = ["xv-example"]\n')

    first = run(install, env)
    assert first.returncode == 0, first.stderr
    home = Path(env["HOME"])
    command = home / ".local" / "bin" / "foo"
    assert command.resolve() == sibling / "bin" / "foo"
    assert (home / ".agents" / "skills" / "xv-foo").resolve() == sibling / "skills" / "xv-foo"
    assert (home / ".agents" / "skills" / "xv-example").resolve() == realm_skill
    assert {entry["command"] for entry in servers(home).values()} == {str(command)}
    assert loaded(home) == ["com.example.foo"]
    plist = (home / "Library" / "LaunchAgents" / "com.example.foo.plist").read_text()
    assert f"{sibling}/bin/foo {repo}" in plist
    git_config = ["git", "-C", str(repo), "config", "--local"]
    assert subprocess.check_output([*git_config, "--get", "core.hooksPath"], env=env, text=True).strip() == "tools/structure/git-hooks"

    again = run(install, env)
    assert again.returncode == 0, again.stderr
    assert again.stdout.startswith("up to date"), again.stdout

    subprocess.run([*git_config, "core.hooksPath", "custom-hooks"], env=env, check=True)
    assert run(install, env).returncode == 0
    assert subprocess.check_output([*git_config, "--get", "core.hooksPath"], env=env, text=True).strip() == "custom-hooks"


# ---- the four published tools ----------------------------------------------------------------


@pytest.mark.parametrize("script", ["install", "uninstall"])
def test_published_tools_carry_the_same_script(script: str) -> None:
    first = (TOOLS_DIR / PUBLISHED[0] / script).read_bytes()
    for name in PUBLISHED:
        path = TOOLS_DIR / name / script
        assert path.read_bytes() == first, f"{path} differs from tools/{PUBLISHED[0]}/{script}"
        assert os.access(path, os.X_OK), f"{path} is not executable"


@pytest.mark.parametrize("name", PUBLISHED)
def test_published_tool_round_trip(name: str, env: dict[str, str]) -> None:
    tool = TOOLS_DIR / name
    home = Path(env["HOME"])
    first = run(tool / "install", env, "--no-mcp", "--no-launchd")
    assert first.returncode == 0, first.stderr
    made = links(home)
    expected = len(list((tool / "bin").glob("*"))) + 3 * len(list((tool / "skills").glob("*/SKILL.md")))
    assert len(made) == expected
    assert all(Path(os.path.realpath(p)).is_relative_to(tool) for p in made)

    again = run(tool / "install", env, "--no-mcp", "--no-launchd")
    assert again.stdout.startswith("up to date"), again.stdout

    gone = run(tool / "uninstall", env, "--no-mcp", "--no-launchd")
    assert gone.returncode == 0, gone.stderr
    assert links(home) == []
    assert run(tool / "uninstall", env, "--no-mcp", "--no-launchd").stdout.strip() == "nothing to remove"
    assert not (home / "calls.log").exists()  # no harness or launchctl was called


# ---- a made-up tool, with fake harnesses and launchctl ---------------------------------------


def test_install_links_registers_and_loads(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    home = Path(env["HOME"]).resolve()
    repo = tmp_path / "repo"
    repo.mkdir()
    r = run(tool / "install", env, "--repo", str(repo))
    assert r.returncode == 0, r.stderr

    assert os.readlink(home / ".local" / "bin" / "foo") == str(tool / "bin" / "foo")
    for folder in [".claude/skills", ".agents/skills", ".gemini/config/skills"]:
        assert os.readlink(home / folder / "xv-foo") == str(tool / "skills" / "xv-foo")

    want = {"command": str(Path(env["HOME"]) / ".local" / "bin" / "foo"), "args": ["serve"], "env": {"A": "1"}}
    assert servers(Path(env["HOME"])) == {"claude": want, "codex": want, "agy": want}

    plist = (home / "Library" / "LaunchAgents" / "com.example.foo.plist").read_text()
    fakebin = env["PATH"].split(":")[0]
    assert f"{fakebin}/uv {tool}/bin/foo {repo.resolve()} {env['HOME']} {fakebin}:/usr/bin:/bin" in plist
    assert "{{" not in plist
    assert loaded(home) == ["com.example.foo"]

    calls = (home / "calls.log").read_text()
    again = run(tool / "install", env, "--repo", str(repo))
    assert again.returncode == 0 and again.stdout.startswith("up to date"), again.stdout + again.stderr
    new_calls = (home / "calls.log").read_text()[len(calls) :].splitlines()
    assert not [c for c in new_calls if " add" in c or " remove" in c or "bootstrap" in c or "bootout" in c]


def test_install_needs_repo_when_a_template_uses_it(tool: Path, env: dict[str, str]) -> None:
    r = run(tool / "install", env)
    assert r.returncode != 0 and "--repo" in r.stderr
    assert links(Path(env["HOME"])) == []
    # Without launchd the folder is not needed.
    assert run(tool / "install", env, "--no-launchd").returncode == 0


def test_install_updates_a_changed_registration(tool: Path, env: dict[str, str]) -> None:
    home = Path(env["HOME"])
    (home / ".claude.json").write_text(json.dumps({"mcpServers": {"foo-mcp": {"command": "old", "args": []}}}))
    r = run(tool / "install", env, "--no-launchd")
    assert r.returncode == 0, r.stderr
    assert "updated MCP server foo-mcp in Claude Code" in r.stdout
    assert servers(home)["claude"]["command"] == str(home / ".local" / "bin" / "foo")


def test_install_skips_an_absent_harness(tool: Path, env: dict[str, str]) -> None:
    home = Path(env["HOME"])
    shutil.rmtree(home / ".codex")
    r = run(tool / "install", env, "--no-launchd")
    assert r.returncode == 0, r.stderr
    assert "Codex skipped" in r.stdout
    assert set(servers(home)) == {"claude", "agy"}


def test_install_removes_stale_links_and_leaves_others(tool: Path, env: dict[str, str]) -> None:
    home = Path(env["HOME"])
    bin_dst = home / ".local" / "bin"
    bin_dst.mkdir(parents=True)
    (bin_dst / "mine").write_text("a real file")
    (bin_dst / "elsewhere").symlink_to("/usr/bin/true")
    (tool / "bin" / "bar").write_text("#!/bin/sh\n")
    assert run(tool / "install", env, "--no-mcp", "--no-launchd").returncode == 0
    assert (bin_dst / "bar").is_symlink()

    (tool / "bin" / "bar").unlink()
    r = run(tool / "install", env, "--no-mcp", "--no-launchd")
    assert "removed stale link" in r.stdout
    assert not (bin_dst / "bar").is_symlink()
    assert (bin_dst / "mine").read_text() == "a real file"
    assert (bin_dst / "elsewhere").is_symlink()


def test_install_never_replaces_a_real_file(tool: Path, env: dict[str, str]) -> None:
    bin_dst = Path(env["HOME"]) / ".local" / "bin"
    bin_dst.mkdir(parents=True)
    (bin_dst / "foo").write_text("someone else's foo")
    r = run(tool / "install", env, "--no-mcp", "--no-launchd")
    assert r.returncode != 0 and "not a symlink" in r.stderr
    assert (bin_dst / "foo").read_text() == "someone else's foo"


def test_uninstall_undoes_install(tool: Path, env: dict[str, str], tmp_path: Path) -> None:
    home = Path(env["HOME"])
    assert run(tool / "install", env, "--repo", str(tmp_path)).returncode == 0
    (home / ".local" / "bin" / "elsewhere").symlink_to("/usr/bin/true")

    r = run(tool / "uninstall", env)
    assert r.returncode == 0, r.stderr
    assert servers(home) == {}
    assert loaded(home) == []
    assert not (home / "Library" / "LaunchAgents" / "com.example.foo.plist").exists()
    assert [p.name for p in links(home)] == ["elsewhere"]
    assert run(tool / "uninstall", env).stdout.strip() == "nothing to remove"


def test_uninstall_leaves_a_server_of_the_same_name_from_elsewhere(tool: Path, env: dict[str, str]) -> None:
    home = Path(env["HOME"])
    assert run(tool / "install", env, "--no-launchd").returncode == 0
    other = {"command": "/opt/other/foo", "args": ["serve"], "env": {}}
    (home / ".gemini" / "config" / "mcp_config.json").write_text(json.dumps({"mcpServers": {"foo-mcp": other}}))

    r = run(tool / "uninstall", env, "--no-launchd")
    assert r.returncode == 0, r.stderr
    assert "left MCP server foo-mcp in Antigravity" in r.stdout
    assert servers(home) == {"agy": other}


def test_uninstall_removes_an_older_registration_from_this_folder(tool: Path, env: dict[str, str]) -> None:
    """An entry that differs from the file but still runs this folder's command is ours."""
    home = Path(env["HOME"])
    assert run(tool / "install", env, "--no-launchd").returncode == 0
    older = {"command": str(tool / "bin" / "foo"), "args": ["old-flag"], "env": {}}
    (home / ".claude.json").write_text(json.dumps({"mcpServers": {"foo-mcp": older}}))

    assert run(tool / "uninstall", env, "--no-launchd").returncode == 0
    assert servers(home) == {}
