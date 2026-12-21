# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""Set up repo guidance, LaunchAgents and its Git hook."""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[2]
REPO = TOOLS_DIR.parent
HOME = Path.home()
LAUNCHD_DST = HOME / "Library" / "LaunchAgents"
SYSTEM_PATH = ["/usr/bin", "/bin", "/usr/sbin", "/sbin"]

changed = False
errors: list[str] = []


def say(msg: str) -> None:
    global changed
    changed = True
    print(msg)


def error(msg: str) -> None:
    errors.append(msg)
    print(f"error: {msg}", file=sys.stderr)


def run(*cmd: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=False, capture_output=True, text=True)


def run_checked(*cmd: str) -> bool:
    r = run(*cmd)
    if r.returncode != 0:
        error(f"{' '.join(cmd[:3])} ... failed: {(r.stderr or r.stdout).strip()}")
    return r.returncode == 0


# ---- launchd ---------------------------------------------------------------------------------


def launchd_values() -> dict[str, str]:
    uv = shutil.which("uv")
    if not uv:
        sys.exit("uv not found on PATH")
    claude = shutil.which("claude")
    if not claude:
        print("warning: claude not found on PATH; LaunchAgents won't find it", file=sys.stderr)
    dirs = [
        str(REPO / ".agents" / "bin"),
        str(Path(uv).parent),
        *([str(Path(claude).parent)] if claude else []),
        *SYSTEM_PATH,
    ]
    return {
        "HOME": str(HOME),
        "REPO": str(REPO),
        "UV": uv,
        "PATH": ":".join(dict.fromkeys(dirs)),
    }


def launchctl(*args: str) -> subprocess.CompletedProcess[str]:
    return run("launchctl", *args)


def job_pid(target: str) -> int | None:
    """The PID of a loaded job, from launchctl print, or None if it has no process."""
    m = re.search(r"^\s*pid = (\d+)$", launchctl("print", target).stdout, re.MULTILINE)
    return int(m.group(1)) if m else None


def inside(pid: int) -> bool:
    """Whether pid is this process or one of its ancestors."""
    p = os.getpid()
    while p > 1:
        if p == pid:
            return True
        try:
            p = int(run("ps", "-o", "ppid=", "-p", str(p)).stdout)
        except ValueError:
            return False
    return False


# Runs detached, outside the job, so the job's bootout does not kill it. Args: domain label plist.
RELOAD = """sleep 2
echo "$(date '+%H:%M:%S') bootout $1/$2"
launchctl bootout "$1/$2"
i=0
until launchctl bootstrap "$1" "$3"; do
  i=$((i + 1))
  [ "$i" -ge 10 ] && { echo "failed to load $2"; exit 1; }
  sleep 0.5
done
echo "$(date '+%H:%M:%S') loaded $2 from $3"
"""


def reload_detached(domain: str, label: str, dst: Path) -> Path:
    fd, log = tempfile.mkstemp(prefix=f"install-reload-{label}-", suffix=".log")
    with os.fdopen(fd, "w") as out:
        subprocess.Popen(
            ["/bin/sh", "-c", RELOAD, "sh", domain, label, str(dst)],
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,  # its own process group, which bootout of the job does not kill
        )
    return Path(log)


def install_launchd(force: bool) -> None:
    templates = sorted(TOOLS_DIR.glob("*/launchd/*.plist"))
    if not templates:
        return
    values = launchd_values()
    domain = f"gui/{os.getuid()}"
    LAUNCHD_DST.mkdir(parents=True, exist_ok=True)
    for template in templates:
        label = template.stem
        text = template.read_text()
        for key, value in {**values, "DIR": str(template.parent.parent)}.items():
            text = text.replace("{{" + key + "}}", value)
        dst = LAUNCHD_DST / template.name
        loaded = launchctl("print", f"{domain}/{label}").returncode == 0
        if loaded and dst.is_file() and dst.read_text() == text:
            continue
        pid = job_pid(f"{domain}/{label}") if loaded else None
        if pid is not None and inside(pid):
            if not force:
                error(
                    f"{label} changed, but this install runs inside it, so reloading it would end this "
                    "session before it is loaded again; ask the user, then re-run with --force"
                )
                continue
            dst.write_text(text)
            log = reload_detached(domain, label, dst)
            say(f"reloading {label} from {dst} in a detached process in 2 s; this session will end. Log: {log}")
            continue
        dst.write_text(text)
        if loaded:
            launchctl("bootout", f"{domain}/{label}")
        for _ in range(10):  # bootout finishes asynchronously; bootstrap fails until it has
            r = launchctl("bootstrap", domain, str(dst))
            if r.returncode == 0:
                break
            time.sleep(0.5)
        else:
            error(f"failed to load {label}: {r.stderr.strip()}")
            continue
        say(f"loaded {label} from {dst}")


def install_git_hooks() -> None:
    command = ("git", "-C", str(REPO), "config")
    current = run(*command, "--get", "core.hooksPath")
    if current.returncode == 0:
        return
    if current.returncode != 1:
        error(f"reading core.hooksPath failed: {current.stderr.strip()}")
        return
    if run_checked(*command, "--local", "core.hooksPath", "tools/structure/git-hooks"):
        say("set core.hooksPath to tools/structure/git-hooks")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="repo-install", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--no-launchd", action="store_true", help="do not install or reload LaunchAgents")
    parser.add_argument(
        "--force", action="store_true", help="reload a LaunchAgent this install runs inside, ending this session"
    )
    args = parser.parse_args()

    subprocess.run([str(TOOLS_DIR / "agent-structure/bin/structure"), "sync"], cwd=REPO, check=True)
    if not args.no_launchd:
        install_launchd(args.force)
    install_git_hooks()

    if errors:
        sys.exit(f"{len(errors)} error(s); see above")
    if not changed:
        print("up to date")


if __name__ == "__main__":
    main()
