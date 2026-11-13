"""Original document fallback accepts only fixed, hash-verified historical bytes."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from frozen_documents import DOCUMENT_SHA256, SOURCE_COMMIT, read_frozen_bytes

ROOT = Path(__file__).resolve().parent


class FrozenDocumentTests(unittest.TestCase):
    def test_real_history_fallback_and_present_bytes_have_original_hashes(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"MLB_HISTORY_REPOSITORY": str(ROOT)}):
            root = Path(folder)
            for name, expected in DOCUMENT_SHA256.items():
                path = root / name
                content = read_frozen_bytes(path, root=root)
                self.assertEqual(hashlib.sha256(content).hexdigest(), expected)
                self.assertFalse(path.exists())
                path.write_bytes(content)
                with patch("frozen_documents.subprocess.check_output", side_effect=AssertionError("No fallback needed")):
                    self.assertEqual(read_frozen_bytes(path, root=root), content)
                path.write_bytes(content + b"changed")
                with self.assertRaisesRegex(ValueError, "Frozen document changed"):
                    read_frozen_bytes(path, root=root)

    def test_unknown_paths_and_invalid_history_never_supply_frozen_bytes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with patch("frozen_documents.subprocess.check_output", return_value=b"forged") as lookup:
                with self.assertRaises(FileNotFoundError):
                    read_frozen_bytes(root / "unknown.md", root=root)
                with self.assertRaisesRegex(ValueError, "repository-root path"):
                    read_frozen_bytes(root / "nested/MODEL_PLAN.md", root=root)
                lookup.assert_not_called()
                with self.assertRaisesRegex(ValueError, "Frozen document changed"):
                    read_frozen_bytes(root / "MODEL_PLAN.md", root=root)
                self.assertEqual(lookup.call_args.args[0], ["git", "show", f"{SOURCE_COMMIT}:MODEL_PLAN.md"])
            with patch("frozen_documents.subprocess.check_output", side_effect=subprocess.CalledProcessError(128, "git")):
                with self.assertRaises(subprocess.CalledProcessError):
                    read_frozen_bytes(root / "MODEL_PLAN.md", root=root)

    def test_regular_inputs_are_read_without_historical_fallback(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"
            path.write_bytes(b'{"original": true}')
            with patch("frozen_documents.subprocess.check_output", side_effect=AssertionError("No fallback allowed")):
                self.assertEqual(read_frozen_bytes(path), path.read_bytes())

    def test_training_and_diagnostic_hashes_work_after_document_removal(self):
        from train_model import digest
        from analyze_robustness import sha256 as robustness_hash
        from assess_precision import sha256 as precision_hash
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"MLB_HISTORY_REPOSITORY": str(ROOT)}):
            root = Path(folder)
            with patch("frozen_documents.Path.cwd", return_value=root), patch("assess_precision.ROOT", root):
                for name, expected in DOCUMENT_SHA256.items():
                    for function in (digest, robustness_hash, precision_hash):
                        self.assertEqual(function(root / name), expected)


if __name__ == "__main__":
    unittest.main()
