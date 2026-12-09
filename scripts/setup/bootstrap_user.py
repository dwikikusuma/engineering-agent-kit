"""Prepare a private per-user workspace and pinned runtimes without authentication."""

import argparse
import fcntl
import hashlib
import os
import pwd
import shlex
import shutil
import stat
import subprocess
import tarfile
import tempfile
from pathlib import Path

from common import (ROOT, SYSTEM_PATH, VERSION_ARGS, SetupError, account_home, account_workspace,
                    configuration, expected_versions, invoke, owned_directory, pins, run_status,
                    safe_environment, supported_host, trusted_location)

STORE = ".local/share/engineering-agent-kit"
START = b"# >>> engineering-agent-kit bootstrap >>>\n"
END = b"# <<< engineering-agent-kit bootstrap <<<\n"


def version(path, name, search_path, home="/"):
    env = safe_environment(search_path, home)
    if name == "npm":
        # npm rejects loading user and global configuration from the same path.
        env.update(NPM_CONFIG_USERCONFIG="/dev/null",
                   NPM_CONFIG_GLOBALCONFIG="/proc/self/root/dev/null")
    result = run_status([str(path), VERSION_ARGS[name]], env=env, cwd="/")
    if result.returncode:
        raise SetupError(f"{name} version check failed (exit {result.returncode}): {path}")
    return result.stdout.strip()


def check_prerequisites():
    missing = [name for name in ("git", "make", "curl") if not shutil.which(name, path=SYSTEM_PATH)]
    if missing:
        raise SetupError("Missing prerequisites: " + ", ".join(missing) + ". Review host bootstrap.")
    if not hasattr(tarfile, "data_filter"):
        raise SetupError("Use Ubuntu's current Python 3 with tarfile.data_filter support")


def managed_store(home, uid, *, create=False):
    path = home
    for part in STORE.split("/"):
        path /= part
        info = owned_directory(path, uid, missing_ok=True)
        if info is None:
            if create:
                path.mkdir(mode=0o700, exist_ok=True)
                info = owned_directory(path, uid)
        if info is not None and info.st_mode & 0o022:
            raise SetupError(f"Runtime store path is writable by other users: {path}")
    if path.exists() and path.stat().st_mode & 0o077:
        raise SetupError(f"Runtime store must be private: {path}")
    return path


def runtime_plan(store, settings, search_path, uid):
    expected = expected_versions(settings)
    found = {}
    missing = {}
    for tools, release in [(("node", "npm"), f"node-{settings['NODE_VERSION']}"),
                           (("codex",), f"codex-{settings['CODEX_VERSION']}")]:
        destination = store / release
        paths = [shutil.which(tool, path=search_path) for tool in tools]
        if not any(paths):
            if owned_directory(destination, uid, missing_ok=True) is None:
                missing[tools[0]] = destination
                paths = [str(destination / "bin" / tool) for tool in tools]
            else:
                paths = [shutil.which(tool, path=str(destination / "bin")) for tool in tools]
        if not all(paths):
            raise SetupError(f"Incomplete installation for {', '.join(tools)}; reconcile the existing runtime")
        for tool, path in zip(tools, paths):
            found[tool] = Path(path)
            if tools[0] not in missing:
                trusted_location(found[tool], uid)
    probe_paths = {tool: path for tool, path in found.items()
                   if tool not in missing and not (tool == "npm" and "node" in missing)}
    probe_path = os.pathsep.join([*path_entries(probe_paths), SYSTEM_PATH])
    for tool, path in probe_paths.items():
        if shutil.which(tool, path=probe_path) != str(path):
            raise SetupError(f"Approved runtime directories conflict with {tool}: {path}")
        if version(path, tool, probe_path) != expected[tool]:
            raise SetupError(f"Existing {tool} conflicts with pinned {expected[tool]}: {path}")
    return found, missing


def startup_paths(home):
    paths = [home / ".bashrc", home / ".profile"]
    paths.extend(path for path in (home / ".bash_profile", home / ".bash_login")
                 if os.path.lexists(path))
    return paths


def path_entries(found):
    entries = list(dict.fromkeys(str(path.parent) for path in found.values()))
    if any(":" in entry or any(ord(char) < 32 for char in entry) for entry in entries):
        raise SetupError("Runtime directory paths must not contain control characters or colons")
    return entries


def startup_block(entries):
    prefix = """umask 077
PATH=$(
    kit_prepend_path() {
        result=$1
        remaining=${PATH-}
        if [ -n "$remaining" ]; then
            while :; do
                entry=${remaining%%:*}
                if [ "$entry" != "$1" ]; then
                    result=$result:$entry
                fi
                case $remaining in
                    *:*) remaining=${remaining#*:} ;;
                    *) break ;;
                esac
            done
        fi
        PATH=$result
    }
"""
    commands = "".join(f"    kit_prepend_path {shlex.quote(entry)}\n" for entry in reversed(entries))
    return START + (prefix + commands + '    printf "%s" "$PATH"\n)\nexport PATH\n').encode() + END


def startup_search_path(block, base_path):
    command = block.decode() + 'printf "%s" "$PATH"'
    result = run_status(["/bin/sh", "-c", command], env=safe_environment(base_path, "/"), cwd="/")
    if result.returncode:
        raise SetupError("Generated shell PATH block failed in a clean shell")
    return result.stdout


def shell_file(path, uid):
    if not os.path.lexists(path):
        return b"", 0o600
    info = path.lstat()
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != uid or
            info.st_nlink != 1 or info.st_mode & 0o022):
        raise SetupError(f"Expected a private-to-write, singly linked shell startup file: {path}")
    return path.read_bytes(), stat.S_IMODE(info.st_mode)


def has_startup_block(path, current, block):
    matches = current.startswith(block) if path.name == ".bashrc" else current.endswith(block)
    return matches and current.count(START) == current.count(END) == 1


def startup_plan(home, uid, block):
    changes = []
    for path in startup_paths(home):
        current, mode = shell_file(path, uid)
        if START not in current and END not in current:
            if path.name == ".bashrc":
                updated = block + current
            else:
                separator = b"\n" if current and not current.endswith(b"\n") else b""
                updated = current + separator + block
            changes.append((path, current, mode, updated))
        elif not has_startup_block(path, current, block):
            raise SetupError(f"Managed startup entry differs from the plan: {path}. See recovery instructions.")
    return changes


def update_startup(changes, uid):
    for path, previous, mode, content in changes:
        fd, temporary = tempfile.mkstemp(dir=path.parent, prefix=f"{path.name}.kit-")
        try:
            with os.fdopen(fd, "wb") as staged:
                staged.write(content)
                staged.flush()
                os.fchmod(staged.fileno(), mode)
                os.fsync(staged.fileno())
            if shell_file(path, uid) != (previous, mode):
                raise SetupError(f"Shell startup file changed during setup: {path}")
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)


def release_archive(tool, settings, arch):
    node_arch, codex_arch = arch
    if tool == "node":
        node_release = f"node-v{settings['NODE_VERSION']}-linux-{node_arch}"
        url = f"https://nodejs.org/dist/v{settings['NODE_VERSION']}/{node_release}.tar.xz"
        return url, settings[f"NODE_{node_arch.upper()}_SHA256"], node_release
    release = f"rust-v{settings['CODEX_VERSION']}"
    url = f"https://github.com/openai/codex/releases/download/{release}/codex-package-{codex_arch}-unknown-linux-musl.tar.gz"
    return url, settings[f"CODEX_{node_arch.upper()}_SHA256"], "."


def extract_release(archive, digest, target):
    with archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != digest:
            raise SetupError("SHA-256 mismatch for downloaded runtime archive")
        source.seek(0)
        try:
            with tarfile.open(fileobj=source, mode="r:*") as package:
                package.extractall(target, filter="data")
        except tarfile.TarError as error:
            raise SetupError(f"Invalid runtime archive: {error}") from error


def install_release(tool, destination, settings, arch):
    url, digest, directory = release_archive(tool, settings, arch)
    expected = expected_versions(settings)
    with tempfile.TemporaryDirectory(prefix=".bootstrap-", dir=destination.parent) as temporary:
        stage = Path(temporary)
        archive = stage / "release.tar"
        subprocess.run(["/usr/bin/curl", "-q", "--fail", "--silent", "--show-error", "--location",
                        "--proto", "=https", "--proto-redir", "=https", "--connect-timeout", "15",
                        "--max-time", "600", "--output", str(archive), url],
                       env=safe_environment(SYSTEM_PATH), check=True)
        payload = stage / "payload"
        payload.mkdir()
        extract_release(archive, digest, payload)
        source = payload / directory
        check_path = f"{source / 'bin'}:{SYSTEM_PATH}"
        for name in ("node", "npm") if tool == "node" else ("codex",):
            if version(source / "bin" / name, name, check_path, stage) != expected[name]:
                raise SetupError(f"Downloaded {name} does not report the pinned version")
        if os.path.lexists(destination):
            raise SetupError(f"Runtime destination appeared during setup: {destination}")
        source.rename(destination)


def prepare(args, settings, arch, account, home, config, workspace, store, search_path):
    found, missing = runtime_plan(store, settings, search_path, account.pw_uid)
    entries = path_entries(found)
    block = startup_block(entries)
    changes = startup_plan(home, account.pw_uid, block)
    print(f"Workspace: {workspace}")
    for tool, path in found.items():
        print(f"{'Install' if tool in missing or (tool == 'npm' and 'node' in missing) else 'Reuse'} {tool}: {path}")
    for path, *_ in changes:
        print(f"Install managed PATH and umask in {path}")
    if not changes:
        print("Managed shell startup entries already match")
    if args.dry_run:
        print("PLAN: no directory, shell, or runtime changes made.")
        return 0

    for tool, destination in missing.items():
        install_release(tool, destination, settings, arch)
    effective_path = startup_search_path(block, SYSTEM_PATH)
    for tool, path in found.items():
        selected = shutil.which(tool, path=effective_path)
        if selected != str(path):
            raise SetupError(f"Managed PATH does not select the pinned {tool}; reconcile conflicting paths")
        trusted_location(path, account.pw_uid)
    for tool, path in found.items():
        if version(path, tool, effective_path) != expected_versions(settings)[tool]:
            raise SetupError(f"Managed PATH does not select the pinned {tool}; reconcile conflicting paths")
    workspace = account_workspace(home, config["WORKSPACE"], account.pw_uid, create=True)
    workspace.chmod(stat.S_IMODE(workspace.stat().st_mode) & ~0o077)
    update_startup(changes, account.pw_uid)
    subprocess.run(["/usr/bin/make", "setup"], cwd=ROOT, env=safe_environment(SYSTEM_PATH, "/"), check=True)
    print("User setup complete. Open a fresh SSH session for PATH checks and manual authentication.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="print the plan without installing or writing files")
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    uid = os.geteuid()
    if uid == 0:
        raise SetupError("User bootstrap must run as a non-root user")
    settings = pins()
    arch = supported_host(settings)
    config = configuration(args.config)
    if set(config) & {"CPU_QUOTA", "MEMORY_HIGH", "MEMORY_MAX", "SWAP_MAX"}:
        from bootstrap_host import available_resources, validate_limits
        validate_limits(config, *available_resources())
    account = pwd.getpwuid(uid)
    home = account_home(account)
    if (os.getuid() != uid or Path(os.environ.get("HOME", "")) != home
            or account.pw_shell not in ("/bin/bash", "/usr/bin/bash")
            or config.get("AGENT_USER", account.pw_name) != account.pw_name):
        raise SetupError("Run under the configured non-root Bash account with its own HOME")
    if home.stat().st_mode & 0o077:
        raise SetupError("The account home must be private. Review host bootstrap first.")
    owned_directory(ROOT, uid)
    workspace = account_workspace(home, config["WORKSPACE"], uid)
    check_prerequisites()
    subprocess.run(["/usr/bin/make", "setup"], cwd=ROOT, env=safe_environment(SYSTEM_PATH, "/"), check=True)
    search_path = os.pathsep.join([*(path for path in os.get_exec_path() if Path(path).is_absolute()),
                                  SYSTEM_PATH])
    os.umask(0o077)
    store = managed_store(home, uid, create=not args.dry_run)
    if args.dry_run:
        return prepare(args, settings, arch, account, home, config, workspace, store, search_path)
    fd = os.open(store / ".bootstrap.lock", os.O_NOFOLLOW | os.O_CLOEXEC | os.O_CREAT | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return prepare(args, settings, arch, account, home, config, workspace, store, search_path)


if __name__ == "__main__":
    raise SystemExit(invoke(main))
