import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.catalog import ROOT, load
from scripts.generate_cards import (
    ASSETS, BASELINE, BASELINE_BLOBS, TEMPLATES, blob_id, main, plan,
    render_card, render_digits, validate_glyphs,
)
from scripts.hub_metrics import hub_metrics


class CardTests(unittest.TestCase):
    def setUp(self):
        self.glyphs = load(ROOT / TEMPLATES / "digit-outlines.json")

    def fixture(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name).resolve()
        for directory in ("catalog", "schemas", "docs"):
            shutil.copytree(ROOT / directory, root / directory)
        return root

    def test_approved_blobs_and_current_projections(self):
        for path, (old, new) in plan().items():
            locale = path.stem.removeprefix("learning-hub-card-")
            template = (ROOT / TEMPLATES / f"learning-hub-card-{locale}.svg.in").read_text(encoding="utf-8")
            self.assertEqual(blob_id(render_card(template, BASELINE, locale, self.glyphs)), BASELINE_BLOBS[locale])
            self.assertEqual(old, new)

    def test_all_digits(self):
        validate_glyphs(self.glyphs)
        for digit in range(10):
            with self.subTest(digit=digit):
                self.assertIn(self.glyphs[str(digit)]["path"], render_digits(digit, self.glyphs))
        self.assertIn('translate(1322 0)', render_digits(32, self.glyphs))

    def test_invalid_values_and_overflow(self):
        for value in (-1, True, 3.2, "3", 10**20, 999999999999999):
            with self.subTest(value=value), self.assertRaises(ValueError):
                render_digits(value, self.glyphs)

    def test_bad_glyphs(self):
        self.glyphs["0"]["path"] = 'M0 0Z" onload="alert(1)'
        with self.assertRaises(ValueError):
            validate_glyphs(self.glyphs)

    def test_missing_digit(self):
        del self.glyphs["9"]
        with self.assertRaises(ValueError):
            validate_glyphs(self.glyphs)

    def test_metrics_and_localized_titles(self):
        data = load(ROOT / "catalog/technologies.json")
        guides = data["guides"]
        self.assertEqual(hub_metrics(data), (len(guides), sum(g["inventory"]["modules"] for g in guides),
                                             sum(g["inventory"]["entries"] for g in guides), len(data["supported_locales"])))
        for locale in BASELINE_BLOBS:
            template = (ROOT / TEMPLATES / f"learning-hub-card-{locale}.svg.in").read_text(encoding="utf-8")
            result = render_card(template, (3, 42, 336, 3), locale, self.glyphs)
            self.assertNotIn(b"@@", result)
            self.assertIn(b'width="640" height="400"', result)
            self.assertIn(b"336 ", result)
            self.assertEqual(result, render_card(template, (3, 42, 336, 3), locale, self.glyphs))

    def test_duplicate_marker(self):
        template = (ROOT / TEMPLATES / "learning-hub-card-en.svg.in").read_text(encoding="utf-8")
        with self.assertRaises(ValueError):
            render_card(template + "@@GUIDES@@", BASELINE, "en", self.glyphs)

    def test_check_write_and_idempotence(self):
        root = self.fixture()
        path = root / ASSETS / "learning-hub-card-en.svg"
        path.write_bytes(b"stale")
        with patch("scripts.generate_cards.plan", side_effect=lambda: plan(root)):
            with patch("sys.argv", ["generate_cards.py"]):
                self.assertEqual(main(), 1)
                self.assertEqual(path.read_bytes(), b"stale")
            with patch("sys.argv", ["generate_cards.py", "--write"]):
                self.assertEqual(main(), 0)
                self.assertTrue(all(old == new for old, new in plan(root).values()))
                before = path.stat().st_mtime_ns
                self.assertEqual(main(), 0)
                self.assertEqual(path.stat().st_mtime_ns, before)

    def test_invalid_later_template_no_writes(self):
        root = self.fixture()
        path = root / ASSETS / "learning-hub-card-en.svg"
        path.write_bytes(b"stale")
        bad = root / TEMPLATES / "learning-hub-card-es.svg.in"
        bad.write_bytes(bad.read_bytes().replace(b"@@ENTRIES@@", b"@@MISSING@@"))
        with patch("scripts.generate_cards.plan", side_effect=lambda: plan(root)), patch(
                "sys.argv", ["generate_cards.py", "--write"]):
            self.assertEqual(main(), 1)
            self.assertEqual(path.read_bytes(), b"stale")

    def test_static_geometry_drift(self):
        root = self.fixture()
        template = root / TEMPLATES / "learning-hub-card-en.svg.in"
        template.write_bytes(template.read_bytes().replace(b'#06111F', b'#06111E'))
        with self.assertRaisesRegex(ValueError, "geometry"):
            plan(root)

    def test_symlink_output(self):
        root = self.fixture()
        path = root / ASSETS / "learning-hub-card-en.svg"
        path.unlink()
        path.symlink_to(root / ASSETS / "learning-hub-card-es.svg")
        with self.assertRaises(ValueError):
            plan(root)

    def test_valid_inventory_change(self):
        root = self.fixture()
        path = root / "catalog/technologies.json"
        data = load(path)
        data["guides"][0]["inventory"]["modules"] += 1
        path.write_text(json.dumps(data), encoding="utf-8")
        expected = hub_metrics(data)
        for card, (old, new) in plan(root).items():
            self.assertNotEqual(old, new)
            self.assertIn(f"{expected[1]} ".encode(), new)
            self.assertEqual(card.read_bytes(), old)
        with patch("scripts.generate_cards.plan", side_effect=lambda: plan(root)), patch(
                "sys.argv", ["generate_cards.py", "--write"]):
            self.assertEqual(main(), 0)
        self.assertTrue(all(old == new for old, new in plan(root).values()))

    def test_glyph_provenance_drift(self):
        root = self.fixture()
        path = root / TEMPLATES / "digit-outlines.json"
        data = load(path)
        data["0"]["advance"] += 1
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "provenance"):
            plan(root)

    def test_invalid_catalog(self):
        root = self.fixture()
        path = root / "catalog/technologies.json"
        data = load(path)
        data["guides"][0]["inventory"]["modules"] = True
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError):
            plan(root)
