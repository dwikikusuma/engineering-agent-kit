"""Read-only host and shell checks. Effective agent runtime requires separate evidence."""

import argparse
import grp
import os
import pwd
import re
import shutil
import stat
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

from bootstrap_host import CGROUP, available_resources, size_bytes, validate_limits
from bootstrap_user import (has_startup_block, path_entries, shell_file, startup_block,
                            startup_paths, version)
from common import (LIMITS, ROOT, SYSTEM_PATH, SetupError, account_home, account_workspace,
                    configuration, expected_versions, invoke, os_release, owned_directory, pins,
                    run_status, safe_environment, supported_host, trusted_location)


class Report:
    def __init__(self):
        self.failed = False

    def on(self, status, subject, detail):
        print(f"{status} {subject}: {detail}")
        self.failed |= status == "FAIL"


def directory_check(report, subject, path, uid):
    info = owned_directory(path, uid, missing_ok=True)
    if info is None:
        report.on("FAIL", subject, "directory is missing")
        return
    mode = stat.S_IMODE(info.st_mode)
    report.on("PASS" if mode & 0o777 == 0o700 else "FAIL", subject, f"owner UID {uid}, mode {mode:04o}")


def cpu_fraction(value):
    quota, period = value.split()
    return None if quota == "max" else Fraction(int(quota), int(period))


def memory_limit(value):
    return None if value == "max" else int(value)


CONTROL_FILES = {"CPU quota": ("cpu.max", cpu_fraction), "Memory high": ("memory.high", memory_limit),
                 "Memory max": ("memory.max", memory_limit), "Swap max": ("memory.swap.max", memory_limit)}


def process_cgroup():
    for line in Path("/proc/self/cgroup").read_text().splitlines():
        if line.startswith("0::/"):
            path = CGROUP / line.removeprefix("0::/").lstrip("/")
            if not path.is_dir() or not path.resolve().is_relative_to(CGROUP):
                return None
            return path
    return None


def resource_controls(report, uid, configured):
    cpus, ram, swap = available_resources()
    report.on("PASS", "Host resources", f"{cpus} available CPUs, {ram // 2**20} MiB RAM, {swap // 2**20} MiB swap")
    if not (CGROUP / "cgroup.controllers").is_file():
        report.on("NOT_APPLICABLE", "Process controls", "cgroup v2 unavailable")
        if configured:
            report.on("FAIL", "Configured ceilings", "require cgroup v2")
        return
    process = process_cgroup()
    if process is None:
        report.on("UNVERIFIED", "Process controls", "cannot resolve this process's cgroup")
        return
    ancestors = [path for path in (process, *process.parents) if path.is_relative_to(CGROUP)]
    slice_name = f"user-{uid}.slice"
    target_slice = CGROUP / "user.slice" / slice_name
    in_slice = target_slice in ancestors
    report.on("PASS" if in_slice else ("FAIL" if configured else "WARN"), "Process placement",
              f"{'inside' if in_slice else 'outside'} {slice_name}")
    expected = {}
    if configured:
        expected = {"CPU quota": Fraction(int(configured["CPUQuota"][:-1]), 100),
                    "Memory high": size_bytes(configured["MemoryHigh"]),
                    "Memory max": size_bytes(configured["MemoryMax"]),
                    "Swap max": size_bytes(configured["MemorySwapMax"])}
    for label, (filename, parse) in CONTROL_FILES.items():
        controller = target_slice / filename
        if label in expected:
            if not controller.is_file():
                report.on("UNVERIFIED", f"User slice {label}", "controller file unavailable")
            else:
                actual = parse(controller.read_text().strip())
                report.on("PASS" if actual == expected[label] else "FAIL", f"User slice {label}",
                          "matches configured value" if actual == expected[label] else "differs from configured value")
        samples = [parse((path / filename).read_text().strip()) for path in ancestors
                   if (path / filename).is_file()]
        if not samples:
            report.on("UNVERIFIED", label, "controller file unavailable in the visible hierarchy")
            continue
        limit = min((value for value in samples if value is not None), default=None)
        if limit is None:
            detail = "no ceiling in visible cgroup ancestors"
        elif label == "CPU quota":
            detail = f"{float(limit * 100):g}% of one logical CPU"
        else:
            detail = f"{limit} bytes"
        if label in expected and (limit is None or limit > expected[label]):
            report.on("FAIL", label, detail + ", exceeds configured ceiling")
        else:
            report.on("PASS" if limit is not None else "WARN", label, detail)


def available_tool(report, tool, search_path, uid):
    path = shutil.which(tool, path=search_path)
    if not path:
        report.on("FAIL", tool, "missing from PATH")
        return None
    try:
        trusted_location(Path(path), uid)
    except (OSError, SetupError):
        report.on("FAIL", tool, "executable is outside approved ownership or write permissions")
        return None
    return Path(path)


def check_runtime(report, settings, search_path, uid):
    for tool, arg in (("git", "--version"), ("make", "--version"), ("ssh", "-V")):
        path = available_tool(report, tool, search_path, uid)
        if path:
            result = run_status([str(path), arg], env=safe_environment(SYSTEM_PATH, "/"), cwd="/")
            report.on("PASS" if not result.returncode else "FAIL", tool,
                      "version command succeeded" if not result.returncode else "version check failed")
    minimum = tuple(map(int, settings["PYTHON_MIN"].split(".")))
    report.on("PASS" if sys.version_info[:2] >= minimum else "FAIL", "Python",
              f"{'.'.join(map(str, sys.version_info[:3]))}, declared minimum {settings['PYTHON_MIN']}")
    expected = expected_versions(settings)
    found = {tool: available_tool(report, tool, search_path, uid) for tool in expected}
    approved = {tool: path for tool, path in found.items() if path}
    probe_path = os.pathsep.join([*path_entries(approved), SYSTEM_PATH])
    if "node" in approved and shutil.which("node", path=probe_path) != str(approved["node"]):
        report.on("FAIL", "Runtime probes", "approved runtime directories conflict with Node.js")
        return {}, SYSTEM_PATH
    verified = {}
    for tool, path in approved.items():
        if tool in {"npm", "codex"} and "node" not in approved:
            report.on("UNVERIFIED", tool, "a trusted Node.js executable is required for possible wrapper")
            continue
        try:
            actual = version(path, tool, probe_path)
        except (SetupError, OSError, subprocess.SubprocessError):
            actual = None
        installed = actual if actual and re.fullmatch(r"(?:v|codex-cli )?[0-9.]+", actual) else "probe failed"
        report.on("PASS" if actual == expected[tool] else "FAIL", tool,
                  f"installed {installed}, declared {expected[tool]}")
        if actual == expected[tool]:
            verified[tool] = path
    return verified, probe_path


def shell_wiring(report, home, uid, found):
    if len(found) != 3:
        report.on("UNVERIFIED", "Non-interactive shell PATH", "requires the pinned Node, npm and Codex versions")
        return
    entries = path_entries(found)
    block = startup_block(entries)
    installed = True
    for path in startup_paths(home):
        contents, _ = shell_file(path, uid)
        if not has_startup_block(path, contents, block):
            installed = False
    # Exercise only generated code with a clean environment. Existing startup code may have side effects.
    payload = (block.decode() if installed else "") + "command -v node && command -v npm && command -v codex"
    result = run_status(["/bin/sh", "-c", payload], env=safe_environment(SYSTEM_PATH, home), cwd="/")
    exact = result.returncode == 0 and result.stdout.splitlines() == [str(path) for path in found.values()]
    if exact:
        detail = "clean shell selects pinned tools with the managed block" if installed else "clean system PATH selects pinned tools"
        report.on("PASS", "Non-interactive shell PATH", detail)
    else:
        status = "FAIL" if installed else "UNVERIFIED"
        report.on(status, "Non-interactive shell PATH", "approved tool paths were not resolved in the clean shell")
    report.on("UNVERIFIED", "Live SSH shell PATH", "use a fresh remote command and non-interactive login from the SSH client")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="compare workspace and limits against a bootstrap config")
    args = parser.parse_args()
    report = Report()
    settings = pins()
    config = configuration(args.config)
    try:
        arch, _ = supported_host(settings)
    except SetupError as error:
        report.on("FAIL", "Operating system and architecture", str(error))
    else:
        report.on("PASS", "Operating system and architecture", f"{' '.join(os_release())}, {arch}")
    uid, gid = os.geteuid(), os.getegid()
    groups = os.getgroups()
    report.on("PASS", "Effective identity", f"UID {uid}, GID {gid}, supplementary GIDs {groups}")
    report.on("PASS" if uid and uid == os.getuid() else "FAIL", "Non-root execution",
              "ordinary user" if uid and uid == os.getuid() else "root or mismatched effective UID")
    account = pwd.getpwuid(uid)
    if config.get("AGENT_USER", account.pw_name) != account.pw_name:
        report.on("FAIL", "Configured user", "does not match effective account")
    for name in ("sudo", "admin", "wheel"):
        try:
            is_admin = grp.getgrnam(name).gr_gid in {*groups, gid}
        except KeyError:
            continue
        if is_admin:
            report.on("WARN", "Group membership", "administrator group present, outside ordinary user isolation")
            break
    home = None
    try:
        home = account_home(account)
        directory_check(report, "Home ownership and permissions", home, uid)
        workspace = account_workspace(home, config["WORKSPACE"], uid)
        directory_check(report, "Workspace ownership and permissions", workspace, uid)
        free = shutil.disk_usage(workspace if workspace.is_dir() else home).free
        report.on("PASS" if free else "FAIL", "Workspace disk", f"{free // 2**20} MiB available")
    except (SetupError, OSError) as error:
        report.on("FAIL", "User directories", str(error))
    try:
        configured = validate_limits(config, *available_resources()) if set(LIMITS) & config.keys() else {}
        resource_controls(report, uid, configured)
    except (OSError, ValueError, SetupError):
        report.on("FAIL" if set(LIMITS) & config.keys() else "UNVERIFIED",
                  "Resource controls", "cannot validate configured limits or read effective controls")

    search_path = os.pathsep.join(entry for entry in os.get_exec_path() if Path(entry).is_absolute())
    found, probe_path = check_runtime(report, settings, search_path, uid)
    if home is not None:
        try:
            shell_wiring(report, home, uid, found)
        except (OSError, SetupError, subprocess.SubprocessError):
            report.on("UNVERIFIED", "Non-interactive shell PATH", "managed wiring could not be validated")

    validation = run_status([sys.executable, "-B", "-E", "-s", "scripts/setup/validate-kit.py"], cwd=ROOT,
                            env=safe_environment(SYSTEM_PATH, "/"))
    report.on("PASS" if validation.returncode == 0 else "FAIL", "Repository integrity", "static validator "
              f"exit {validation.returncode}; run make validate for diagnostics")
    extension = run_status([sys.executable, "-B", "-E", "-s", "scripts/extensions/antislop.py", "status"], cwd=ROOT,
                           env=safe_environment(SYSTEM_PATH, "/"))
    state, message = {0: ("PASS", "installed files verified offline"),
                      3: ("NOT_APPLICABLE", "opt-in extension absent")}.get(
                          extension.returncode, ("WARN", "extension status needs review; run make antislop-status"))
    report.on(state, "Anti-slop", message)

    if "codex" in found:
        auth_help = run_status([str(found["codex"]), "login", "status", "--help"],
                               env=safe_environment(probe_path, "/"), cwd="/")
        message = ("use the supported login status command manually" if auth_help.returncode == 0
                   and "Show login status" in auth_help.stdout else "supported status command not confirmed")
    else:
        message = "Codex CLI unavailable or mismatched"
    report.on("UNVERIFIED", "Codex authentication", message)
    report.on("UNVERIFIED", "GitHub SSH authentication", "manual network check only")
    report.on("UNVERIFIED", "Parent Codex or T3 enforcement", "inspect active runtime policy and tool grants in the running session")
    report.on("UNVERIFIED", "Child execution and enforcement", "ORCH-07 BLOCKED pending actual child execution telemetry")
    return int(report.failed)


if __name__ == "__main__":
    raise SystemExit(invoke(main))
