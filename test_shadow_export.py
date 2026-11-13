"""Empty shadow publication must work without training dependencies or private CSVs."""
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

from capture_forecasts import ROOT, encoded, event


class EmptyShadowExportTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.snapshot = Path(self.directory.name) / "snapshot"
        self.snapshot.mkdir()
        self.commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        self.artifact_commit = subprocess.check_output(["git", "log", "-1", "--format=%H", self.commit,
                                                       "--", "reset_artifact.json"], cwd=ROOT, text=True).strip()
        for name in ("capture_shadow.py", "capture_forecasts.py", "fetch_data.py", "reset_artifact.json",
                     "train_reset.py", "t1_forecast_ledger.jsonl"):
            shutil.copyfile(ROOT / name, self.snapshot / name)

    def validate(self, extra="", context=None):
        script = """import sys
from capture_shadow import load_shadow_identity, validate_shadow_archive
result = validate_shadow_archive()
assert result['validated_forecasts'] == 0
assert not any(name in sys.modules for name in ('numpy','pandas','sklearn','train_reset','train_preseason'))
""" + f"assert load_shadow_identity()[1]['artifact_git_commit'] == {self.artifact_commit!r}\n" + extra
        return subprocess.run([sys.executable, "-S", "-c", script], cwd=self.snapshot,
                              env={**os.environ, "MLB_HISTORY_REPOSITORY": str(ROOT),
                                   "MLB_SOURCE_COMMIT": self.commit, **(context or {})},
                              capture_output=True, text=True)

    def test_empty_snapshot_checks_committed_identity_without_private_data(self):
        self.assertFalse((self.snapshot / "data").exists())
        self.assertFalse((self.snapshot / ".git").exists())
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_empty_snapshot_still_rejects_missing_ledger_and_changed_artifact_or_runtime(self):
        for name, content in [("reset_artifact.json", b'{"uncommitted":true}'),
                              ("train_reset.py", b"# changed runtime\n")]:
            original = (self.snapshot / name).read_bytes()
            (self.snapshot / name).write_bytes(content)
            with self.subTest(name=name):
                result = self.validate()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("ValueError", result.stderr)
            (self.snapshot / name).write_bytes(original)
        (self.snapshot / "t1_forecast_ledger.jsonl").unlink()
        self.assertIn("Missing shadow forecast ledger", self.validate().stderr)

    def test_nonempty_snapshot_cannot_take_the_empty_shortcut(self):
        (self.snapshot / "t1_forecast_ledger.jsonl").write_bytes(encoded(event("forecast", {"synthetic_only": True})) + b"\n")
        result = self.validate()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ModuleNotFoundError", result.stderr)

    def test_immutable_context_rejects_wrong_source_or_history(self):
        for context in [{"MLB_SOURCE_COMMIT": "HEAD"}, {"MLB_SOURCE_COMMIT": "0" * 40},
                        {"MLB_HISTORY_REPOSITORY": str(self.snapshot)}, {"MLB_SOURCE_COMMIT": ""}]:
            with self.subTest(context=context):
                self.assertNotEqual(self.validate(context=context).returncode, 0)

    def test_clean_static_export_after_empty_validation_uses_system_python(self):
        content = subprocess.check_output(["git", "archive", self.commit], cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(content)) as archive:
            # Construct the source-only fixture without extracting private operational inputs.
            members = [member for member in archive.getmembers()
                       if member.name.split("/", 1)[0] not in {"data", "cache"}]
            archive.extractall(self.snapshot, members=members)
        # Exercise the candidate change before commit; every other input is from immutable HEAD.
        shutil.copyfile(ROOT / "capture_shadow.py", self.snapshot / "capture_shadow.py")
        self.assertFalse((self.snapshot / "data").exists())
        self.assertFalse((self.snapshot / "cache").exists())
        result = self.validate("""from pathlib import Path
from build_static import build
output = build(Path('public-export'))
assert (output / 'api/model.json').is_file()
assert not any(name in sys.modules for name in ('numpy','pandas','sklearn','train_reset','train_preseason'))
""")
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
