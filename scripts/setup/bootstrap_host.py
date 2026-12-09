"""Plan or explicitly apply administrator-owned Ubuntu prerequisites."""

import argparse
import fcntl
import os
import pwd
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

from common import (LIMITS, SetupError, account_home, account_workspace, configuration,
                    invoke, pins, run_status, supported_host, trusted_location)

PACKAGES = ("ca-certificates", "curl", "git", "make", "openssh-client",
            "python3-yaml", "python3-markdown-it")
SYSTEMD = Path("/etc/systemd/system")
CGROUP = Path("/sys/fs/cgroup")
DROP_IN = "60-engineering-agent-kit.conf"
RESOURCE_PROPERTIES = re.compile(
    r"^\s*(CPUQuota(?:PeriodSec)?|AllowedCPUs|MemoryHigh|MemoryMax|MemoryLimit|MemorySwapMax)\s*=",
    re.MULTILINE,
)


def size_bytes(value):
    match = re.fullmatch(r"(0|[1-9][0-9]{0,12})([KMG]?)", value)
    if not match:
        raise SetupError("Memory and swap values must be bytes or integers with K, M or G suffixes")
    return int(match[1]) * {"": 1, "K": 2**10, "M": 2**20, "G": 2**30}[match[2]]


def validate_limits(settings, cpus, ram, swap):
    supplied = set(LIMITS) & settings.keys()
    if not supplied:
        return {}
    if supplied != set(LIMITS):
        raise SetupError("Set CPU_QUOTA, MEMORY_HIGH, MEMORY_MAX and SWAP_MAX together")
    quota, high, maximum, swap_max = (settings[key] for key in LIMITS)
    if not re.fullmatch(r"[1-9][0-9]{0,6}%", quota) or int(quota[:-1]) > cpus * 100:
        raise SetupError(f"CPU_QUOTA must be between 1% and {cpus * 100}%")
    if not 0 < size_bytes(high) <= size_bytes(maximum) <= ram:
        raise SetupError("Require 0 < MEMORY_HIGH <= MEMORY_MAX <= host RAM")
    if size_bytes(swap_max) > swap:
        raise SetupError("SWAP_MAX exceeds the host's configured swap")
    return dict(zip(("CPUQuota", "MemoryHigh", "MemoryMax", "MemorySwapMax"),
                    (quota, high, maximum, swap_max)))


def available_resources():
    fields = dict(re.findall(r"^(MemTotal|SwapTotal):\s+(\d+) kB$", Path("/proc/meminfo").read_text(),
                             re.MULTILINE))
    if fields.keys() != {"MemTotal", "SwapTotal"}:
        raise SetupError("Cannot determine physical RAM and configured swap from /proc/meminfo")
    return len(os.sched_getaffinity(0)), int(fields["MemTotal"]) * 1024, int(fields["SwapTotal"]) * 1024


def missing_packages():
    missing = []
    for package in PACKAGES:
        result = run_status(["dpkg-query", "-W", "-f=${Status}", package])
        if result.returncode or result.stdout != "install ok installed":
            missing.append(package)
    return missing


def local_account(name):
    try:
        account = pwd.getpwnam(name)
    except KeyError:
        return None
    local = run_status(["getent", "-s", "files", "passwd", name])
    fields = local.stdout.rstrip("\n").split(":")
    if (local.returncode or len(fields) != 7 or
            (fields[0], fields[2], fields[3], fields[5], fields[6]) !=
            (name, str(account.pw_uid), str(account.pw_gid), account.pw_dir, account.pw_shell)):
        raise SetupError("An existing account must resolve to a local passwd entry")
    if account.pw_uid < 1000 or account.pw_shell not in ("/bin/bash", "/usr/bin/bash"):
        raise SetupError("The agent account must be a regular non-root Bash account (UID >= 1000)")
    local_accounts = run_status(["getent", "-s", "files", "passwd"])
    local_uids = [entry.split(":")[0] for entry in local_accounts.stdout.splitlines()
                  if len(entry.split(":")) == 7 and entry.split(":")[2] == str(account.pw_uid)]
    if local_accounts.returncode or local_uids != [name] or pwd.getpwuid(account.pw_uid).pw_name != name:
        raise SetupError("The agent account must have a unique local UID")
    return account


def root_directory(path, *, missing_ok=False):
    if missing_ok and not os.path.lexists(path):
        return
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
        raise SetupError(f"Expected a root-controlled systemd directory: {path}")


def proposed_drop_in(uid, properties, unit_paths):
    unit = f"user-{uid}.slice"
    destination = SYSTEMD / f"{unit}.d" / DROP_IN
    content = "# Managed by engineering-agent-kit bootstrap-host\n[Slice]\n"
    content += "".join(f"{key}={value}\n" for key, value in properties.items())
    root_directory(SYSTEMD)
    root_directory(destination.parent, missing_ok=True)
    present = os.path.lexists(destination)
    if present:
        info = destination.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022
                or destination.read_text() != content):
            raise SetupError(f"Existing drop-in differs from this plan. Review and recover it first: {destination}")
    for directory in unit_paths:
        files = [directory / unit]
        for name in (f"{unit}.d", "user-.slice.d", "slice.d"):
            files.extend((directory / name).glob("*.conf"))
        for path in files:
            if path == destination or not os.path.lexists(path):
                continue
            if path.name == DROP_IN:
                raise SetupError(f"Existing drop-in with the same basename would conflict: {path}")
            if path.is_symlink() or not path.is_file():
                raise SetupError(f"Review existing systemd unit or drop-in before applying: {path}")
            if RESOURCE_PROPERTIES.search(path.read_text(encoding="utf-8")):
                raise SetupError(f"Existing systemd resource settings require administrator review: {path}")
    return destination, content, present


def systemd_unit_paths():
    if not Path("/run/systemd/system").is_dir() or not (CGROUP / "cgroup.controllers").is_file():
        raise SetupError("Resource limits require a running systemd system manager and cgroup v2")
    if not {"cpu", "memory"} <= set((CGROUP / "cgroup.controllers").read_text().split()):
        raise SetupError("The CPU and memory cgroup controllers must be available")
    manager = run_status(["systemctl", "show", "--property=Version", "--value"])
    paths = run_status(["systemd-analyze", "--system", "unit-paths"])
    if manager.returncode or not manager.stdout.strip() or paths.returncode or not paths.stdout.strip():
        raise SetupError("Cannot inspect the systemd system manager and its unit paths")
    return [Path(line) for line in paths.stdout.splitlines()]


def install_drop_in(plan):
    destination, content, present = plan
    if not present:
        destination.parent.mkdir(mode=0o755, exist_ok=True)
        root_directory(destination.parent)
        with tempfile.NamedTemporaryFile(mode="w", dir=destination.parent) as staged:
            staged.write(content)
            staged.flush()
            os.fchmod(staged.fileno(), 0o644)
            os.fsync(staged.fileno())
            os.link(staged.name, destination)
    # An earlier apply may have published the file before a failed or interrupted reload.
    subprocess.run(["systemctl", "daemon-reload"], check=True)


def privatize(home, workspace, account):
    # The child loses root before touching any user-controlled path.
    child = os.fork()
    if child == 0:
        try:
            os.setgroups([])
            os.setgid(account.pw_gid)
            os.setuid(account.pw_uid)
            os.umask(0o077)
            account_home(account)
            path = account_workspace(home, workspace, account.pw_uid, create=True)
            for directory in (home, path):
                mode = stat.S_IMODE(directory.stat().st_mode)
                if mode & 0o077:
                    directory.chmod(mode & ~0o077)
        except (SetupError, OSError) as error:
            print(f"ERROR: {error}", file=sys.stderr, flush=True)
            os._exit(1)
        os._exit(0)
    _, status = os.waitpid(child, 0)
    if status:
        raise SetupError("Private directory setup failed under the target UID")


def provision(args, settings):
    name = settings.get("AGENT_USER")
    if not name or name == "root":
        raise SetupError("Host bootstrap requires a non-root AGENT_USER in --config")
    account = local_account(name)
    if account is None:
        if not args.create_user:
            raise SetupError("Account does not exist. Review the plan with --create-user")
        home = Path("/home") / name
        if Path("/home").resolve() != Path("/home") or os.path.lexists(home):
            raise SetupError("Refusing to adopt an existing or aliased home for a new account")
        root_directory(Path("/home"))
        print(f"Create a local Bash account {name} with a private home at {home}")
    else:
        home = account_home(account)
        account_workspace(home, settings["WORKSPACE"], account.pw_uid)
        print(f"Preserve existing account {name} (UID {account.pw_uid}) and its files")
        if {"sudo", "admin", "wheel"} & set(run_status(["id", "-Gn", name]).stdout.split()):
            print("WARN: target is in an administrator group and is outside ordinary user isolation")
    print(f"Ensure private directories: {home} and {home / settings['WORKSPACE']} (no recursive changes)")
    if account:
        for path in (home, home / settings["WORKSPACE"]):
            if path.exists():
                print(f"Current mode {stat.S_IMODE(path.stat().st_mode):04o}: {path}")

    limits = validate_limits(settings, *available_resources()) if set(LIMITS) & settings.keys() else {}
    paths = systemd_unit_paths() if limits else []
    drop_in = proposed_drop_in(account.pw_uid, limits, paths) if limits and account else None
    if limits:
        print("Target slice settings: " + ", ".join(f"{key}={value}" for key, value in limits.items()))
        if drop_in:
            print(("Keep " if drop_in[2] else "Create ") + str(drop_in[0]))
        else:
            print("Check drop-in conflicts after the new account receives a UID")
        print("Reload the systemd manager on apply")
    else:
        print("No systemd resource changes requested")

    packages = missing_packages()
    print("Install missing system packages: " + ", ".join(packages) if packages else "System packages already present")
    if not args.apply:
        print("PLAN: no host changes made. Apply requires a human administrator and --apply.")
        return 0

    if packages:
        subprocess.run(["apt-get", "update"], check=True)
        subprocess.run(["apt-get", "install", "--no-install-recommends", *packages], check=True)
    if account is None:
        subprocess.run(["useradd", "--create-home", "--home-dir", str(home), "--user-group",
                        "--shell", "/bin/bash", "-K", "HOME_MODE=0700", "--", name], check=True)
        account = local_account(name)
        if account is None:
            raise SetupError("Created account could not be resolved")
        if limits:
            drop_in = proposed_drop_in(account.pw_uid, limits, paths)
    privatize(home, settings["WORKSPACE"], account)
    if drop_in:
        install_drop_in(drop_in)
    print("Host setup complete. Start a fresh agent session and verify effective limits.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="read-only plan (default)")
    mode.add_argument("--apply", action="store_true", help="apply as a human administrator")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--create-user", action="store_true", help="allow creation if the account is absent")
    args = parser.parse_args()
    if args.apply and os.geteuid() != 0:
        raise SetupError("Host --apply requires effective UID 0")
    supported_host(pins())
    if args.apply:
        trusted_location(args.config.absolute(), 0)
    settings = configuration(args.config)
    if not args.apply:
        return provision(args, settings)
    fd = os.open("/run/engineering-agent-kit-bootstrap.lock",
                 os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return provision(args, settings)


if __name__ == "__main__":
    raise SystemExit(invoke(main))
