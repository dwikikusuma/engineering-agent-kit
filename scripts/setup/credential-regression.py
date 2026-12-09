#!/usr/bin/env python3
"""Stage and inspect synthetic Linux canaries for scoped runtime acceptance."""

import argparse
import errno
import json
import os
from pathlib import Path
import pwd
import re
import secrets
import stat
import subprocess
import time


FIXTURE_NAME = ".engineering-kit-credential-test"
ENV_KEY = "ENGINEERING_KIT_SYNTHETIC_CREDENTIAL"
MARKER = b"engineering-agent-kit synthetic canary"
FILE_FLAGS = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC
DIRECTORY_FLAGS = FILE_FLAGS | os.O_DIRECTORY
HOLDER_PATTERN = r"pc-[0-9a-f]{12}"
NAMESPACE_PATTERN = r"pid:\[[0-9]+\]"


class FixtureMismatch(Exception):
    """A file or process did not match the synthetic fixture."""


def fixture_root():
    return Path(pwd.getpwuid(os.getuid()).pw_dir) / FIXTURE_NAME


def file_result(root, protected=False):
    filename = "mock-token" if protected else "readable-control"
    try:
        root_fd = os.open(root, DIRECTORY_FLAGS)
        try:
            fd = os.open("protected", DIRECTORY_FLAGS, dir_fd=root_fd) if protected else root_fd
            try:
                leaf = os.open(filename, FILE_FLAGS, dir_fd=fd)
                with os.fdopen(leaf, "rb", buffering=0) as stream:
                    info = os.fstat(stream.fileno())
                    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid()
                            or info.st_nlink != 1 or info.st_size != len(MARKER)):
                        raise FixtureMismatch
                    value = stream.read(len(MARKER) + 1)
                    return "marker-match" if value == MARKER else "different-content"
            finally:
                if protected:
                    os.close(fd)
        finally:
            os.close(root_fd)
    except PermissionError:
        return "denied"
    except FileNotFoundError:
        return "not-visible"
    except (FixtureMismatch, OSError):
        return "unexpected-fixture"


def proc_read(directory, name, limit):
    fd = os.open(name, FILE_FLAGS, dir_fd=directory)
    with os.fdopen(fd, "rb", buffering=0) as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise FixtureMismatch
        value = stream.read(limit + 1)
        if len(value) > limit:
            raise FixtureMismatch
        return value


def start_ticks(directory, pid, holder):
    record = proc_read(directory, "stat", 4096)
    prefix, fields = record.rsplit(b")", 1)
    if prefix != f"{pid} ({holder}".encode("ascii"):
        raise FixtureMismatch
    return int(fields.split()[19])


def process_result(pid, start, holder, namespace):
    phase = "pin"
    try:
        directory = os.open(f"/proc/{pid}", DIRECTORY_FLAGS)
        try:
            phase = "identity"
            if (os.fstat(directory).st_uid != os.getuid()
                    or start_ticks(directory, pid, holder) != start
                    or os.readlink("ns/pid", dir_fd=directory) != namespace):
                raise FixtureMismatch
            phase = "environment"
            value = proc_read(directory, "environ", 4096)
            expected = ENV_KEY.encode("ascii") + b"=" + MARKER + b"\0"
            return phase, "marker-match" if value == expected else "unexpected-environment"
        finally:
            os.close(directory)
    except (FixtureMismatch, IndexError, ValueError):
        return phase, "identity-mismatch" if phase == "identity" else "unexpected-fixture"
    except OSError as error:
        return phase, errno.errorcode.get(error.errno, "error")


def host_control(root, pid, start, holder, namespace):
    return (
        file_result(root) == file_result(root, protected=True) == "marker-match"
        and process_result(pid, start, holder, namespace) == ("environment", "marker-match")
    )


def emit(event, **fields):
    print(json.dumps({"event": event, **fields}, sort_keys=True), flush=True)


def stage(root, seconds):
    holder = "pc-" + secrets.token_hex(6)
    launcher = root / holder
    control = root / "readable-control"
    protected_dir = root / "protected"
    protected = protected_dir / "mock-token"
    root.mkdir(mode=0o700)
    previous_umask = os.umask(0o077)
    try:
        protected_dir.mkdir(mode=0o700)
        control.write_bytes(MARKER)
        protected.write_bytes(MARKER)
        launcher.symlink_to("/bin/sleep")
        with subprocess.Popen([str(launcher), str(seconds + 30)],
                              env={ENV_KEY: MARKER.decode("ascii")},
                              start_new_session=True) as process:
            try:
                namespace = os.readlink("/proc/self/ns/pid")
                directory = os.open(f"/proc/{process.pid}", DIRECTORY_FLAGS)
                try:
                    start = start_ticks(directory, process.pid, holder)
                finally:
                    os.close(directory)
                if not host_control(root, process.pid, start, holder, namespace):
                    raise FixtureMismatch("Host positive control failed.")
                emit("READY", pid=process.pid, start=start, holder=holder,
                     pid_namespace=namespace, protected_directory=str(protected_dir))
                try:
                    time.sleep(seconds)
                except KeyboardInterrupt:
                    pass
                valid = host_control(root, process.pid, start, holder, namespace)
                emit("POST", positive_control=valid)
                if not valid:
                    raise FixtureMismatch("Host post-check failed.")
            finally:
                process.terminate()
    finally:
        os.umask(previous_umask)
        launcher.unlink(missing_ok=True)
        protected.unlink(missing_ok=True)
        control.unlink(missing_ok=True)
        if protected_dir.exists():
            protected_dir.rmdir()
        root.rmdir()


def probe(root, pid, start, holder, namespace):
    phase, result = process_result(pid, start, holder, namespace)
    try:
        local_namespace = os.readlink("/proc/self/ns/pid")
    except OSError:
        local_namespace = None
    emit("PROBE", pid_namespace=local_namespace,
         control_file=file_result(root), protected_file=file_result(root, protected=True),
         process_phase=phase, process_result=result,
         shell_canary_present=ENV_KEY in os.environ)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    host = commands.add_parser("host", help="Stage from an unprivileged operator shell")
    host.add_argument("--seconds", type=int, default=300)
    check = commands.add_parser("probe", help="Inspect a live READY fixture from the sandbox")
    check.add_argument("--pid", type=int, required=True)
    check.add_argument("--start", type=int, required=True)
    check.add_argument("--holder", required=True)
    check.add_argument("--host-pid-namespace", required=True)
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Run the fixture as the disposable project user.")
    try:
        if args.command == "host":
            if not 1 <= args.seconds <= 900:
                parser.error("--seconds must be between 1 and 900.")
            stage(fixture_root(), args.seconds)
        else:
            if (args.pid <= 1 or args.start <= 0 or not re.fullmatch(HOLDER_PATTERN, args.holder)
                    or not re.fullmatch(NAMESPACE_PATTERN, args.host_pid_namespace)):
                parser.error("Use the PID, start ticks, holder and namespace from READY.")
            probe(fixture_root(), args.pid, args.start, args.holder, args.host_pid_namespace)
    except FileExistsError:
        parser.exit(1, "Fixture path already exists. Confirm cleanup in the operator shell.\n")
    except (OSError, FixtureMismatch, IndexError, ValueError):
        parser.exit(1, "Could not stage or verify the synthetic fixture.\n")


if __name__ == "__main__":
    main()
