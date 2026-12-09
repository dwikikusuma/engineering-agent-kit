"""Bootstrap and integrity tests using isolated files and mocked host commands."""

import contextlib
import hashlib
import io
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "scripts/setup"
sys.path.insert(0, str(SETUP))

import bootstrap_host as host
import bootstrap_user as user
import common
import verify_environment as verifier


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.uid = os.geteuid()

    def test_unsupported_os_and_architecture(self):
        for release, arch in [(("debian", "12"), "x86_64"),
                              (("ubuntu", "22.04"), "x86_64"),
                              (("ubuntu", "24.04"), "riscv64")]:
            with self.subTest(release=release, arch=arch), self.assertRaisesRegex(
                    common.SetupError, "Supported host"):
                common.supported_host(common.pins(), release, arch)

    def test_configuration_rejects_unsafe_and_duplicate_assignments(self):
        config = self.root / "bootstrap.env"
        for text in ("WORKSPACE=../other", "WORKSPACE=/other", "WORKSPACE=one//two",
                     "AGENT_USER=-agent", "WORKSPACE=${HOME}", "WORKSPACE=$(id)",
                     "export AGENT_USER=example", "SECRET=example", "WORKSPACE=one\nWORKSPACE=two"):
            with self.subTest(text=text):
                config.write_text(text)
                with self.assertRaises(common.SetupError):
                    common.configuration(config)
        config.write_text("# example\nAGENT_USER=kit-agent\nWORKSPACE=projects/internal\n")
        self.assertEqual(common.configuration(config)["WORKSPACE"], "projects/internal")

    def test_user_bootstrap_refuses_root_before_any_setup(self):
        with mock.patch.object(sys, "argv", ["bootstrap-user"]), mock.patch.object(
                user.os, "geteuid", return_value=0), mock.patch.object(user, "pins") as pins:
            with self.assertRaisesRegex(common.SetupError, "must run as a non-root"):
                user.main()
            pins.assert_not_called()

    def test_host_apply_refuses_non_root_before_any_setup(self):
        argv = ["bootstrap-host", "--config", "/unused", "--apply"]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(
                host.os, "geteuid", return_value=1000), mock.patch.object(host, "pins") as pins:
            with self.assertRaisesRegex(common.SetupError, "requires effective UID 0"):
                host.main()
            pins.assert_not_called()

    def test_resource_bounds_and_complete_configuration(self):
        gib = 1024 ** 3
        limits = {"CPU_QUOTA": "200%", "MEMORY_HIGH": "2G", "MEMORY_MAX": "3G", "SWAP_MAX": "0"}
        self.assertEqual(host.validate_limits(limits, 2, 3 * gib, 0)["MemorySwapMax"], "0")
        self.assertEqual(host.validate_limits({}, 2, 3 * gib, 0), {})
        for invalid in [{"CPU_QUOTA": "201%"}, {"CPU_QUOTA": "0%"}, {"CPU_QUOTA": "2.5%"},
                        {"MEMORY_HIGH": "4G"}, {"MEMORY_MAX": "4G"}, {"MEMORY_HIGH": "0"},
                        {"MEMORY_HIGH": "infinity"}, {"SWAP_MAX": "1"}]:
            with self.subTest(invalid=invalid), self.assertRaises(common.SetupError):
                host.validate_limits(limits | invalid, 2, 3 * gib, 0)
        with self.assertRaisesRegex(common.SetupError, "together"):
            host.validate_limits({"MEMORY_MAX": "3G"}, 2, 3 * gib, 0)

    def test_host_apply_refuses_config_below_shared_writable_directory(self):
        config = self.root / "bootstrap.env"
        config.write_text("AGENT_USER=fixture\n")
        shared = self.root / "shared"
        shared.mkdir()
        shared.chmod(0o777)
        config = config.rename(shared / config.name)
        settings = common.pins()
        argv = ["bootstrap-host", "--config", str(config), "--apply"]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(
                host.os, "geteuid", return_value=0), mock.patch.object(
                host, "pins", return_value=settings), mock.patch.object(
                host, "provision") as provision, mock.patch.object(host.os, "open") as open_file:
            with self.assertRaises(common.SetupError):
                host.main()
            provision.assert_not_called()
            open_file.assert_not_called()

    def test_configuration_rejects_symlinks_and_oversize_input(self):
        config = self.root / "bootstrap.env"
        config.write_text("#" * 16_385)
        with self.assertRaisesRegex(common.SetupError, "exceeds 16 KiB"):
            common.configuration(config)
        alias = self.root / "alias"
        alias.symlink_to(config)
        with self.assertRaises(OSError):
            common.configuration(alias)

    def test_launchers_ignore_noninteractive_bash_startup_hooks(self):
        hook = self.root / "bash-env"
        marker = self.root / "ran-hook"
        hook.write_text(f'printf "ran" > "{marker}"\n')
        env = {"PATH": common.SYSTEM_PATH, "BASH_ENV": str(hook)}
        for launcher in ("bootstrap-host.sh", "verify-environment.sh"):
            result = common.run_status([str(SETUP / launcher), "--help"], env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(marker.exists())

    def test_host_dry_run_preserves_existing_user_and_files(self):
        home = self.root / "home"
        home.mkdir()
        home.chmod(0o755)
        work = home / "work"
        work.mkdir(mode=0o750)
        work.joinpath("keep").write_text("existing data")
        account = SimpleNamespace(pw_dir=str(home), pw_uid=self.uid, pw_gid=os.getegid())
        args = SimpleNamespace(create_user=True, apply=False)
        config = {"AGENT_USER": "existing", "WORKSPACE": "work"}
        with mock.patch.object(host, "local_account", return_value=account), mock.patch.object(
                host, "missing_packages", return_value=["make"]), mock.patch.object(
                host, "run_status", return_value=SimpleNamespace(stdout="users")), mock.patch.object(
                host.subprocess, "run") as commands, mock.patch.object(host, "privatize") as privatize:
            logs = io.StringIO()
            with contextlib.redirect_stdout(logs):
                self.assertEqual(host.provision(args, config), 0)
            self.assertIn("Preserve existing account", logs.getvalue())
            self.assertIn("PLAN", logs.getvalue())
            commands.assert_not_called()
            privatize.assert_not_called()
        self.assertEqual(stat.S_IMODE(home.stat().st_mode), 0o755)
        self.assertEqual(work.joinpath("keep").read_text(), "existing data")

    def test_user_dry_run_performs_no_mutating_operations(self):
        workspace = self.root / "work"
        store = self.root / "store"
        args = SimpleNamespace(dry_run=True)
        account = SimpleNamespace(pw_uid=self.uid)
        settings = common.pins()
        with mock.patch.object(user.shutil, "which", return_value=None), mock.patch.object(
                user, "install_release") as install, mock.patch.object(
                user, "update_startup") as shell_write, mock.patch.object(
                user, "account_workspace") as create, contextlib.redirect_stdout(io.StringIO()):
            result = user.prepare(args, settings, ("x64", "x86_64"), account, self.root,
                                  {"WORKSPACE": "work"}, workspace, store, "")
        self.assertEqual(result, 0)
        install.assert_not_called()
        shell_write.assert_not_called()
        create.assert_not_called()
        self.assertEqual(list(self.root.iterdir()), [])

    def test_systemd_plan_is_idempotent_and_rejects_foreign_controls(self):
        limits = {"CPUQuota": "100%", "MemoryMax": "1G"}
        systemd = self.root / "systemd"
        systemd.mkdir()
        with mock.patch.object(host, "SYSTEMD", systemd), mock.patch.object(host, "root_directory"):
            destination, content, present = host.proposed_drop_in(1234, limits, [systemd])
            self.assertFalse(present)
            self.assertFalse(destination.parent.exists())
            destination.parent.mkdir()
            destination.write_text(content)
            simulated_root_stat = SimpleNamespace(st_uid=0, st_mode=stat.S_IFREG | 0o644)
            real_lstat = Path.lstat

            def fixture_lstat(path, *args, **kwargs):
                return simulated_root_stat if path == destination else real_lstat(path, *args, **kwargs)

            with mock.patch.object(Path, "lstat", fixture_lstat):
                self.assertEqual(host.proposed_drop_in(1234, limits, [systemd]),
                                 (destination, content, True))
                foreign = destination.parent / "20-existing.conf"
                foreign.write_text("[Slice]\nMemoryMax=2G\n")
                with self.assertRaisesRegex(common.SetupError, "Existing systemd resource"):
                    host.proposed_drop_in(1234, limits, [systemd])
                self.assertEqual(foreign.read_text(), "[Slice]\nMemoryMax=2G\n")
                foreign.unlink()
                generic = systemd / "user-.slice.d"
                generic.mkdir()
                (generic / host.DROP_IN).write_text("[Slice]\nTasksMax=500\n")
                with self.assertRaisesRegex(common.SetupError, "same basename"):
                    host.proposed_drop_in(1234, limits, [systemd])
                (generic / host.DROP_IN).unlink()
                control = self.root / "system.control"
                conflicting = control / "user-1234.slice.d" / host.DROP_IN
                conflicting.parent.mkdir(parents=True)
                conflicting.write_text("[Slice]\nTasksMax=500\n")
                with self.assertRaisesRegex(common.SetupError, "same basename"):
                    host.proposed_drop_in(1234, limits, [control, systemd])

    def test_host_apply_retries_manager_reload_without_overwriting_the_drop_in(self):
        parent = self.root / "systemd/user-1234.slice.d"
        parent.mkdir(parents=True)
        destination = parent / host.DROP_IN
        content = "[Slice]\nMemoryMax=1G\n"
        error = subprocess.CalledProcessError(1, ["systemctl", "daemon-reload"])
        with mock.patch.object(host, "root_directory"), mock.patch.object(
                host.subprocess, "run", side_effect=[error, None]) as run:
            with self.assertRaises(subprocess.CalledProcessError):
                host.install_drop_in((destination, content, False))
            self.assertEqual(destination.read_text(), content)
            original = destination.stat()
            host.install_drop_in((destination, content, True))
            self.assertEqual(destination.stat().st_ino, original.st_ino)
            self.assertEqual(destination.stat().st_mtime_ns, original.st_mtime_ns)
            self.assertEqual(run.call_args_list, [mock.call(["systemctl", "daemon-reload"], check=True)] * 2)

    def test_startup_plan_preserves_bytes_and_reruns_without_changes(self):
        startup = self.root / ".bashrc"
        original = b'case $- in *i*) ;; *) return;; esac\nexport PROJECT=kept\n'
        startup.write_bytes(original)
        block = user.startup_block(["/a test/bin", "/other/bin"])
        changes = user.startup_plan(self.root, self.uid, block)
        self.assertEqual(startup.read_bytes(), original)
        user.update_startup(changes, self.uid)
        self.assertEqual(startup.read_bytes(), block + original)
        self.assertEqual(user.startup_plan(self.root, self.uid, block), [])
        command = block.decode() + 'printf "%s " "$PATH"; umask'
        result = common.run_status(["/bin/sh", "-c", command], env={"PATH": "/usr/bin"})
        self.assertEqual(result.stdout, "/a test/bin:/other/bin:/usr/bin 0077\n")
        self.assertEqual(result.returncode, 0)
        shadowed = "/competing/bin:/other/bin:/a test/bin:/usr/bin:/a test/bin"
        promoted = "/a test/bin:/other/bin:/competing/bin:/usr/bin"
        self.assertEqual(user.startup_search_path(block, shadowed), promoted)
        self.assertEqual(user.startup_search_path(block, promoted), promoted)

    def test_login_profile_promotes_pins_after_stock_home_bin_entries(self):
        approved = self.root / "runtime"
        legacy = self.root / ".local/bin"
        for directory in (approved, legacy):
            directory.mkdir(parents=True)
            executable = directory / "node"
            executable.write_text("#!/bin/sh\nexit 0\n")
            executable.chmod(0o755)
        profile = self.root / ".profile"
        original = b'if [ -d "$HOME/.local/bin" ]; then PATH="$HOME/.local/bin:$PATH"; fi\n'
        profile.write_bytes(original)
        block = user.startup_block([str(approved)])
        user.update_startup(user.startup_plan(self.root, self.uid, block), self.uid)
        self.assertEqual(profile.read_bytes(), original + block)
        env = common.safe_environment(str(approved), self.root)
        probe = common.run_status(["/bin/sh", "-c", '. "$1"; command -v node', "sh", str(profile)], env=env)
        self.assertEqual(probe.returncode, 0)
        self.assertEqual(probe.stdout.strip(), str(approved / "node"))

    def test_missing_prerequisites_and_conflicting_runtime(self):
        with mock.patch.object(user.shutil, "which", return_value=None):
            with self.assertRaisesRegex(common.SetupError, "Missing prerequisites: git, make, curl"):
                user.check_prerequisites()
        def fixture_which(tool, **_):
            return f"/usr/bin/{tool}"

        with (mock.patch.object(user.shutil, "which", side_effect=fixture_which),
              mock.patch.object(user, "trusted_location"),
              mock.patch.object(user, "version", return_value="v0.0.0")):
            with self.assertRaisesRegex(common.SetupError, "Existing node conflicts"):
                user.runtime_plan(self.root, common.pins(), "/usr/bin", self.uid)

    def test_runtime_bootstrap_and_verifier_refuse_shared_executables_before_probe(self):
        shared = self.root / "shared"
        shared.mkdir()
        shared.chmod(0o777)
        for name in ("node", "npm"):
            tool = shared / name
            tool.write_text("#!/bin/sh\nexit 0\n")
            tool.chmod(0o755)
        with mock.patch.object(user, "version") as probe:
            with self.assertRaises(common.SetupError):
                user.runtime_plan(self.root / "unused", common.pins(), str(shared), self.uid)
            probe.assert_not_called()
        report = verifier.Report()
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIsNone(verifier.available_tool(report, "node", str(shared), self.uid))
        self.assertTrue(report.failed)

    def test_symlink_trust_checks_intermediate_target_permissions(self):
        fixture = {
            "/trusted": (stat.S_IFDIR | 0o755, 0),
            "/trusted/node": (stat.S_IFLNK | 0o777, 0),
            "/shared": (stat.S_IFDIR | 0o777, 0),
        }
        with mock.patch.object(Path, "lstat", lambda path: SimpleNamespace(
                st_mode=fixture[str(path)][0], st_uid=fixture[str(path)][1])), mock.patch.object(
                common.os, "readlink", return_value="../shared/relay"):
            with self.assertRaisesRegex(common.SetupError, "writable by other users.*shared"):
                common.trusted_location(Path("/trusted/node"), self.uid)

    def test_capped_process_does_not_mask_uncapped_user_slice(self):
        controller = self.root / "cgroup"
        slice_path = controller / "user.slice/user-1234.slice"
        scope = slice_path / "limited.scope"
        scope.mkdir(parents=True)
        (controller / "cgroup.controllers").write_text("cpu memory")
        (slice_path / "cpu.max").write_text("max 100000")
        (scope / "cpu.max").write_text("50000 100000")
        settings = {"CPUQuota": "50%", "MemoryHigh": "512M", "MemoryMax": "1G", "MemorySwapMax": "0"}
        report = verifier.Report()
        logs = io.StringIO()
        with mock.patch.object(verifier, "CGROUP", controller), mock.patch.object(
                verifier, "process_cgroup", return_value=scope), mock.patch.object(
                verifier, "available_resources", return_value=(2, 2 * 1024**3, 0)), contextlib.redirect_stdout(logs):
            verifier.resource_controls(report, 1234, settings)
        self.assertTrue(report.failed)
        self.assertIn("FAIL User slice CPU quota", logs.getvalue())
        self.assertIn("PASS CPU quota: 50%", logs.getvalue())

    def test_runtime_archive_digest_is_checked_before_extracting(self):
        archive = self.root / "release.tar"
        with tarfile.open(archive, "w") as package:
            item = tarfile.TarInfo("release")
            item.size = 2
            package.addfile(item, io.BytesIO(b"ok"))
        target = self.root / "out"
        with self.assertRaisesRegex(common.SetupError, "SHA-256 mismatch"):
            user.extract_release(archive, "0" * 64, target)
        self.assertFalse(target.exists())
        user.extract_release(archive, hashlib.sha256(archive.read_bytes()).hexdigest(), target)
        self.assertEqual((target / "release").read_text(), "ok")

    def test_npm_version_probe_uses_no_user_or_global_config(self):
        result = SimpleNamespace(returncode=0, stdout="11.21.3\n")
        with mock.patch.object(user, "run_status", return_value=result) as status:
            self.assertEqual(user.version("/fixture/npm", "npm", "/fixture"), "11.21.3")
        env = status.call_args.kwargs["env"]
        self.assertEqual(env["HOME"], "/")
        self.assertEqual(env["NPM_CONFIG_USERCONFIG"], "/dev/null")
        self.assertEqual(env["NPM_CONFIG_GLOBALCONFIG"], "/proc/self/root/dev/null")
        self.assertEqual(status.call_args.kwargs["cwd"], "/")


class IntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Copy reviewed sources and build a synthetic index with no remotes or commits.
        cls.fixture = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.fixture.cleanup)
        cls.base = Path(cls.fixture.name)
        listing = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        tracked = {os.fsdecode(path) for path in listing.split(b"\0") if path}
        entries = tracked | {
            "config/bootstrap.env.example", "config/versions.env", "docs/server-setup.md",
            "config/codex-engineering.toml.example", "config/codex-requirements.toml.example",
            "config/codex-standalone.toml.example", "docs/runtime-security.md", "tests/test_setup.py",
        }
        entries |= {path.relative_to(ROOT).as_posix() for path in SETUP.iterdir() if path.is_file()}
        for name in entries:
            source = ROOT / name
            if not source.is_file():
                continue
            target = cls.base / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        env = {"PATH": common.SYSTEM_PATH, "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_OPTIONAL_LOCKS": "0"}
        for args in (["init", "-q"], ["add", "--all"]):
            subprocess.run(["git", *args], cwd=cls.base, env=env, check=True, capture_output=True)
        cls.git_env = env

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(dir=self.fixture.name))
        self.addCleanup(shutil.rmtree, self.root)
        shutil.copytree(self.base, self.root, dirs_exist_ok=True,
                        ignore=lambda path, _: [self.root.name] if Path(path) == self.base else [])

    def update(self, path, fn):
        file = self.root / path
        file.write_text(fn(file.read_text()))

    def validate(self):
        return subprocess.run([sys.executable, "-B", "-E", "-s", "scripts/setup/validate-kit.py"],
                              cwd=self.root, text=True, env=self.git_env, capture_output=True, check=False)

    def assert_failure(self, expected):
        result = self.validate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(expected, result.stderr)

    def test_complete_fixture_passes_and_optional_skills_are_ignored(self):
        skill = self.root / ".agents/skills/antislop/SKILL.md"
        skill.parent.mkdir()
        skill.write_text("This optional file is neither parsed nor executed")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_toml_is_a_mandatory_failure(self):
        self.update(".codex/agents/frontend.toml", lambda text: text + "\ninvalid = [\n")
        self.assert_failure(".codex/agents/frontend.toml")

    def test_duplicate_specialist_identity(self):
        self.update(".codex/agents/frontend.toml", lambda text: text.replace('"frontend"', '"backend"', 1))
        self.assert_failure("duplicate specialist identity backend")

    def test_model_allocation_and_concurrency_drift(self):
        self.update(".codex/agents/frontend.toml", lambda text: text.replace('"medium"', '"high"', 1))
        self.update(".codex/config.toml", lambda text: text.replace("max_threads = 2", "max_threads = 3"))
        self.assert_failure("do not match the allocation policy")
        self.assert_failure("must enable exactly two")

    def test_missing_required_skill_and_standard_references(self):
        self.update(".codex/agents/reviewer.toml", lambda text: text.replace(
            ".agents/skills/code-review/SKILL.md", ".agents/skills/no-such-skill/SKILL.md"))
        self.update("AGENTS.md", lambda text: text.replace("(standards/security.md)", "(README.md)"))
        self.assert_failure("missing required skill reference")
        self.assert_failure("missing required reference standards/security.md")

    def test_missing_specialist_standard_reference(self):
        self.update(".codex/agents/reviewer.toml", lambda text: text.replace(
            "standards/engineering-principles.md", "the engineering guidance"))
        self.assert_failure(".codex/agents/reviewer.toml: missing required standard reference")

    def test_invalid_skill_frontmatter(self):
        self.update(".agents/skills/code-review/SKILL.md", lambda text: text.replace(
            "name: code-review", "name: code-review\nname: duplicate", 1))
        self.assert_failure("metadata keys must be unique strings")

    def test_broken_links_and_heading_fragments(self):
        self.update("README.md", lambda text: text + "\n[missing][reference]\n\n"
                    "[reference]: file-that-does-not-exist.md\n"
                    "[wrong heading](docs/server-setup.md#there-is-no-such-heading)\n")
        self.assert_failure("broken relative link file-that-does-not-exist.md")
        self.assert_failure("unknown heading fragment")

    def test_required_template_and_manifest(self):
        path = self.root / "templates/TASK.md.template"
        original = path.read_bytes()
        path.unlink()
        self.assert_failure("Missing, non-regular, or linked repository file: templates/TASK.md.template")
        path.write_bytes(original)
        self.update("extensions/antislop/manifest.toml", lambda text: text.replace(
            "optional = true", "optional = false"))
        self.assert_failure("Invalid extension manifest")


class ApplicationAdoptionTests(unittest.TestCase):
    def setUp(self):
        fixture = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(fixture) / "application directory"
        self.root.mkdir()
        for directory in (".codex", ".agents/skills", "standards"):
            shutil.copytree(ROOT / directory, self.root / directory,
                            ignore=shutil.ignore_patterns("antislop*"))
        shutil.copyfile(ROOT / "AGENTS.md", self.root / "AGENTS.md")

    def validate(self):
        return subprocess.run(
            [sys.executable, "-B", "-E", "-s", str(SETUP / "validate-kit.py"),
             "--application-root", str(self.root)], cwd=self.root, text=True,
            env={"PATH": ""}, capture_output=True, check=False)

    def test_make_accepts_project_without_git_kit_docs_or_bootstrap(self):
        result = subprocess.run(["make", "validate-adoption", f"APPLICATION_ROOT={self.root}"],
                                cwd=ROOT, text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: offline application adoption", result.stdout)
        self.assertEqual({path.name for path in self.root.iterdir()},
                         {".codex", ".agents", "standards", "AGENTS.md"})

    def test_rejects_specialist_identity_model_and_reference_drift(self):
        changes = {
            ".codex/agents/frontend.toml": ('name = "frontend"', 'name = "backend"'),
            ".codex/agents/qa.toml": ('model_reasoning_effort = "medium"', 'model_reasoning_effort = "low"'),
            ".codex/agents/reviewer.toml": (".agents/skills/code-review/SKILL.md", "code review"),
            ".codex/agents/backend.toml": ("standards/database.md", "the database guidance"),
            "AGENTS.md": ("(standards/security.md)", "(security.md)"),
        }
        for name, (old, new) in changes.items():
            path = self.root / name
            content = path.read_text()
            self.assertIn(old, content)
            path.write_text(content.replace(old, new))
        result = self.validate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        for expected in ("duplicate specialist identity backend", "do not match the allocation policy",
                         "missing required skill reference", "missing required standard reference",
                         "AGENTS.md: missing required reference standards/security.md"):
            self.assertIn(expected, result.stderr)

    def test_rejects_missing_and_linked_adoption_files(self):
        (self.root / "standards/testing.md").unlink()
        config = self.root / ".codex/config.toml"
        config.unlink()
        config.symlink_to(ROOT / ".codex/config.toml")
        result = self.validate()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Missing, non-regular, or linked repository file: .codex/config.toml", result.stderr)
        self.assertIn("Missing, non-regular, or linked repository file: standards/testing.md", result.stderr)


if __name__ == "__main__":
    unittest.main()
