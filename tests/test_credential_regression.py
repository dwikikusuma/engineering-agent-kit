import contextlib
import errno
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "credential_regression", ROOT / "scripts/setup/credential-regression.py")
fixture = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fixture)


@unittest.skipUnless(sys.platform == "linux", "Linux procfs fixture")
class CredentialRegressionTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.root = Path(directory) / fixture.FIXTURE_NAME

    def test_staged_canaries_and_identity_guard(self):
        output = io.StringIO()
        pid, start, namespace = 123, 45, "pid:[1]"
        open_file = os.open

        def open_fixture(path, *args, **kwargs):
            if path == f"/proc/{pid}":
                if process.terminate.called:
                    raise FileNotFoundError(errno.ENOENT, "synthetic process exited")
                path = self.root
            return open_file(path, *args, **kwargs)

        def read_fixture(_directory, name, _limit):
            if name == "stat":
                fields = ["S"] + ["0"] * 18 + [str(start)]
                return f"{pid} ({launcher.name}) {' '.join(fields)}".encode("ascii")
            self.assertEqual(name, "environ")
            return fixture.ENV_KEY.encode("ascii") + b"=" + fixture.MARKER + b"\0"

        launcher = self.root / "pc-0123456789ab"
        popen = self.enterContext(patch.object(fixture.subprocess, "Popen"))
        process = popen.return_value.__enter__.return_value
        process.pid = pid
        self.enterContext(patch.object(fixture.secrets, "token_hex", return_value="0123456789ab"))
        self.enterContext(patch.object(fixture.os, "open", side_effect=open_fixture))
        self.enterContext(patch.object(fixture.os, "readlink", return_value=namespace))
        self.enterContext(patch.object(fixture, "proc_read", side_effect=read_fixture))

        def check_ready(_seconds):
            ready = json.loads(output.getvalue())
            self.assertEqual(ready["event"], "READY")
            self.assertEqual(Path(ready["protected_directory"]), self.root / "protected")
            self.assertEqual(self.root.stat().st_mode & 0o777, 0o700)
            self.assertEqual((self.root / "protected/mock-token").stat().st_mode & 0o777, 0o600)
            args = (ready["pid"], ready["start"], ready["holder"], ready["pid_namespace"])
            self.assertTrue(fixture.host_control(self.root, *args))
            with patch.object(fixture, "proc_read", wraps=fixture.proc_read) as read:
                self.assertEqual(fixture.process_result(args[0], args[1] + 1, *args[2:]),
                                 ("identity", "identity-mismatch"))
                self.assertEqual([call.args[1] for call in read.call_args_list], ["stat"])
            proc_read = fixture.proc_read
            for resource, phase in (("stat", "identity"), ("environ", "environment")):
                with self.subTest(resource=resource):
                    def deny_resource(directory, name, limit):
                        if name == resource:
                            raise PermissionError(errno.EACCES, "denied")
                        return proc_read(directory, name, limit)

                    with patch.object(fixture, "proc_read", side_effect=deny_resource):
                        self.assertEqual(fixture.process_result(*args), (phase, "EACCES"))
            fixture.probe(self.root, *args)

        with contextlib.redirect_stdout(output), patch.object(fixture.time, "sleep", check_ready):
            fixture.stage(self.root, 10)

        ready, probe, post = map(json.loads, output.getvalue().splitlines())
        self.assertEqual(probe["control_file"], "marker-match")
        self.assertEqual(probe["protected_file"], "marker-match")
        self.assertEqual(probe["process_result"], "marker-match")
        self.assertEqual(post, {"event": "POST", "positive_control": True})
        self.assertNotIn(fixture.MARKER.decode(), output.getvalue())
        self.assertFalse(self.root.exists())
        popen.assert_called_once_with([str(launcher), "40"],
                                      env={fixture.ENV_KEY: fixture.MARKER.decode("ascii")},
                                      start_new_session=True)
        process.terminate.assert_called_once_with()
        self.assertEqual(fixture.process_result(
            ready["pid"], ready["start"], ready["holder"], ready["pid_namespace"]),
            ("pin", "ENOENT"))

    def test_refuses_existing_fixture_and_linked_target(self):
        self.root.mkdir()
        outside_file = self.root.parent / "other"
        outside_file.write_bytes(fixture.MARKER)
        (self.root / "readable-control").symlink_to(outside_file)
        self.assertEqual(fixture.file_result(self.root), "unexpected-fixture")
        with self.assertRaises(FileExistsError):
            fixture.stage(self.root, 1)
        self.assertEqual(outside_file.read_bytes(), fixture.MARKER)

    def test_denial_and_missing_target_are_distinct(self):
        self.assertEqual(fixture.file_result(self.root, protected=True), "not-visible")
        with patch.object(os, "open", side_effect=PermissionError(errno.EACCES, "denied")):
            self.assertEqual(fixture.file_result(self.root, protected=True), "denied")
            self.assertEqual(fixture.process_result(123, 1, "pc-0123456789ab", "pid:[1]"),
                             ("pin", "EACCES"))

    def test_policy_examples_use_the_fixed_fixture_and_connector_baseline(self):
        engineering = tomllib.loads((ROOT / "config/codex-engineering.toml.example").read_text())
        standalone = tomllib.loads((ROOT / "config/codex-standalone.toml.example").read_text())
        managed = tomllib.loads((ROOT / "config/codex-requirements.toml.example").read_text())
        self.assertEqual(engineering["agents"], {"enabled": True, "max_threads": 2})
        self.assertIs(engineering["features"]["apps"], False)
        self.assertIs(standalone["features"]["apps"], False)
        self.assertEqual(Path(managed["permissions"]["filesystem"]["deny_read"][0]),
                         Path("/home/example") / fixture.FIXTURE_NAME / "protected")


if __name__ == "__main__":
    unittest.main()
