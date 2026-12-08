#!/usr/bin/env python3
"""Manage the kit's pinned, project-local Anti-slop installation."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys

if sys.version_info < (3, 11):
    sys.exit("Anti-slop requires Python 3.11 or newer.")
import tomllib


KIT = Path(__file__).resolve().parents[2]
UPSTREAM = "https://github.com/miqdadbadjuber/anti-slop"
GIT_PROTOCOL = "https"
SKILLS = ".agents/skills"
RULEBOOK = ".agents/antislop.md"
LICENSE = ".agents/antislop.LICENSE"
RECEIPT = ".agents/antislop-receipt.json"
WORK = ".agents/antislop-work"
DEFAULT = ("antislop", "antislop-ui", "antislop-human", "antislop-layoutmobile")
PROFILES = {"default": DEFAULT, "extended": DEFAULT + ("antislop-copywriting", "antislop-code")}
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"[0-9a-f]{64}")
VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+")
COMPONENT = re.compile(r"[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*")
SKILL_NAME = re.compile(r"^name:[ \t]+([a-z0-9-]+)[ \t]*$", re.MULTILINE)


class ExtensionError(Exception):
    """An invalid installation, upstream snapshot, or local project."""


class RecoveryRequired(ExtensionError):
    """The work directory holds files that could not be restored."""


def matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def parts(relative):
    if not isinstance(relative, str):
        raise ExtensionError("Expected a relative path.")
    result = relative.split("/")
    if any(not matches(COMPONENT, item) and (index != 0 or item != ".agents")
           for index, item in enumerate(result)):
        raise ExtensionError(f"Unsafe path: {relative!r}")
    return result


def file_kind(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
        return "file"
    raise ExtensionError(f"Unsafe filesystem entry: {path}")


def checked_path(root, relative):
    path = root
    components = parts(relative)
    for item in components[:-1]:
        path /= item
        if file_kind(path) not in (None, "directory"):
            raise ExtensionError(f"Expected a directory: {path}")
    path /= components[-1]
    file_kind(path)
    return path


def project_root(cwd):
    for directory in (cwd, *cwd.parents):
        if directory == KIT or (directory / ".git").exists():
            return directory
    raise ExtensionError("Run from the kit or from a Git project.")


def load_manifest():
    path = checked_path(KIT, "extensions/antislop/manifest.toml")
    manifest = tomllib.loads(path.read_text(encoding="utf-8"))
    destinations = {"skills": SKILLS, "rulebook": RULEBOOK, "license": LICENSE, "receipt": RECEIPT}
    if (
        manifest.get("name") != "antislop"
        or manifest.get("repository") != UPSTREAM
        or not matches(SHA, manifest.get("revision"))
        or not matches(VERSION, manifest.get("version"))
        or manifest.get("scope") != "project"
        or manifest.get("optional") is not True
        or manifest.get("destinations") != destinations
        or manifest.get("profiles") != {key: list(value) for key, value in PROFILES.items()}
    ):
        raise ExtensionError(f"Invalid Anti-slop manifest: {path}")
    required = manifest.get("required_files")
    license_info = manifest.get("license")
    if (
        not isinstance(required, dict)
        or not required.keys() <= set(PROFILES["extended"])
        or not isinstance(license_info, dict)
        or license_info.get("spdx") != "MIT"
        or license_info.get("upstream_file") != "LICENSE"
        or not isinstance(license_info.get("bundled_notices"), list)
    ):
        raise ExtensionError("Invalid manifest dependencies or license information.")
    for files in required.values():
        if not isinstance(files, list):
            raise ExtensionError("Expected a list of required skill files.")
        for relative in files:
            parts(relative)
    if "VERSION" not in required.get("antislop", []):
        raise ExtensionError("The core VERSION file must be declared in the manifest.")
    for notice in license_info["bundled_notices"]:
        if parts(notice)[0] != "skills":
            raise ExtensionError(f"Invalid bundled notice path: {notice!r}")
        skill, _, relative = notice.removeprefix("skills/").partition("/")
        if relative not in required.get(skill, []):
            raise ExtensionError(f"Bundled notice must be a required skill file: {notice}")
    return manifest


def skill_roots(profile):
    return tuple(f"{SKILLS}/{name}" for name in PROFILES[profile])


def owned_roots(profile):
    return (*skill_roots(profile), RULEBOOK, LICENSE)


def required_paths(profile, manifest):
    required = {RULEBOOK, LICENSE, f"{SKILLS}/antislop/VERSION"}
    for name in PROFILES[profile]:
        required.add(f"{SKILLS}/{name}/SKILL.md")
        required.update(
            f"{SKILLS}/{name}/{relative}" for relative in manifest.get("required_files", {}).get(name, [])
        )
    return required


def unique_json_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ExtensionError(f"Duplicate receipt key: {key!r}")
        result[key] = value
    return result


def read_receipt(project, manifest=None):
    path = checked_path(project, RECEIPT)
    if file_kind(path) is None:
        return None
    if file_kind(path) != "file":
        raise ExtensionError(f"Expected a receipt file: {path}")
    receipt = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_json_keys)
    if (
        not isinstance(receipt, dict)
        or set(receipt) != {"schema", "revision", "version", "profile", "files"}
        or type(receipt["schema"]) is not int
        or receipt["schema"] != 1
        or not matches(SHA, receipt["revision"])
        or not matches(VERSION, receipt["version"])
        or not isinstance(receipt["profile"], str)
        or receipt["profile"] not in PROFILES
        or not isinstance(receipt["files"], dict)
    ):
        raise ExtensionError("Invalid Anti-slop installation receipt.")
    roots = skill_roots(receipt["profile"])
    files = receipt["files"]
    for relative, digest in files.items():
        parts(relative)
        if not matches(DIGEST, digest) or (
            relative not in (RULEBOOK, LICENSE)
            and not any(relative.startswith(f"{root}/") for root in roots)
        ):
            raise ExtensionError(f"Invalid managed file in receipt: {relative!r}")
        if any(parent.as_posix() in files for parent in Path(relative).parents):
            raise ExtensionError(f"Conflicting managed paths in receipt: {relative!r}")
    current_manifest = manifest if manifest and receipt["revision"] == manifest["revision"] else {}
    required = required_paths(receipt["profile"], current_manifest)
    if not required <= files.keys():
        raise ExtensionError("Installation receipt is missing required managed paths.")
    return receipt


def inventory(path, relative, files, directories):
    kind = file_kind(path)
    if kind == "file":
        with path.open("rb") as content:
            files[relative] = hashlib.file_digest(content, "sha256").hexdigest()
    elif kind == "directory":
        directories.add(relative)
        for child in sorted(path.iterdir()):
            child_relative = f"{relative}/{child.name}"
            parts(child_relative)
            inventory(child, child_relative, files, directories)


def findings(project, receipt):
    expected = receipt["files"]
    actual = {}
    directories = set()
    for root in owned_roots(receipt["profile"]):
        inventory(checked_path(project, root), root, actual, directories)
    expected_dirs = {parent.as_posix() for name in expected for parent in Path(name).parents}
    issues = [f"Missing: {name}" for name in sorted(expected.keys() - actual.keys())]
    issues += [f"Modified: {name}" for name in sorted(expected.keys() & actual.keys())
               if expected[name] != actual[name]]
    issues += [f"Unmanaged: {name}" for name in sorted((actual.keys() - expected.keys()) |
                                                      (directories - expected_dirs))]
    version_path = f"{SKILLS}/antislop/VERSION"
    if version_path in actual and actual[version_path] == expected[version_path]:
        installed = (project / version_path).read_text(encoding="utf-8").strip()
        if installed != receipt["version"]:
            issues.append(f"Version mismatch: receipt {receipt['version']}, file {installed!r}")
    return issues


def require_clean(project, receipt):
    if receipt:
        issues = findings(project, receipt)
        if issues:
            raise ExtensionError("Resolve local installation conflicts first.\n" + "\n".join(issues))


def git(directory, *args):
    # Ignore ambient config, credentials, templates, helpers and protocol rewrites.
    env = {
        "PATH": os.environ.get("PATH", os.defpath),
        "LC_ALL": "C",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_ALLOW_PROTOCOL": GIT_PROTOCOL,
        "NETRC": os.devnull,
        "KRB5CCNAME": f"FILE:{os.devnull}",
        "KRB5_CLIENT_KTNAME": f"FILE:{os.devnull}",
    }
    # Supply an explicit empty login to libcurl, including versions predating NETRC.
    result = subprocess.run(
        ["git", "-c", "credential.helper=", "-c", "http.emptyAuth=true",
         "-c", "http.followRedirects=false", *args],
        cwd=directory, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=45,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise ExtensionError(f"Git {args[0]} failed: {detail}")
    return result.stdout


def stage_release(work, manifest, profile):
    source = work / "upstream"
    source.mkdir()
    git(source, "init", "--bare", "--template=", "--quiet")
    revision = manifest["revision"]
    git(source, "fetch", "--quiet", "--no-tags", "--depth=1", "--no-recurse-submodules",
        manifest["repository"], revision)
    fetched = git(source, "rev-parse", "--verify", "FETCH_HEAD").decode("ascii").strip()
    if fetched != revision or git(source, "cat-file", "-t", fetched) != b"commit\n":
        raise ExtensionError(f"Revision mismatch: expected commit {revision}, fetched {fetched}.")
    package = json.loads(git(source, "cat-file", "blob", f"{fetched}:package.json"))
    if (
        not isinstance(package, dict)
        or package.get("version") != manifest["version"]
        or package.get("license") != "MIT"
    ):
        raise ExtensionError("Upstream package version or license differs from the manifest.")

    mapping = {f"skills/{name}": f"{SKILLS}/{name}" for name in PROFILES[profile]}
    mapping.update({"antislop.md": RULEBOOK, "LICENSE": LICENSE})
    raw_tree = git(source, "ls-tree", "-rz", fetched, "--", *mapping)
    staged = work / "staged"
    files = {}
    for record in raw_tree.split(b"\0")[:-1]:
        metadata, raw_path = record.split(b"\t", 1)
        mode, kind, oid = metadata.decode("ascii").split()
        upstream_path = raw_path.decode("utf-8")
        parts(upstream_path)
        if kind != "blob" or mode not in ("100644", "100755"):
            raise ExtensionError(f"Unsafe upstream entry: {upstream_path} ({mode})")
        for origin, destination in mapping.items():
            if upstream_path == origin or upstream_path.startswith(f"{origin}/"):
                relative = destination + upstream_path[len(origin):]
                break
        else:
            raise ExtensionError(f"Unexpected upstream path: {upstream_path}")
        path = staged / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        contents = git(source, "cat-file", "blob", oid)
        with path.open("xb") as output:
            output.write(contents)
        files[relative] = hashlib.sha256(contents).hexdigest()

    missing = required_paths(profile, manifest) - files.keys()
    if missing:
        raise ExtensionError("Required upstream file missing: " + ", ".join(sorted(missing)))
    for name in PROFILES[profile]:
        root = f"{SKILLS}/{name}"
        skill = (staged / root / "SKILL.md").read_text(encoding="utf-8")
        header = skill.split("\n---\n", 1)
        if (
            len(header) != 2
            or not header[0].startswith("---\n")
            or SKILL_NAME.findall(header[0]) != [name]
        ):
            raise ExtensionError(f"Invalid name or front matter in skills/{name}/SKILL.md.")
    if (staged / SKILLS / "antislop/VERSION").read_text(encoding="utf-8").strip() != manifest["version"]:
        raise ExtensionError("Upstream skill version differs from the manifest.")
    for relative, marker in ((RULEBOOK, "## Delivery Gate"), (LICENSE, "MIT License")):
        if marker not in (staged / relative).read_text(encoding="utf-8"):
            raise ExtensionError(f"Required upstream content missing or invalid: {relative}")
    receipt = {
        "schema": 1,
        "revision": revision,
        "version": manifest["version"],
        "profile": profile,
        "files": files,
    }
    (staged / RECEIPT).write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n",
                                  encoding="utf-8")
    return receipt


def check_destinations(project, previous, profile):
    owned = set(owned_roots(previous["profile"])) if previous else set()
    for relative in owned_roots(profile):
        path = checked_path(project, relative)
        if relative not in owned and file_kind(path) is not None:
            raise ExtensionError(f"Unmanaged destination already exists: {relative}")


def replace_installation(project, work, previous, replacement):
    # Same-filesystem renames keep old content available until the receipt is published.
    backup = work / "backup"
    staged = work / "staged"
    saved = []
    published = []
    try:
        if previous:
            for relative in (*owned_roots(previous["profile"]), RECEIPT):
                path = checked_path(project, relative)
                target = backup / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                path.rename(target)
                saved.append(relative)
        if replacement:
            for relative in (*owned_roots(replacement["profile"]), RECEIPT):
                path = checked_path(project, relative)
                if file_kind(path) is not None:
                    raise ExtensionError(f"Destination changed during installation: {relative}")
                (staged / relative).rename(path)
                published.append(relative)
    except (OSError, ExtensionError, KeyboardInterrupt):
        try:
            for relative in reversed(published):
                (project / relative).rename(staged / relative)
            for relative in reversed(saved):
                path = checked_path(project, relative)
                if file_kind(path) is not None:
                    raise ExtensionError(f"Destination changed during rollback: {relative}")
                (backup / relative).rename(path)
        except (OSError, ExtensionError, KeyboardInterrupt) as error:
            raise RecoveryRequired(f"Rollback interrupted. Preserve and inspect {work}.") from error
        raise


def mutate(project, manifest, command, profile):
    work = checked_path(project, WORK)
    work.parent.mkdir(exist_ok=True)
    try:
        work.mkdir(mode=0o700)
    except FileExistsError as error:
        raise ExtensionError(f"An Anti-slop operation is in progress or interrupted: {work}") from error
    cleanup = True
    try:
        previous = read_receipt(project, manifest)
        require_clean(project, previous)
        if command == "remove":
            if not previous:
                check_destinations(project, None, "extended")
                print("Anti-slop is not installed.")
                return
            replace_installation(project, work, previous, None)
            print("Removed Anti-slop.")
            return

        if command == "update":
            if not previous:
                raise ExtensionError("Anti-slop is not installed. Use the install command first.")
            profile = previous["profile"]
        if previous and previous["revision"] == manifest["revision"]:
            if previous["version"] != manifest["version"]:
                raise ExtensionError("The pinned version conflicts with the installed revision.")
            if previous["profile"] == profile:
                print(f"Anti-slop {previous['version']} ({profile}) is already installed.")
                return
        check_destinations(project, previous, profile)
        replacement = stage_release(work, manifest, profile)
        if read_receipt(project, manifest) != previous:
            raise ExtensionError("The installation receipt changed while staging.")
        require_clean(project, previous)
        check_destinations(project, previous, profile)
        checked_path(project, SKILLS).mkdir(exist_ok=True)
        replace_installation(project, work, previous, replacement)
        print(f"Installed Anti-slop {replacement['version']} ({profile}) at {replacement['revision']}.")
    except RecoveryRequired:
        cleanup = False
        raise
    finally:
        if cleanup:
            shutil.rmtree(work)


def status(project, manifest):
    if file_kind(checked_path(project, WORK)) is not None:
        raise ExtensionError("An Anti-slop operation is in progress or interrupted.")
    receipt = read_receipt(project, manifest)
    print(f"Pinned upstream: {manifest['repository']} at {manifest['revision']} ({manifest['version']})")
    if not receipt:
        check_destinations(project, None, "extended")
        print("Anti-slop is not installed.")
        return 3
    print(f"Installed: {receipt['version']} ({receipt['profile']}) at {receipt['revision']}")
    issues = findings(project, receipt)
    if (receipt["revision"], receipt["version"]) != (manifest["revision"], manifest["version"]):
        issues.append("Pin mismatch: the installed release differs from the manifest.")
    if issues:
        print("\n".join(issues))
        return 1
    print("All managed files verified.")
    return 0


def check_kit():
    if not shutil.which("git"):
        raise ExtensionError("Git is required and must be on PATH.")
    git(KIT, "--version")
    if not (KIT / "AGENTS.md").is_file():
        raise ExtensionError("Kit is missing AGENTS.md.")
    agents = sorted((KIT / ".codex/agents").glob("*.toml"))
    if not agents or not (KIT / ".codex/agents/frontend.toml").is_file():
        raise ExtensionError("Kit is missing agent definitions.")
    for path in [KIT / ".codex/config.toml", *agents]:
        tomllib.loads(path.read_text(encoding="utf-8"))
    skills = sorted((KIT / SKILLS).iterdir())
    internal = [skill for skill in skills if skill.name not in PROFILES["extended"]]
    if not internal or any(skill.is_dir() and not (skill / "SKILL.md").is_file() for skill in internal):
        raise ExtensionError("Kit is missing internal skill definitions.")
    print("Python, Git, extension manifest, agent TOML and local skill layout verified.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("install")
    install.add_argument("--profile", choices=PROFILES, default="default")
    for command in ("status", "update", "remove", "check"):
        commands.add_parser(command)
    args = parser.parse_args(argv)
    try:
        manifest = load_manifest()
        if args.command == "check":
            check_kit()
            return 0
        project = project_root(Path.cwd())
        if args.command == "status":
            return status(project, manifest)
        if args.command in ("install", "update") and not shutil.which("git"):
            raise ExtensionError("Git is required and must be on PATH.")
        mutate(project, manifest, args.command, getattr(args, "profile", None))
        return 0
    except (ExtensionError, OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"Anti-slop: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Anti-slop: interrupted.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
