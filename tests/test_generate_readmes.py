import copy
import re
import shutil
from unittest.mock import patch
import tempfile
import unittest
from pathlib import Path

from scripts.catalog import ROOT, READMES, START, END, load
from scripts.generate_readmes import PSTART, PEND, confined, main, plan, presentation, replace_block, validate_layout


class ProjectionTests(unittest.TestCase):
    def test_current_projections(self):
        self.assertTrue(all(old == new for old, new in plan().values()))

    def test_metrics_derive_from_catalog(self):
        data = load(ROOT / "catalog/technologies.json")
        data["guides"][0]["inventory"]["modules"] += 1
        self.assertIn("129 modules", presentation(data, "en", ROOT))

    def test_navigation_uses_main_and_tables_use_release_links(self):
        data = load(ROOT / "catalog/technologies.json")
        for guide_id in ("http-api-study-guide", "fastapi-study-guide", "software-testing-study-guide",
                         "docker-study-guide", "backend-capstone-study-guide", "application-security-study-guide"):
            guide = next(g for g in data["guides"] if g["guide_id"] == guide_id)
            inventory = guide["inventory"]
            prefix = f"https://github.com/{guide['repository']}/blob/"
            for locale, filename in READMES.items():
                with self.subTest(guide=guide_id, locale=locale):
                    body = (ROOT / filename).read_text(encoding="utf-8")
                    cells = [cell.strip() for line in body.splitlines() if line.startswith("| ")
                             for cell in line.split("|") if prefix in cell]
                    self.assertEqual(len(cells), 13)  # practice 3, seniority 3, question bank 1, samples 3, mocks 3
                    expected = (inventory["quizzes"], inventory["exercises"], inventory["kinds"]["project"])
                    self.assertEqual(tuple(int(re.match(r"\[(\d+)\]", cell)[1]) for cell in cells[:3]), expected)
                    navigation = [line for line in body.splitlines() if prefix + "main/" in line]
                    self.assertEqual(len(navigation), 2)  # the study badge row and the guide list
                    self.assertTrue(all(not line.startswith("| ") for line in navigation))
                    for cell in cells:
                        self.assertIn(prefix + guide["release"]["tag"] + "/", cell)
                    readme = guide["navigation"]["readme"][locale]
                    self.assertEqual(body.count(prefix + guide["navigation"]["branch"] + "/" + readme), 2)
                    self.assertNotIn(prefix + guide["release"]["tag"] + "/" + readme + ")", body)

    def test_every_table_has_one_row_per_guide(self):
        data = load(ROOT / "catalog/technologies.json")
        size = len(data["guides"])
        for filename in READMES.values():
            rows = [line for line in (ROOT / filename).read_text(encoding="utf-8").splitlines()
                    if line.startswith("| ")]
            self.assertEqual(len(rows), 4 * (size + 1), filename)
            tables = [rows[start + 1:start + 1 + size] for start in range(0, len(rows), size + 1)]
            for number, table in enumerate(tables):
                for guide, row in zip(data["guides"], table, strict=True):
                    with self.subTest(filename=filename, table=number, guide=guide["guide_id"]):
                        prefix = f"https://github.com/{guide['repository']}/blob/{guide['release']['tag']}/"
                        cells = [cell.strip() for cell in row.split("|")[1:-1]]
                        self.assertEqual(len(cells), 4)
                        for cell in cells[1:]:
                            self.assertIn(f"]({prefix}", cell)
                        if number == 0:
                            inventory = guide["inventory"]
                            for key, cell in zip(("quizzes", "exercises", "project"), cells[1:], strict=True):
                                count = inventory.get(key, inventory["kinds"].get(key))
                                self.assertTrue(cell.startswith(f"[{count}]({prefix}"), cell)

    def test_table_rows_have_the_same_number_of_cells(self):
        for filename in READMES.values():
            header = None
            for line in (ROOT / filename).read_text(encoding="utf-8").splitlines():
                if not line.startswith("|"):
                    header = None
                    continue
                header = header or line.count("|")
                self.assertEqual(line.count("|"), header, filename)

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
            changed = path.read_bytes().replace(b"128 modules", b"99 modules")
            path.write_bytes(changed)
            outputs = plan(root)
            self.assertEqual(path.read_bytes(), changed)
            self.assertNotEqual(*outputs[path])
            for p, (_, new) in outputs.items():
                p.write_bytes(new)
            self.assertTrue(all(old == new for old, new in plan(root).values()))

    def test_overlapping_and_nested_blocks_rejected(self):
        for markers in ((START, PSTART, PEND, END),
                        (PSTART, START, END, PEND),
                        (START, PSTART, END, PEND),
                        (PSTART, START, PEND, END)):
            with self.subTest(markers=markers), self.assertRaisesRegex(ValueError, "overlapping"):
                validate_layout("\nhandwritten\n".join(markers))

    def test_disjoint_blocks_with_handwritten_content(self):
        for markers in ((PSTART, PEND, START, END), (START, END, PSTART, PEND)):
            validate_layout("\nhandwritten\n".join(markers))

    def test_overlapping_later_locale_write_rejected_without_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            for relative in ("catalog", "schemas", "docs"):
                shutil.copytree(ROOT / relative, root / relative)
            shutil.copy2(ROOT / "README.md", root / "README.md")
            english = root / "README.md"
            english.write_bytes(english.read_bytes().replace(b"128 modules", b"99 modules"))
            spanish = root / "docs/localized/README.es.md"
            body = spanish.read_text(encoding="utf-8")
            body = body.replace(START + "\n", "", 1).replace(PSTART, START + "\n" + PSTART, 1)
            spanish.write_bytes(body.encode("utf-8"))
            paths = (english, root / "docs/localized/README.pt-BR.md", spanish)
            before = {path: path.read_bytes() for path in paths}
            with patch("scripts.generate_readmes.plan", side_effect=lambda: plan(root)), patch("sys.argv", ["generate_readmes.py", "--write"]):
                self.assertEqual(main(), 1)
            self.assertEqual({path: path.read_bytes() for path in paths}, before)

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
