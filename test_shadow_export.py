"""Empty shadow publication must work without training dependencies or private CSVs."""
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from datetime import datetime, timezone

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
        for name in ("capture_shadow.py", "capture_forecasts.py", "fetch_data.py", "reset_artifact.json", "train_reset.py"):
            shutil.copyfile(ROOT / name, self.snapshot / name)
        (self.snapshot / "t1_forecast_ledger.jsonl").write_bytes(b"")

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
            private_or_operational = {"data", "cache", "forecast_ledger.jsonl", "t1_forecast_ledger.jsonl",
                                      "game_observations.jsonl", "outcome_ledger.jsonl", "publication_receipts.jsonl",
                                      "operation_status.json", "operation_journal.jsonl", "prospective_lock.json",
                                      "prospective_evaluation.json", "t1_capture_status.json"}
            members = [member for member in archive.getmembers()
                       if member.name.split("/", 1)[0] not in private_or_operational]
            archive.extractall(self.snapshot, members=members)
        # Exercise the candidate change before commit; every other input is from immutable HEAD.
        shutil.copyfile(ROOT / "capture_shadow.py", self.snapshot / "capture_shadow.py")
        self.assertFalse((self.snapshot / "data").exists())
        self.assertFalse((self.snapshot / "cache").exists())
        for name in ("forecast_ledger.jsonl", "t1_forecast_ledger.jsonl", "game_observations.jsonl",
                     "outcome_ledger.jsonl", "publication_receipts.jsonl"):
            (self.snapshot / name).write_bytes(b"")
        artifact_bytes = (self.snapshot / "reset_artifact.json").read_bytes()
        artifact = json.loads(artifact_bytes)
        from capture_forecasts import digest
        (self.snapshot / "t1_capture_status.json").write_bytes(encoded({
            "schema_version": 1, "status": "not_ready", "reason": "synthetic_empty_export_fixture",
            "capture_mode": "manual_selected_date", "model_version": artifact["model_version"],
            "checked_at": datetime.now(timezone.utc).isoformat(), "attempted_date": "2027-04-01",
            "artifact_sha256": digest(artifact_bytes), "processed_through_date": None,
            "recorded_shadow_forecasts": 0, "publication_verified": False}))
        result = self.validate("""from pathlib import Path
import json
from datetime import datetime, timezone
from evaluate_prospective import evaluate_root
report = evaluate_root(Path.cwd(), datetime.now(timezone.utc).isoformat())
Path('prospective_evaluation.json').write_text(json.dumps(report))
from build_static import build
import subprocess
try:
    output = build(Path('public-export'))
except subprocess.CalledProcessError as error:
    raise AssertionError(error.stderr) from error
assert (output / 'api/model.json').is_file()
shadow = json.loads((output / 'api/t1-forecasts.json').read_text())
assert shadow['forecasts'] == [] and shadow['capture_status']['recorded_shadow_forecasts'] == 0
assert not any(name in sys.modules for name in ('numpy','pandas','sklearn','train_reset','train_preseason'))
""")
        self.assertEqual(result.returncode, 0, result.stderr)


class ImmutableShadowExportTests(unittest.TestCase):
    def test_nonempty_extracted_export_uses_external_history_without_git_directory(self):
        from benchmark_season import environment, prepare
        with tempfile.TemporaryDirectory() as directory:
            history, snapshot = Path(directory) / "history", Path(directory) / "snapshot"
            prepare(history, 1)
            for name in ("capture_forecasts.py", "capture_shadow.py"):
                shutil.copyfile(ROOT / name, history / name)
            env = environment(history)
            env.pop("GIT_DIR", None)
            env.pop("GIT_WORK_TREE", None)
            subprocess.run([sys.executable, "benchmark_season.py", "worker", str(history), "--stage", "evaluate"],
                           cwd=history, env=env, check=True, capture_output=True, text=True)
            subprocess.run(["git", "add", "-f", "."], cwd=history, check=True, capture_output=True)
            subprocess.run(["git", "-c", "user.name=Synthetic Test", "-c", "user.email=synthetic@example.invalid",
                            "-c", "commit.gpgsign=false", "commit", "-qm", "Record isolated nonempty export fixture"],
                           cwd=history, check=True, capture_output=True)
            source = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=history, text=True).strip()
            expected = subprocess.check_output(["git", "log", "-1", "--format=%H", source,
                                               "--", "preseason_artifact.json"], cwd=history, text=True).strip()
            snapshot.mkdir()
            content = subprocess.check_output(["git", "archive", source], cwd=history)
            with tarfile.open(fileobj=io.BytesIO(content)) as archive:
                archive.extractall(snapshot)
            self.assertFalse((snapshot / ".git").exists())
            script = f"""from pathlib import Path
import json
from benchmark_season import clocks
with clocks(Path({str(history)!r})):
    from capture_forecasts import load_artifact
    from build_static import build
    assert load_artifact()[1]['artifact_git_commit'] == {expected!r}
    output = build(Path('public-export'))
    shadow = json.loads((output / 'api/t1-forecasts.json').read_text())
    assert len(shadow['forecasts']) == 16
    assert all(row['paired_p0']['artifact_git_commit'] == {expected!r} for row in shadow['forecasts'])
"""
            result = subprocess.run([sys.executable, "-c", script], cwd=snapshot,
                env={**env, "MLB_HISTORY_REPOSITORY": str(history), "MLB_SOURCE_COMMIT": source},
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
