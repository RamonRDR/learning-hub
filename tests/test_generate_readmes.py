import copy
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import ROOT, load
from scripts.generate_readmes import PSTART, PEND, confined, plan, presentation, replace_block


class ProjectionTests(unittest.TestCase):
    def test_current_projections(self):
        self.assertTrue(all(old == new for old, new in plan().values()))

    def test_metrics_derive_from_catalog(self):
        data = load(ROOT / "catalog/technologies.json")
        data["guides"][0]["inventory"]["modules"] += 1
        self.assertIn("33 modules", presentation(data, "en", ROOT))

    def test_order_follows_catalog(self):
        data = load(ROOT / "catalog/technologies.json")
        data["guides"].reverse()
        for locale in data["supported_locales"]:
            rendered = presentation(data, locale, ROOT)
            self.assertLess(rendered.index("study-git-"), rendered.index("study-python-"))

    def test_replace_preserves_outside_bytes(self):
        body = "prefix\n" + PSTART + "\nold\n" + PEND + "\nsuffix\n"
        replacement = PSTART + "\nnew\n" + PEND
        self.assertEqual(replace_block(body, PSTART, PEND, replacement),
                         "prefix\n" + replacement + "\nsuffix\n")

    def test_missing_duplicate_or_reversed_markers(self):
        for value in ("plain", PSTART + "\n" + PSTART + "\n" + PEND,
                      PEND + "\n" + PSTART, "prefix" + PSTART + "\n" + PEND):
            with self.assertRaises(ValueError):
                replace_block(value, PSTART, PEND, "")

    def test_plan_read_only_and_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for relative in ("catalog", "schemas", "docs"):
                shutil.copytree(ROOT / relative, root / relative)
            shutil.copy2(ROOT / "README.md", root / "README.md")
            path = root / "README.md"
            changed = path.read_bytes().replace(b"32 modules", b"99 modules")
            path.write_bytes(changed)
            outputs = plan(root)
            self.assertEqual(path.read_bytes(), changed)
            self.assertNotEqual(*outputs[path])
            for p, (_, new) in outputs.items():
                p.write_bytes(new)
            self.assertTrue(all(old == new for old, new in plan(root).values()))

    def test_missing_badge_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            with self.assertRaises(ValueError):
                presentation(load(ROOT / "catalog/technologies.json"), "en", root)

    def test_path_escape(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                confined(Path(temp).resolve(), "../outside")


if __name__ == "__main__":
    unittest.main()
