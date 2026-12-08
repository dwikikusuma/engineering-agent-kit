import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.extensions import antislop


discover_project = antislop.project_root


class AntiSlopTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.upstream = root / "upstream"
        self.upstream.mkdir()
        self.project = root / "project"
        self.project.mkdir()
        self.git("init", "--quiet", "--template=")
        self.patch(antislop, "UPSTREAM", str(self.upstream))
        self.patch(antislop, "GIT_PROTOCOL", "file")
        self.manifest = {
            "revision": "",
            "version": "4.1.0",
            "repository": str(self.upstream),
            "required_files": {
                "antislop": ["VERSION"],
                "antislop-ui": ["LICENSE-web-quality-skills", "references/WEB-BASELINE.md"],
                "antislop-human": ["contrast-check.py", "contrast-mcp.py", "references/WCAG.md"],
            },
        }
        self.patch(antislop, "load_manifest", lambda: self.manifest)
        self.patch(antislop, "project_root", lambda _: self.project)
        for name in antislop.PROFILES["extended"]:
            self.write_upstream(f"skills/{name}/SKILL.md", f"---\nname: {name}\n---\n# Skill\n")
        self.write_upstream("skills/antislop-pixel/SKILL.md", "excluded\n")
        self.write_upstream("LICENSE", "MIT License\nCopyright (c) fixture\n")
        self.write_upstream("antislop.md", "# Anti-slop\n## Delivery Gate\n")
        self.write_upstream("unrelated.sh", "exit 99\n")
        for name, files in self.manifest["required_files"].items():
            for file in files:
                self.write_upstream(f"skills/{name}/{file}", "fixture\n")
        self.write_upstream("skills/antislop-ui/references/EXTRA.md", "full directories are copied\n")
        self.release()
        self.internal_skill = self.project / antislop.SKILLS / "code-review/SKILL.md"
        self.internal_skill.parent.mkdir(parents=True)
        self.internal_skill.write_text("Internal\n", encoding="utf-8")

    def patch(self, obj, name, value):
        patcher = patch.object(obj, name, value)
        patcher.start()
        self.addCleanup(patcher.stop)

    def git(self, *args):
        return antislop.git(self.upstream, *args).decode().strip()

    def write_upstream(self, relative, content):
        path = self.upstream / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def release(self, version="4.1.0"):
        self.manifest["version"] = version
        self.write_upstream("skills/antislop/VERSION", f"{version}\n")
        self.write_upstream("package.json", json.dumps({"version": version, "license": "MIT"}))
        self.git("add", "--all")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "--quiet", "-m", "Fixture release")
        self.manifest["revision"] = self.git("rev-parse", "HEAD")

    def cli(self, *args, expected=0):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            result = antislop.main(args)
        self.assertEqual(expected, result, output.getvalue())
        self.assertFalse((self.project / antislop.WORK).exists())
        return output.getvalue()

    def installed(self):
        receipt = antislop.read_receipt(self.project)
        self.assertIsNotNone(receipt)
        return receipt

    def snapshot(self):
        receipt = self.installed()
        paths = [*receipt["files"], antislop.RECEIPT]
        return {path: (self.project / path).read_bytes() for path in paths}

    def test_default_install_copies_complete_selected_directories(self):
        self.cli("install")
        receipt = self.installed()
        self.assertEqual("default", receipt["profile"])
        self.assertEqual(self.manifest["revision"], receipt["revision"])
        self.assertEqual("4.1.0", receipt["version"])
        for name in antislop.DEFAULT:
            self.assertIn(f"{antislop.SKILLS}/{name}/SKILL.md", receipt["files"])
        self.assertIn(f"{antislop.SKILLS}/antislop-ui/references/EXTRA.md", receipt["files"])
        for name in ("antislop-copywriting", "antislop-code", "antislop-pixel"):
            self.assertFalse((self.project / antislop.SKILLS / name).exists())
        for source, installed in (("antislop.md", antislop.RULEBOOK), ("LICENSE", antislop.LICENSE)):
            self.assertEqual((self.upstream / source).read_bytes(), (self.project / installed).read_bytes())
        self.assertFalse((self.project / "unrelated.sh").exists())
        self.assertEqual("Internal\n", self.internal_skill.read_text())
        with patch.object(antislop, "git", side_effect=AssertionError("status must be offline")):
            self.assertIn("All managed files verified.", self.cli("status"))

    def test_repeated_install_skips_fetch_and_preserves_files(self):
        self.cli("install")
        before = self.snapshot()
        with patch.object(antislop, "git", side_effect=AssertionError("unexpected fetch")):
            self.assertIn("already installed", self.cli("install"))
        self.assertEqual(before, self.snapshot())

    def test_extended_profile_and_switch_back(self):
        self.cli("install", "--profile", "extended")
        self.assertEqual("extended", self.installed()["profile"])
        for name in ("antislop-copywriting", "antislop-code"):
            self.assertTrue((self.project / antislop.SKILLS / name / "SKILL.md").is_file())
        self.assertFalse((self.project / antislop.SKILLS / "antislop-pixel").exists())
        self.cli("install")
        self.assertEqual("default", self.installed()["profile"])
        for name in ("antislop-copywriting", "antislop-code"):
            self.assertFalse((self.project / antislop.SKILLS / name).exists())

    def test_unsupported_profile(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            antislop.main(["install", "--profile", "pixel"])
        self.assertEqual(2, error.exception.code)
        self.assertIsNone(antislop.read_receipt(self.project))

    def test_fetched_revision_mismatch(self):
        original_git = antislop.git

        def mismatched_fetch(directory, *args):
            if args[0] == "rev-parse":
                return b"0000000000000000000000000000000000000000\n"
            return original_git(directory, *args)

        with patch.object(antislop, "git", side_effect=mismatched_fetch):
            self.assertIn("Revision mismatch", self.cli("install", expected=1))
        self.assertIsNone(antislop.read_receipt(self.project))

    def test_install_refuses_unmanaged_directory_and_rulebook(self):
        conflict = self.project / antislop.SKILLS / "antislop-ui/local.md"
        conflict.parent.mkdir()
        conflict.write_text("unmanaged")
        self.assertIn("Unmanaged destination", self.cli("install", expected=1))
        self.assertEqual("unmanaged", conflict.read_text())
        conflict.unlink()
        conflict.parent.rmdir()
        rulebook = self.project / antislop.RULEBOOK
        rulebook.write_text("unmanaged book")
        self.assertIn("Unmanaged destination", self.cli("install", expected=1))
        self.assertEqual("unmanaged book", rulebook.read_text())
        self.assertIn("Unmanaged destination", self.cli("status", expected=1))

    def test_local_modifications_and_unmanaged_additions_block_mutations(self):
        self.cli("install")
        skill = self.project / antislop.SKILLS / "antislop-ui/SKILL.md"
        original = skill.read_bytes()
        skill.write_bytes(b"local modification")
        for operation in ("install", "update", "remove"):
            self.assertIn("Modified:", self.cli(operation, expected=1))
        self.assertEqual(b"local modification", skill.read_bytes())
        skill.write_bytes(original)
        extra = skill.parent / "local.md"
        extra.write_text("unmanaged addition")
        self.assertIn("Unmanaged:", self.cli("remove", expected=1))
        self.assertEqual("unmanaged addition", extra.read_text())

    def test_failed_download_and_validation_leave_existing_installation_intact(self):
        self.cli("install")
        before = self.snapshot()
        self.manifest["revision"] = "0" * 40
        self.assertIn("Git fetch failed", self.cli("update", expected=1))
        self.assertEqual(before, self.snapshot())
        (self.upstream / "skills/antislop-ui/references/WEB-BASELINE.md").unlink()
        self.release("4.1.1")
        self.assertIn("Required upstream file missing", self.cli("update", expected=1))
        self.assertEqual(before, self.snapshot())

    def test_update_uses_approved_pin_and_preserves_profile(self):
        self.cli("install", "--profile", "extended")
        self.release("4.1.1")
        self.assertIn("Pin mismatch", self.cli("status", expected=1))
        approved = dict(self.manifest)
        self.release("4.1.2")
        self.manifest.update(approved)
        self.cli("update")
        receipt = self.installed()
        self.assertEqual("extended", receipt["profile"])
        self.assertEqual("4.1.1", receipt["version"])
        self.assertEqual(approved["revision"], receipt["revision"])
        self.cli("status")

    def test_publication_failure_rolls_back(self):
        self.cli("install")
        before = self.snapshot()
        self.release("4.1.1")
        rename = Path.rename

        def fail_on_receipt(path, target):
            if path == self.project / antislop.WORK / "staged" / antislop.RECEIPT:
                raise OSError("fixture publication failure")
            return rename(path, target)

        with patch.object(Path, "rename", fail_on_receipt):
            self.assertIn("fixture publication failure", self.cli("update", expected=1))
        self.assertEqual(before, self.snapshot())

    def test_remove_preserves_internal_and_unrelated_files(self):
        self.cli("install")
        managed = self.installed()["files"]
        unrelated = self.project / ".agents/workspace-notes.md"
        unrelated.write_text("Keep")
        self.cli("remove")
        self.assertIsNone(antislop.read_receipt(self.project))
        for name in managed:
            self.assertFalse((self.project / name).exists(), name)
        self.assertEqual("Internal\n", self.internal_skill.read_text())
        self.assertEqual("Keep", unrelated.read_text())
        self.cli("remove")

    def test_remove_rejects_forged_receipt_paths(self):
        self.cli("install")
        receipt = self.installed()
        path = self.project / antislop.RECEIPT
        for entry, error in (
            ("../outside", "Unsafe path"),
            ("/absolute", "Unsafe path"),
            (".agents/skills/antislop/../../internal", "Unsafe path"),
            (".agents/skills/code-review/SKILL.md", "Invalid managed file"),
        ):
            with self.subTest(entry=entry):
                modified = {**receipt, "files": {**receipt["files"], entry: "0" * 64}}
                path.write_text(json.dumps(modified))
                self.assertIn(error, self.cli("remove", expected=1))
                self.assertEqual("Internal\n", self.internal_skill.read_text())

    def test_upstream_symlink_is_rejected(self):
        (self.upstream / "skills/antislop-ui/linked.md").symlink_to("../../LICENSE")
        self.release("4.1.1")
        self.assertIn("Unsafe upstream entry", self.cli("install", expected=1))
        self.assertIsNone(antislop.read_receipt(self.project))

    def test_upstream_unsafe_filename_is_rejected(self):
        self.write_upstream("skills/antislop-ui/invalid\\name.md", "unsafe")
        self.release("4.1.1")
        self.assertIn("Unsafe path", self.cli("install", expected=1))
        self.assertIsNone(antislop.read_receipt(self.project))

    def test_local_symlinks_are_rejected(self):
        target = self.project / antislop.SKILLS / "antislop-ui"
        target.symlink_to(self.internal_skill.parent, target_is_directory=True)
        self.assertIn("Unsafe filesystem entry", self.cli("install", expected=1))
        self.assertTrue(target.is_symlink())
        target.unlink()
        self.cli("install")
        skill = target / "SKILL.md"
        skill.unlink()
        skill.symlink_to(self.internal_skill)
        self.assertIn("Unsafe filesystem entry", self.cli("status", expected=1))
        self.assertIn("Unsafe filesystem entry", self.cli("remove", expected=1))
        self.assertEqual("Internal\n", self.internal_skill.read_text())

    def test_status_when_absent_uses_no_git(self):
        with patch.object(antislop, "git", side_effect=AssertionError("status must be offline")):
            self.assertIn("is not installed", self.cli("status", expected=3))

    def test_status_reports_missing_and_modified_files(self):
        self.cli("install")
        skill = self.project / antislop.SKILLS / "antislop-ui/SKILL.md"
        skill.unlink()
        (self.project / antislop.RULEBOOK).write_text("local edit")
        output = self.cli("status", expected=1)
        self.assertIn("Missing: .agents/skills/antislop-ui/SKILL.md", output)
        self.assertIn(f"Modified: {antislop.RULEBOOK}", output)

    def test_project_from_nested_git_worktree(self):
        kit = self.project / "kit"
        nested = kit / "nested"
        nested.mkdir(parents=True)
        (kit / ".git").write_text("gitdir: /fixture\n")
        # Test path discovery directly because CLI calls in this fixture use a fixed destination.
        self.assertEqual(kit, discover_project(nested))


if __name__ == "__main__":
    unittest.main()
