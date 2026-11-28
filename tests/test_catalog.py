import copy
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import ROOT, check_catalog, load, render_block, validate


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.data = load(ROOT / "catalog/technologies.json")
        self.schema = load(ROOT / "schemas/technology-catalog.schema.json")

    def test_current_catalog(self):
        self.assertEqual(validate(), [])

    def test_duplicate_id(self):
        self.data["guides"].append(copy.deepcopy(self.data["guides"][0]))
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_publication_order(self):
        ids = [g["guide_id"] for g in self.data["guides"]]
        self.assertEqual(ids[:2], ["python-study-guide", "git-study-guide"])
        for locale in self.data["supported_locales"]:
            block = render_block(self.data, locale)
            self.assertLess(block.index("Python Study Guide"), block.index("Git Study Guide"))

    def test_wrong_version(self):
        self.data["schema_version"] = "2.0.0"
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_bool_is_not_integer(self):
        self.data["guides"][0]["inventory"]["modules"] = True
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_lock_adapter_mismatch(self):
        self.data["guides"][0]["consumer_lock"] = self.data["guides"][1]["consumer_lock"]
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_unknown_fields(self):
        self.data["guides"][0]["deployment"] = True
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_missing_locale(self):
        del self.data["guides"][0]["description"]["es"]
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_path_escape(self):
        self.data["guides"][0]["documentation"]["reference_validator"] = "../script.py"
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_bad_count(self):
        self.data["guides"][0]["inventory"]["entries"] += 1
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_short_revision(self):
        self.data["guides"][0]["consumer_lock"]["revision"] = "abc123"
        self.assertTrue(check_catalog(self.data, self.schema))

    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text('{"a": 1, "a": 2}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load(path)

    def test_nonfinite_or_float(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for value in ("NaN", "Infinity", "1.0"):
                path.write_text(value, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load(path)

    def test_locale_projection(self):
        self.assertIn("/blob/main/docs/localized/README.es.md", render_block(self.data, "es"))
        self.assertIn("/releases/tag/v2.0.0", render_block(self.data, "en"))

    def test_projection_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in ("catalog/technologies.json", "schemas/technology-catalog.schema.json",
                             "README.md", "docs/localized/README.pt-BR.md", "docs/localized/README.es.md"):
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes((ROOT / relative).read_bytes())
            readme = root / "README.md"
            readme.write_text(readme.read_text(encoding="utf-8").replace("Python Study Guide", "Other Guide"), encoding="utf-8")
            self.assertTrue(any("projection differs" in e for e in validate(root)))


if __name__ == "__main__":
    unittest.main()
