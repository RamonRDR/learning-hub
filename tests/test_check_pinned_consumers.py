import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts.check_pinned_consumers import changed, expected_paths, run_cli, snapshot, verify_checkout


class PinnedConsumerTests(unittest.TestCase):
    def test_scope(self):
        for target in ("python-study-guide", "git-study-guide", "RamonRDR"):
            paths = expected_paths(target)
            self.assertEqual(len(paths), 6)
            self.assertIn("README.md", paths)
            self.assertEqual(sum(p.endswith(".svg") for p in paths), 3)
        self.assertIn("docs/README.es.md", expected_paths("RamonRDR"))
        self.assertIn("docs/localized/README.es.md", expected_paths("git-study-guide"))
        with self.assertRaises(ValueError):
            expected_paths("unknown")

    def test_snapshot_detects_added_removed_changed_and_executable(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".git").mkdir()
            (root / ".git/config").write_text("ignored")
            for name in ("removed", "changed", "mode"):
                (root / name).write_bytes(b"original")
            before = snapshot(root)
            (root / "removed").unlink()
            (root / "changed").write_bytes(b"changed")
            (root / "added").write_bytes(b"new")
            (root / "mode").chmod(0o755)
            expected = {"removed", "changed", "added"}
            if os.name != "nt":
                expected.add("mode")
            self.assertEqual(changed(before, snapshot(root)), expected)
            self.assertNotIn(".git/config", before)

    @unittest.skipIf(os.name == "nt", "symlink privilege varies on Windows")
    def test_snapshot_rejects_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "link").symlink_to(root / "missing")
            with self.assertRaises(ValueError):
                snapshot(root)

    def test_cli_checks_exact_drift_and_status(self):
        with patch("scripts.check_pinned_consumers.subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 1, "Projection differs: README.md\n", "")
            run_cli("python-study-guide", Path("/tmp"), 1, drift={"README.md"})
            with self.assertRaises(ValueError):
                run_cli("python-study-guide", Path("/tmp"), 0)
            with self.assertRaises(ValueError):
                run_cli("python-study-guide", Path("/tmp"), 1, drift={"other"})
            run.return_value = subprocess.CompletedProcess([], 1, "Synchronization failed\n", "")
            with self.assertRaises(ValueError):
                run_cli("python-study-guide", Path("/tmp"), 1, drift={"README.md"})

    def test_checkout_rejects_wrong_head_and_dirty_state(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".git").mkdir()
            with patch("scripts.check_pinned_consumers.subprocess.check_output") as output:
                output.return_value = "b" * 40
                with self.assertRaises(ValueError):
                    verify_checkout(root, "a" * 40)
                output.side_effect = ["a" * 40, b" M README.md"]
                with self.assertRaises(ValueError):
                    verify_checkout(root, "a" * 40)


if __name__ == "__main__":
    unittest.main()
