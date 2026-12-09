#!/usr/bin/env python3
"""Validate the repository's declared configuration without loading agents or skills."""

import argparse
import os
import sys

if sys.version_info < (3, 11):
    sys.exit("FAIL: Python 3.11 or newer is required for tomllib.")

import importlib.util
import posixpath
import re
import subprocess
import tomllib
from pathlib import Path
from urllib.parse import unquote, urlsplit

try:
    import yaml
    from markdown_it import MarkdownIt
except ImportError:
    sys.exit("FAIL: Install the declared PyYAML and markdown-it-py dependencies "
             "(Ubuntu packages python3-yaml and python3-markdown-it).")

from common import ROOT, SYSTEM_PATH, configuration, pins, safe_environment

AGENTS = {
    "architect": ("Solution Architect", ("architecture-design",)),
    "backend": ("Backend Engineer", ("query-optimization",)),
    "database": ("Database Engineer", ("database-design", "migration-review", "query-optimization")),
    "devops": ("DevOps Engineer", ()),
    "documentation": ("Documentation Assistant", ("technical-documentation",)),
    "explorer": ("Codebase Explorer", ()),
    "frontend": ("Frontend Engineer", ("frontend-implementation",)),
    "product_analyst": ("Product Analyst", ("requirement-analysis",)),
    "qa": ("QA Engineer", ("test-planning", "test-execution")),
    "reviewer": ("Code Reviewer", ("code-review",)),
    "security": ("Security Reviewer", ("security-review", "threat-modeling")),
    "ui_ux_designer": ("UI/UX Designer", ("ux-design", "design-system-creation")),
    "ui_visual_reviewer": ("UI Visual Reviewer", ("visual-review", "frontend-quality-gate")),
}
STANDARDS = {
    "agent-orchestration", "architecture-patterns", "concurrency-patterns", "database",
    "database-migrations", "design-system", "engineering-principles", "frontend-engineering",
    "model-allocation", "security", "testing",
}
CORE_SKILLS = {"agent-handoff", "agent-orchestration", "task-decomposition"}
ENGINEERING = {"architecture-patterns", "concurrency-patterns", "engineering-principles"}
PERSISTENCE = {"database", "database-migrations"}
QUALITY = {"security", "testing"}
ROLE_STANDARDS = {
    **dict.fromkeys(("backend", "database", "devops", "reviewer"), ENGINEERING | PERSISTENCE),
    **dict.fromkeys(("qa", "security"), ENGINEERING | PERSISTENCE | QUALITY),
    "frontend": ENGINEERING | {"design-system", "frontend-engineering"},
    "ui_ux_designer": {"design-system"},
    "ui_visual_reviewer": {"design-system"},
}
PROJECT_FILES = {".codex/config.toml", "AGENTS.md"}
BASE_FILES = {
    "README.md", "Makefile", ".gitignore",
    "templates/TASK.md.template", "templates/DESIGN.md.template",
    "extensions/antislop/manifest.toml", "extensions/antislop/README.md",
    "scripts/extensions/antislop.py", "tests/test_antislop.py", "tests/test_orchestration.py",
    "examples/orchestration-workflows.md",
}
BOOTSTRAP_FILES = {
    "config/bootstrap.env.example", "config/versions.env", "docs/server-setup.md",
    "config/codex-engineering.toml.example", "config/codex-requirements.toml.example",
    "config/codex-standalone.toml.example", "docs/runtime-security.md",
    "scripts/setup/bootstrap-host.sh", "scripts/setup/bootstrap-user.sh",
    "scripts/setup/verify-environment.sh", "scripts/setup/validate-kit.py", "scripts/setup/common.py",
    "scripts/setup/bootstrap_host.py", "scripts/setup/bootstrap_user.py",
    "scripts/setup/verify_environment.py", "tests/test_setup.py",
}
SKILL_PATH = ".agents/skills/{}/SKILL.md"
STANDARD_PATH = "standards/{}.md"
REQUIRED_SKILLS = {SKILL_PATH.format(skill) for skill in
                   CORE_SKILLS | {skill for _, skills in AGENTS.values() for skill in skills}}
REQUIRED_PROJECT_FILES = (PROJECT_FILES | REQUIRED_SKILLS | {STANDARD_PATH.format(name) for name in STANDARDS}
                          | {f".codex/agents/{name.replace('_', '-')}.toml" for name in AGENTS})
REFERENCES = re.compile(r"(?<![\w/.-])(?:standards/[a-z0-9_/-]+\.md|\.agents/skills/[a-z0-9_-]+/SKILL\.md)")
MARKDOWN = MarkdownIt("commonmark").enable("table")


class UniqueKeysLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key_node, _ in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in seen:
                raise ValueError("skill metadata keys must be unique strings")
            seen.add(key)
        return super().construct_mapping(node, deep=deep)


def skill_metadata(text):
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        raise ValueError("skill is missing opening YAML metadata delimiter")
    try:
        end = lines.index("---", 1)
    except ValueError as error:
        raise ValueError("skill is missing closing YAML metadata delimiter") from error
    data = yaml.load("\n".join(lines[1:end]), Loader=UniqueKeysLoader)
    if not isinstance(data, dict) or any(not nonempty_string(data.get(field))
                                         for field in ("name", "description")):
        raise ValueError("skill metadata requires non-empty name and description strings")
    return data, "\n".join(lines[end + 1:])


def nonempty_string(value):
    return isinstance(value, str) and bool(value.strip())


def inventory():
    env = safe_environment(SYSTEM_PATH, "/")
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null", GIT_OPTIONAL_LOCKS="0")
    result = subprocess.run(["/usr/bin/git", "-C", str(ROOT), "ls-files", "--cached", "-z"], env=env,
                            capture_output=True, timeout=15, check=True)
    return {os.fsdecode(path) for path in result.stdout.split(b"\0") if path}


def source_file(name, root=ROOT):
    path = root / name
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Missing, non-regular, or linked repository file: {name}")
    return path


def parse_files(names, parser, failures, root=ROOT):
    parsed = {}
    for name in sorted(names):
        try:
            parsed[name] = parser(source_file(name, root).read_text(encoding="utf-8"))
        except (OSError, ValueError, yaml.YAMLError) as error:
            failures.append(f"{name}: {error}")
    return parsed


def allocations(text, failures):
    labels = {label for label, _ in AGENTS.values()} | {"Lead / Orchestrator"}
    result = {}
    for line in text.splitlines():
        cells = [part.strip() for part in line.strip().strip("|").split("|")]
        if len(cells) != 3 or cells[0] not in labels:
            continue
        label, model, effort = cells
        if label in result or not re.fullmatch(r"[a-z0-9.-]+", model) or effort not in {"low", "medium", "high"}:
            failures.append(f"Invalid or duplicate model allocation for {label}")
        result[label] = (model, effort)
    for label in sorted(labels - result.keys()):
        failures.append(f"Missing model allocation for {label}")
    return result


def verify_agents(data, policy, files, failures, root):
    seen = set()
    for path, agent in data.items():
        name = agent.get("name")
        if not nonempty_string(name):
            failures.append(f"{path}: missing or invalid specialist name")
            continue
        if name in seen:
            failures.append(f"{path}: duplicate specialist identity {name}")
        seen.add(name)
        if name not in AGENTS or path != f".codex/agents/{name.replace('_', '-')}.toml":
            failures.append(f"{path}: unexpected specialist identity or mismatched TOML filename")
            continue
        for field in ("description", "model", "model_reasoning_effort", "developer_instructions"):
            if not nonempty_string(agent.get(field)):
                failures.append(f"{path}: missing or invalid {field}")
        label, required_skills = AGENTS[name]
        if (agent.get("model"), agent.get("model_reasoning_effort")) != policy.get(label):
            failures.append(f"{path}: model and reasoning do not match the allocation policy")
        references = set(REFERENCES.findall(str(agent.get("developer_instructions", ""))))
        required = {SKILL_PATH.format(skill) for skill in required_skills}
        for reference in sorted(required - references):
            failures.append(f"{path}: missing required skill reference {reference}")
        required_standards = {STANDARD_PATH.format(item) for item in ROLE_STANDARDS.get(name, ())}
        for reference in sorted(required_standards - references):
            failures.append(f"{path}: missing required standard reference {reference}")
        if files is None:
            verify_required_files(references, root, failures)
        else:
            for reference in sorted(references - files):
                failures.append(f"{path}: missing referenced file {reference}")
    for name in sorted(AGENTS.keys() - seen):
        failures.append(f"Missing registered specialist {name}")


def anchors(tokens):
    slugs = set()
    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        inline = tokens[index + 1]
        title = "".join(t.content for t in inline.children or [] if t.type in {"text", "code_inline"})
        base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        slug, counter = base, 1
        while slug in slugs:
            slug = f"{base}-{counter}"
            counter += 1
        slugs.add(slug)
    return slugs


def link_targets(tokens):
    for token in tokens:
        for child in token.children or []:
            if child.type == "link_open":
                yield child.attrGet("href")
            if child.type == "image":
                yield child.attrGet("src")


def verify_links(documents, files, failures):
    paths = {name: anchors(tokens) for name, tokens in documents.items()}
    directories = {parent.as_posix() for name in files for parent in Path(name).parents}
    for name, tokens in documents.items():
        for target in link_targets(tokens):
            try:
                link = urlsplit(target)
            except ValueError:
                failures.append(f"{name}: malformed documentation link {target}")
                continue
            if link.scheme or link.netloc:
                continue
            raw = unquote(link.path)
            if raw.startswith("/"):
                dest = posixpath.normpath(raw.lstrip("/"))
            elif raw:
                dest = posixpath.normpath(posixpath.join(posixpath.dirname(name), raw))
            else:
                dest = name
            if dest not in files and dest not in directories:
                failures.append(f"{name}: broken relative link {target}")
            elif link.fragment and dest in paths and unquote(link.fragment) not in paths[dest]:
                failures.append(f"{name}: unknown heading fragment in {target}")


def extension_manifest():
    path = source_file("scripts/extensions/antislop.py")
    spec = importlib.util.spec_from_file_location("antislop_validator", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        return module.load_manifest(), set(module.PROFILES["extended"])
    except (ValueError, OSError, module.ExtensionError) as error:
        raise ValueError(f"Invalid extension manifest: {error}") from error


def verify_required_files(required, root, failures, inventory_files=None):
    for name in sorted(required):
        if inventory_files is not None and name not in inventory_files:
            failures.append(f"Required file is not tracked: {name}")
        try:
            source_file(name, root)
        except ValueError as error:
            failures.append(str(error))


def verify_project_configuration(root, agent_paths, files, failures):
    config = parse_files({".codex/config.toml"}, tomllib.loads, failures, root)
    agents = config.get(".codex/config.toml", {}).get("agents")
    if (not isinstance(agents, dict) or agents.get("enabled") is not True
            or type(agents.get("max_threads")) is not int or agents["max_threads"] != 2):
        failures.append(".codex/config.toml: [agents] must enable exactly two concurrent specialists")
    policy = allocations(source_file("standards/model-allocation.md", root).read_text(encoding="utf-8"), failures)
    verify_agents(parse_files(agent_paths, tomllib.loads, failures, root), policy, files, failures, root)


def verify_skills(skills, optional, failures):
    for path, (metadata, _) in skills.items():
        directory = Path(path).parent.name
        if directory in optional:
            failures.append(f"{path}: optional extension skill must not be tracked as internal")
        if path != SKILL_PATH.format(directory) or metadata["name"] != directory or not re.fullmatch(
                r"[a-z0-9]+(?:-[a-z0-9]+)*", directory):
            failures.append(f"{path}: skill metadata name and canonical directory must match")


def verify_project_links(tokens, failures):
    project_links = set(link_targets(tokens))
    required_links = {SKILL_PATH.format(name) for name in CORE_SKILLS}
    required_links |= {STANDARD_PATH.format(name) for name in STANDARDS - {"model-allocation"}}
    for target in sorted(required_links - project_links):
        failures.append(f"AGENTS.md: missing required reference {target}")


def validate():
    failures = []
    tracked = inventory()
    files = tracked | BOOTSTRAP_FILES
    verify_required_files(BASE_FILES | BOOTSTRAP_FILES | REQUIRED_PROJECT_FILES, ROOT, failures, files)
    if failures:
        return failures

    agent_paths = {name for name in tracked if name.startswith(".codex/agents/") and name.endswith(".toml")}
    verify_project_configuration(ROOT, agent_paths, files, failures)

    try:
        _, optional = extension_manifest()
    except ValueError as error:
        failures.append(str(error))
        optional = set()
    skill_paths = {name for name in tracked if name.startswith(".agents/skills/") and name.endswith("/SKILL.md")}
    skills = parse_files(skill_paths, skill_metadata, failures)
    verify_skills(skills, optional, failures)

    docs = {name for name in files if name.endswith((".md", ".md.template"))} - skill_paths
    documents = parse_files(docs, MARKDOWN.parse, failures)
    documents.update({name: MARKDOWN.parse(body) for name, (_, body) in skills.items()})
    verify_project_links(documents.get("AGENTS.md", []), failures)
    existing = {name for name in files if (ROOT / name).is_file() or (ROOT / name).is_dir()}
    verify_links(documents, existing, failures)
    pins()
    configuration(ROOT / "config/bootstrap.env.example")
    return failures


def validate_application(root):
    failures = []
    verify_required_files(REQUIRED_PROJECT_FILES, root, failures)
    if failures:
        return failures

    agent_paths = {path.relative_to(root).as_posix() for path in (root / ".codex/agents").rglob("*.toml")}
    verify_project_configuration(root, agent_paths, None, failures)
    skills = parse_files(REQUIRED_SKILLS, skill_metadata, failures, root)
    verify_skills(skills, set(), failures)
    documents = parse_files({"AGENTS.md"}, MARKDOWN.parse, failures, root)
    verify_project_links(documents.get("AGENTS.md", []), failures)
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--application-root", metavar="PATH",
                        help="check adopted project configuration offline using files at PATH")
    args = parser.parse_args()
    application_root = args.application_root
    if application_root == "":
        parser.error("--application-root requires a non-empty path")
    try:
        failures = validate_application(Path(application_root).resolve(strict=True)) if application_root else validate()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        failures = [f"Validation inputs could not be read: {error}"]
    for error in failures:
        print(f"FAIL: {error}", file=sys.stderr)
    if failures:
        return 1
    if application_root:
        print("PASS: offline application adoption (project configuration, agents, model policy, skills and standards)")
    else:
        print("PASS: static kit integrity (tracked agents and skills, model policy, links, templates, manifests and pins)")
    return 0


if __name__ == "__main__":
    from common import invoke
    sys.exit(invoke(main))
