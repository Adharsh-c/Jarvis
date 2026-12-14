import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from app.services.release import assess_release, create_release_archive


class ReleaseReadinessTests(unittest.TestCase):
    def make_task(self, task_id=1, status="done", result="Verification: PASSED"):
        return SimpleNamespace(id=task_id, status=status, result=result)

    def make_review(self, task_id=1, status="approved", review_id=1):
        return SimpleNamespace(id=review_id, task_id=task_id, status=status)

    def test_ready_only_with_done_reviewed_task_and_passed_test(self):
        report = assess_release([self.make_task()], [self.make_review()], [])
        self.assertTrue(report["ready"], report["reasons"])

    def test_unfinished_task_blocks_release(self):
        report = assess_release([self.make_task(status="blocked")], [self.make_review()], [])
        self.assertFalse(report["ready"])
        self.assertTrue(any("not done" in reason for reason in report["reasons"]))

    def test_missing_test_evidence_blocks_release(self):
        report = assess_release([self.make_task(result="Generated tests but not executed")], [self.make_review()], [])
        self.assertFalse(report["ready"])
        self.assertTrue(any("successful, executed test" in reason for reason in report["reasons"]))

    def test_missing_or_rejected_review_blocks_release(self):
        report = assess_release([self.make_task(1), self.make_task(2)], [self.make_review(1)], [])
        self.assertFalse(report["ready"])
        self.assertTrue(any("no QA review" in reason for reason in report["reasons"]))
        report = assess_release([self.make_task()], [self.make_review(status="changes_requested")], [])
        self.assertFalse(report["ready"])

    def test_open_approval_blocks_release(self):
        approval = SimpleNamespace(status="pending")
        report = assess_release([self.make_task()], [self.make_review()], [approval])
        self.assertFalse(report["ready"])

    def test_archive_excludes_secrets_and_database_and_writes_hash_manifest(self):
        import zipfile
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "project"
            root.mkdir()
            (root / "README.md").write_text("hello", encoding="utf-8")
            (root / ".env").write_text("SECRET=never", encoding="utf-8")
            (root / "local.db").write_bytes(b"database")
            (root / ".env.example").write_text("SAFE=example", encoding="utf-8")
            (root / ".git").mkdir()
            (root / ".git" / "config").write_text("git", encoding="utf-8")
            dest = Path(td) / "release.zip"
            result = create_release_archive(root, dest, {"project_id": 9})
            self.assertTrue(dest.is_file())
            self.assertEqual(result["file_count"], 2)
            with zipfile.ZipFile(dest) as archive:
                names = set(archive.namelist())
                self.assertIn("README.md", names)
                self.assertIn(".env.example", names)
                self.assertNotIn(".env", names)
                self.assertNotIn("local.db", names)
                self.assertNotIn(".git/config", names)
                manifest = json.loads(archive.read("JARVIS_RELEASE_MANIFEST.json"))
                self.assertEqual(manifest["file_count"], 2)
                self.assertEqual(len(manifest["files"][0]["sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
