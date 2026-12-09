"""Shared data parsing and filesystem checks for the Ubuntu setup commands."""

import os
import platform
import re
import stat
import subprocess
import sys
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SYSTEM_PATH = "/usr/sbin:/usr/bin:/sbin:/bin"
SETTINGS = {"AGENT_USER", "WORKSPACE", "CPU_QUOTA", "MEMORY_HIGH", "MEMORY_MAX", "SWAP_MAX"}
LIMITS = ("CPU_QUOTA", "MEMORY_HIGH", "MEMORY_MAX", "SWAP_MAX")
ARCHES = {"x86_64": ("x64", "x86_64"), "aarch64": ("arm64", "aarch64")}
PIN_FIELDS = {
    "OS_ID": r"ubuntu", "OS_VERSION": r"24\.04", "PYTHON_MIN": r"3\.11",
    **dict.fromkeys(("NODE_VERSION", "NPM_VERSION", "CODEX_VERSION"), r"[0-9]+\.[0-9]+\.[0-9]+"),
    **dict.fromkeys((f"{tool}_{arch}_SHA256" for tool in ("NODE", "CODEX")
                     for arch in ("X64", "ARM64")), r"[a-f0-9]{64}"),
}
VERSION_ARGS = {"node": "--version", "npm": "--version", "codex": "--version"}
COMMAND_TIMEOUT = 15


class SetupError(Exception):
    pass


def read_settings(path, keys):
    values = {}
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    with os.fdopen(fd, "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise SetupError(f"Expected a regular configuration file: {path}")
        content = source.read(16_385)
    if len(content) > 16_384:
        raise SetupError(f"Configuration exceeds 16 KiB: {path}")
    for line_number, line in enumerate(content.decode("utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = re.fullmatch(r"([A-Z][A-Z_0-9]*)=([a-zA-Z0-9_./%+-]+)", line)
        if not match or match[1] not in keys or match[1] in values:
            raise SetupError(f"{path}:{line_number}: expected a unique supported KEY=value assignment")
        values[match[1]] = match[2]
    return values


def pins():
    path = ROOT / "config/versions.env"
    settings = read_settings(path, PIN_FIELDS)
    for key, pattern in PIN_FIELDS.items():
        if not re.fullmatch(pattern, settings.get(key, "")):
            raise SetupError(f"{path}: missing or invalid {key}")
    return settings


def os_release(path=Path("/etc/os-release")):
    fields = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r'(ID|VERSION_ID)=("?)([a-zA-Z0-9._-]+)\2', line)
        if match:
            fields[match[1]] = match[3]
    return fields.get("ID", "unknown"), fields.get("VERSION_ID", "unknown")


def supported_host(settings, release=None, machine=None):
    release = os_release() if release is None else release
    machine = platform.machine() if machine is None else machine
    if release != (settings["OS_ID"], settings["OS_VERSION"]) or machine not in ARCHES:
        raise SetupError("Supported host: Ubuntu 24.04 on x86_64 or aarch64")
    return ARCHES[machine]


def workspace_parts(value):
    parts = value.split("/")
    if any(not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,127}", part) for part in parts):
        raise SetupError("WORKSPACE must be a safe relative path inside the home directory")
    return parts


def configuration(path):
    settings = read_settings(path, SETTINGS) if path else {}
    settings.setdefault("WORKSPACE", "workspace")
    workspace_parts(settings["WORKSPACE"])
    if "AGENT_USER" in settings and not re.fullmatch(r"[a-z_][a-z0-9_-]{0,30}", settings["AGENT_USER"]):
        raise SetupError("AGENT_USER must be a valid local Linux account name")
    return settings


def owned_directory(path, uid, *, missing_ok=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        if missing_ok:
            return None
        raise
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != uid:
        raise SetupError(f"Expected a non-symlink directory owned by UID {uid}: {path}")
    return info


def trusted_location(path, uid, *, directory=False):
    """Require trusted ownership along the entire path and symlink chain."""
    if not path.is_absolute():
        raise SetupError(f"Expected an absolute path: {path}")
    original = path
    pending = deque(path.parts[1:])
    path = Path("/")
    links = 0
    while pending:
        part = pending.popleft()
        if part == "..":
            path = path.parent
            continue
        candidate = path / part
        info = candidate.lstat()
        if info.st_uid not in (0, uid):
            raise SetupError(f"Path is owned by an unexpected account: {candidate}")
        if stat.S_ISLNK(info.st_mode):
            links += 1
            if links > 40:
                raise SetupError(f"Too many symbolic links: {original}")
            target = Path(os.readlink(candidate))
            if target.is_absolute():
                path = Path("/")
            pending.extendleft(reversed(target.parts[1:] if target.is_absolute() else target.parts))
            continue
        check_type = stat.S_ISDIR if pending or directory else stat.S_ISREG
        if info.st_mode & 0o022 or not check_type(info.st_mode):
            raise SetupError(f"Path is writable by other users or has an unexpected type: {candidate}")
        path = candidate
    return path


def account_home(account, *, missing_ok=False):
    home = Path(account.pw_dir)
    if not home.is_absolute() or home == Path("/") or home != home.resolve():
        raise SetupError("Account home must be an absolute, canonical directory")
    owned_directory(home, account.pw_uid, missing_ok=missing_ok)
    return home


def account_workspace(home, relative, uid, *, create=False):
    path = home
    for part in workspace_parts(relative):
        path /= part
        if owned_directory(path, uid, missing_ok=True) is None and create:
            path.mkdir(mode=0o700, exist_ok=True)
            owned_directory(path, uid)
    return path


def run_status(argv, *, env=None, cwd=None):
    return subprocess.run(argv, env=env, cwd=cwd, text=True, capture_output=True,
                          timeout=COMMAND_TIMEOUT, check=False)


def expected_versions(settings):
    return {"node": f"v{settings['NODE_VERSION']}", "npm": settings["NPM_VERSION"],
            "codex": f"codex-cli {settings['CODEX_VERSION']}"}


def safe_environment(path, home=None):
    result = {"PATH": path, "LANG": "C.UTF-8"}
    if home is not None:
        result["HOME"] = str(home)
    return result


def invoke(action):
    try:
        return action()
    except subprocess.CalledProcessError as error:
        print(f"ERROR: {Path(error.cmd[0]).name} exited with status {error.returncode}", file=sys.stderr)
    except subprocess.TimeoutExpired as error:
        print(f"ERROR: {Path(error.cmd[0]).name} timed out", file=sys.stderr)
    except (SetupError, OSError, UnicodeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1
