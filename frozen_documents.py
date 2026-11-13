"""Read original experiment documents without restoring them to the working tree."""
import hashlib
import os
from pathlib import Path
import subprocess

SOURCE_COMMIT = "93c21787697a7cf4a0ed968b4adebf7abe6f4d3d"
DOCUMENT_SHA256 = {
    "MODEL_PLAN.md": "aaf24ed659d89e4d98b4665d76af5d024aa9e0065e32c3eeb1de932fba4f8839",
    "MODEL_PRESEASON_PLAN.md": "8bb50816d2a1c0ac3fc82b3c7e30ba70b04f2daa60cc38bde0933cf6f29a4cb5",
    "MODEL_RESET_PLAN.md": "7618897432d4bccd9c9d5e355b4fb5fc9fb43e49315cf4a2e666f9f3e0c20838",
    "PRECISION_STUDY_PLAN.md": "0546fa5e70e877b58c3deb8c991a6fb33785315d563850ae606089155503667d",
}


def read_frozen_bytes(path, *, root=None):
    path = Path(path)
    if path.name not in DOCUMENT_SHA256:
        return path.read_bytes()
    root = Path.cwd() if root is None else Path(root)
    if path.resolve() != (root / path.name).resolve():
        raise ValueError("Frozen document must use its original repository-root path")
    try:
        content = path.read_bytes()
    except FileNotFoundError:
        history = os.environ.get("MLB_HISTORY_REPOSITORY", str(root))
        content = subprocess.check_output(["git", "show", f"{SOURCE_COMMIT}:{path.name}"], cwd=history)
    if hashlib.sha256(content).hexdigest() != DOCUMENT_SHA256[path.name]:
        raise ValueError(f"Frozen document changed: {path.name}")
    return content
