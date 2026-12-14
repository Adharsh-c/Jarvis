"""Release readiness and safe, reviewable project packaging for JARVIS V10.4."""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

EXCLUDED_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", "release-artifacts"}
EXCLUDED_NAMES = {".env", "id_rsa", "id_ed25519", "credentials.json", "secrets.json"}
EXCLUDED_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".pyc", ".pyo"}
MAX_FILES = 3000
MAX_TOTAL_BYTES = 100 * 1024 * 1024


def _is_sensitive_or_generated(path: Path) -> bool:
    if any(part.lower() in EXCLUDED_DIRS for part in path.parts):
        return True
    name = path.name.lower()
    if name in EXCLUDED_NAMES or name.endswith((".pem", ".key", ".p12", ".pfx")):
        return True
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return True
    if name.startswith(".env.") and name != ".env.example":
        return True
    return False


def assess_release(tasks: Iterable, reviews: Iterable, approvals: Iterable) -> dict:
    """Fail closed unless project tasks are complete, QA is clear and tests passed."""
    task_rows = list(tasks)
    review_rows = list(reviews)
    approval_rows = list(approvals)
    reasons: list[str] = []
    if not task_rows:
        reasons.append("Project has no tasks.")
    unfinished = [t for t in task_rows if getattr(t, "status", "") != "done"]
    if unfinished:
        reasons.append(f"{len(unfinished)} task(s) are not done.")
    verified = [t for t in task_rows if "Verification: PASSED" in (getattr(t, "result", "") or "")]
    if not verified:
        reasons.append("No successful, executed test verification is recorded.")
    # Only the latest review for each task is relevant.
    latest = {}
    for review in sorted(review_rows, key=lambda r: getattr(r, "id", 0)):
        latest[getattr(review, "task_id", None)] = review
    missing_reviews = [getattr(task, "id", None) for task in task_rows if getattr(task, "id", None) not in latest]
    if missing_reviews:
        reasons.append(f"{len(missing_reviews)} task(s) have no QA review.")
    not_approved = [task_id for task_id, review in latest.items() if getattr(review, "status", "") != "approved"]
    if not_approved:
        reasons.append(f"Latest review is not approved for {len(not_approved)} task(s).")
    pending = [a for a in approval_rows if getattr(a, "status", "") in {"pending", "approved", "executing"}]
    if pending:
        reasons.append(f"{len(pending)} approval(s) are pending or not finalized.")
    return {
        "ready": not reasons,
        "reasons": reasons,
        "task_count": len(task_rows),
        "completed_tasks": len(task_rows) - len(unfinished),
        "verified_task_count": len(verified),
        "reviewed_task_count": len(latest),
        "open_approval_count": len(pending),
    }


def create_release_archive(project_root: Path, destination: Path, manifest: dict) -> dict:
    """Create an atomic ZIP containing only workspace files and a hash manifest."""
    root = project_root.resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError("Project workspace does not exist.")
    files = []
    total = 0
    for path in sorted(root.rglob("*")):
        if not path.is_file() or _is_sensitive_or_generated(path.relative_to(root)):
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            raise ValueError("Workspace contains a path that escapes the project root.")
        size = resolved.stat().st_size
        total += size
        files.append((resolved, resolved.relative_to(root).as_posix(), size))
        if len(files) > MAX_FILES:
            raise ValueError(f"Release exceeds the {MAX_FILES}-file safety limit.")
        if total > MAX_TOTAL_BYTES:
            raise ValueError("Release exceeds the 100 MiB safety limit.")
    if not files:
        raise ValueError("Project workspace contains no distributable files.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination = destination.resolve()
    fd, temp_name = tempfile.mkstemp(prefix="jarvis-release-", suffix=".zip", dir=str(destination.parent))
    os.close(fd)
    file_entries = []
    try:
        with zipfile.ZipFile(temp_name, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path, relative, size in files:
                data = path.read_bytes()
                file_entries.append({"path": relative, "bytes": size, "sha256": hashlib.sha256(data).hexdigest()})
                archive.writestr(relative, data)
            final_manifest = {
                **manifest,
                "format": "jarvis-release-manifest-v1",
                "created_at": datetime.now(timezone.utc).isoformat(),
                "file_count": len(file_entries),
                "total_bytes": total,
                "files": file_entries,
                "excluded_policy": "Secrets, local databases, virtual environments, Git internals, caches and dependency folders are excluded.",
            }
            archive.writestr("JARVIS_RELEASE_MANIFEST.json", json.dumps(final_manifest, indent=2, ensure_ascii=False))
        Path(temp_name).replace(destination)
    except Exception:
        try:
            Path(temp_name).unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return {"path": str(destination), "file_count": len(file_entries), "total_bytes": total, "sha256": hashlib.sha256(destination.read_bytes()).hexdigest()}
