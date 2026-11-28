from pathlib import Path
import tempfile
import unittest

from scripts.validate import GROUPS, resolve, validate


class FoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / "LICENSE").write_text("MIT", encoding="utf-8")
        for group in GROUPS:
            for rel in group:
                path = self.root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                links = []
                import os
                for other in group:
                    target = Path(os.path.relpath(self.root / other, path.parent)).as_posix()
                    links.append(f"[Language]({target})")
                extra = "\n".join(f"## {n:02}. Principle" for n in range(1, 11)) if group == GROUPS[1] else ""
                path.write_text("# Title\n\n" + " · ".join(links) + "\n\n" + extra, encoding="utf-8")

    def test_valid_foundation(self):
        self.assertEqual(validate(self.root), [])

    def test_missing_locale(self):
        (self.root / GROUPS[0][1]).unlink()
        self.assertTrue(any("required file missing" in e for e in validate(self.root)))

    def test_missing_navigation(self):
        (self.root / "README.md").write_text("# Title", encoding="utf-8")
        self.assertTrue(any("incomplete locale navigation" in e for e in validate(self.root)))

    def test_missing_target(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            resolve(self.root, self.root / "README.md", "absent.md")

    def test_escape(self):
        with self.assertRaisesRegex(ValueError, "escapes"):
            resolve(self.root, self.root / "README.md", "../outside.md")

    def test_unsafe_scheme(self):
        with self.assertRaisesRegex(ValueError, "unsupported"):
            resolve(self.root, self.root / "README.md", "javascript:alert")

    def test_external_https_offline(self):
        self.assertIsNone(resolve(self.root, self.root / "README.md", "https://example.com/"))

    def test_constitution_parity(self):
        path = self.root / GROUPS[1][2]
        path.write_text(path.read_text(encoding="utf-8").replace("## 10.", "## 11."), encoding="utf-8")
        self.assertTrue(any("inventory mismatch" in e for e in validate(self.root)))

    def test_secret_redacted(self):
        token = "ghp_" + "A" * 36
        (self.root / "extra.md").write_text("# Title\n" + token, encoding="utf-8")
        errors = validate(self.root)
        self.assertTrue(any("suspected secret" in e for e in errors))
        self.assertFalse(any(token in e for e in errors))


if __name__ == "__main__":
    unittest.main()
