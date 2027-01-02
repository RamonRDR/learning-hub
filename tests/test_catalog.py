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

    def sql(self):
        return next(g for g in self.data["guides"] if g["adapter"] == "sql")

    def test_publication_order_appends_new_guides_at_the_end(self):
        self.assertEqual([g["adapter"] for g in self.data["guides"]], ["python", "git", "sql", "terminal", "http-api", "fastapi", "software-testing",
                                                                       "docker", "backend-capstone", "application-security"])
        block = render_block(self.data, "pt-BR")
        self.assertLess(block.index("Git Study Guide"), block.index("SQL Study Guide"))
        self.assertLess(block.index("SQL Study Guide"), block.index("Terminal & CLI Study Guide"))
        self.assertIn("sql-study-guide/blob/main/docs/localized/README.pt-BR.md", block)
        self.assertIn("terminal-cli-study-guide/blob/main/docs/localized/README.pt-BR.md", block)
        self.assertIn("http-api-study-guide/blob/main/docs/localized/README.pt-BR.md", block)
        self.assertNotIn("http-api-study-guide/blob/v1.0.0/docs/localized/README.pt-BR.md", block)
        self.assertLess(block.index("Terminal & CLI Study Guide"), block.index("HTTP & API Study Guide"))
        self.assertIn("fastapi-study-guide/blob/main/docs/localized/README.pt-BR.md", block)
        self.assertLess(block.index("HTTP & API Study Guide"), block.index("FastAPI Study Guide"))
        self.assertIn("software-testing-study-guide/blob/main/docs/localized/README.pt-BR.md", block)
        self.assertLess(block.index("FastAPI Study Guide"), block.index("Software Testing Study Guide"))

    def test_reference_adapters_reject_wrong_lock_and_reference_inventory(self):
        for edit, expected in (
            (lambda g: g["content"].update(tree="2" * 40), "lock and content snapshot mismatch"),
            (lambda g: g["content"].update(manifest_blob="3" * 40), "lock and content snapshot mismatch"),
            (lambda g: g["inventory"].update(reference_categories=11), "reference inventory mismatch"),
            (lambda g: g["inventory"].update(operations=100), "adapter mismatch"),
            (lambda g: g["inventory"].pop("reference_entries"), "adapter mismatch"),
            (lambda g: g["inventory"].update(exercise_kind="query-exercise"), "adapter mismatch"),
        ):
            for index, label in ((4, "HTTP & API"), (5, "FastAPI"), (6, "Software Testing")):
                with self.subTest(label=label, expected=expected):
                    data = copy.deepcopy(self.data)
                    edit(data["guides"][index])
                    self.assertIn(f"{label} {expected}", check_catalog(data, self.schema))

    def test_new_release_keeps_the_content_lock(self):
        for guide in self.data["guides"]:
            with self.subTest(guide=guide["guide_id"]):
                data = copy.deepcopy(self.data)
                changed = next(g for g in data["guides"] if g["guide_id"] == guide["guide_id"])
                changed["release"].update(tag="v9.9.9", commit="1" * 40)
                self.assertEqual(check_catalog(data, self.schema), [])

    def test_reference_adapter_locks_require_exact_versions_and_blobs(self):
        for index, version, blob in ((4, "practiceApi", "practice-api/openapi.json"),
                                     (5, "inventoryService", "tests/fixtures/inventory-service/contract-cases.json"),
                                     (6, "stockroom", "integration/contract.json")):
            for edit in (
                lambda lock: lock["versions"].update({version: "1.0.0"}),
                lambda lock: lock["blobs"].pop(blob),
                lambda lock: lock.update(guideId="sql-study-guide"),
            ):
                data = copy.deepcopy(self.data)
                edit(data["guides"][index]["consumer_lock"])
                self.assertIn(f"$.guides[{index}].consumer_lock: unsupported or ambiguous lock",
                              check_catalog(data, self.schema))

    def test_reference_adapter_locks_not_interchangeable(self):
        for index, other in ((4, 5), (5, 4), (5, 6), (6, 5), (6, 7), (7, 8), (8, 9), (9, 7)):
            data = copy.deepcopy(self.data)
            data["guides"][index]["consumer_lock"] = copy.deepcopy(self.data["guides"][other]["consumer_lock"])
            self.assertTrue(check_catalog(data, self.schema))

    def test_reference_inventory_belongs_to_reference_adapters(self):
        for index in range(4):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                data["guides"][index]["inventory"].update(reference_entries=100, reference_categories=12)
                self.assertIn("reference inventory belongs to the adapters with a reference catalog",
                              check_catalog(data, self.schema))

    def test_sql_snapshot_matches_lock(self):
        guide = self.sql()
        lock = guide["consumer_lock"]
        self.assertEqual(guide["content"]["tree"], lock["tree"])
        self.assertEqual(guide["content"]["manifest_blob"], lock["blobs"]["curriculum/manifest.json"])
        for field, value in (("tree", "0" * 40), ("manifest_blob", "1" * 40)):
            with self.subTest(field=field):
                data = copy.deepcopy(self.data)
                self.sql_of(data)["content"][field] = value
                self.assertTrue(check_catalog(data, self.schema))

    def sql_of(self, data):
        return next(g for g in data["guides"] if g["adapter"] == "sql")

    def test_sql_adapter_mismatches(self):
        mutations = (
            lambda g: g.update(guide_id="other-guide"),
            lambda g: g["consumer_lock"].update(guideId="git-study-guide"),
            lambda g: g["consumer_lock"]["versions"].update(manifest="1.0.0"),
            lambda g: g["consumer_lock"]["blobs"].pop("dataset/inventory/seed.sql"),
            lambda g: g["inventory"].update(exercise_kind="challenge"),
            lambda g: g["inventory"].pop("operations"),
            lambda g: g["inventory"].update(commands=1, command_categories=1),
            lambda g: g["inventory"].update(operation_categories=101),
            lambda g: g["inventory"]["kinds"].update(reference=11, lesson=95),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                mutate(self.sql_of(data))
                self.assertTrue(check_catalog(data, self.schema))

    def test_operations_belong_to_sql_only(self):
        for index in (0, 1, 3):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                data["guides"][index]["inventory"].update(operations=1, operation_categories=1)
                self.assertTrue(check_catalog(data, self.schema))

    def test_sql_lock_shape_rejected_for_other_adapters(self):
        for index in (0, 1):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                data["guides"][index]["consumer_lock"] = copy.deepcopy(self.sql()["consumer_lock"])
                self.assertTrue(check_catalog(data, self.schema))

    def test_foreign_locks_rejected_for_sql(self):
        for index in (0, 1):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                self.sql_of(data)["consumer_lock"] = copy.deepcopy(data["guides"][index]["consumer_lock"])
                self.assertTrue(check_catalog(data, self.schema))

    def terminal_of(self, data):
        return next(g for g in data["guides"] if g["adapter"] == "terminal")

    def test_terminal_snapshot_matches_lock(self):
        guide = self.terminal_of(self.data)
        lock = guide["consumer_lock"]
        self.assertEqual(guide["content"]["tree"], lock["tree"])
        self.assertEqual(guide["content"]["manifest_blob"], lock["blobs"]["curriculum/manifest.json"])
        for field, value in (("tree", "0" * 40), ("manifest_blob", "1" * 40)):
            with self.subTest(field=field):
                data = copy.deepcopy(self.data)
                self.terminal_of(data)["content"][field] = value
                self.assertTrue(check_catalog(data, self.schema))

    def test_terminal_adapter_mismatches(self):
        mutations = (
            lambda g: g.update(guide_id="other-guide"),
            lambda g: g["consumer_lock"].update(guideId="sql-study-guide"),
            lambda g: g["consumer_lock"]["versions"].update(manifest="1.0.0"),
            lambda g: g["consumer_lock"]["blobs"].pop("curriculum/command-catalog.json"),
            lambda g: g["inventory"].update(exercise_kind="exercise"),
            lambda g: g["inventory"].pop("commands"),
            lambda g: g["inventory"].update(command_categories=121),
            lambda g: g["inventory"]["kinds"].update(reference=13, lesson=59),
        )
        for index, mutate in enumerate(mutations):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                mutate(self.terminal_of(data))
                self.assertTrue(check_catalog(data, self.schema))

    def test_terminal_and_sql_locks_not_interchangeable(self):
        for index in (0, 1, 2):
            with self.subTest(index=index):
                data = copy.deepcopy(self.data)
                data["guides"][index]["consumer_lock"] = copy.deepcopy(self.terminal_of(self.data)["consumer_lock"])
                self.assertTrue(check_catalog(data, self.schema))
                data = copy.deepcopy(self.data)
                self.terminal_of(data)["consumer_lock"] = copy.deepcopy(data["guides"][index]["consumer_lock"])
                self.assertTrue(check_catalog(data, self.schema))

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
        self.assertIn("/releases/tag/v2.1.0", render_block(self.data, "en"))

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
