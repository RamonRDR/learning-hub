import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.catalog import ROOT, READMES, load
from scripts.synchronize_consumers import (
    ASSETS, END, LOCK, PROFILE_READMES, START, TARGETS, main, plan,
    related_path, verify_source,
)


class SynchronizationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name).resolve()
        self.data, self.lock, self.assets = verify_source()
        self.fixtures = load(ROOT / "tests/fixtures/synchronization/consumer-blocks.json")

    def consumer(self, target):
        root = self.work / target
        root.mkdir()
        directory = root / ("assets/learning-hub" if target == "RamonRDR" else ASSETS)
        directory.mkdir(parents=True)
        for name, raw in self.assets.items():
            if name.startswith("study-"):
                (directory / name).write_bytes(raw)
        for relative, block in self.fixtures[target]["blocks"].items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(("prefix é\n" + block + "\nsuffix ñ\n").encode())
        if target != "RamonRDR":
            for locale in READMES:
                path = root / related_path(target, locale)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("related", encoding="utf-8")
        return root

    def source(self):
        root = self.work / "registry"
        root.mkdir()
        for directory in ("catalog", "schemas", "docs"):
            shutil.copytree(ROOT / directory, root / directory)
        return root

    def test_study_badge_policy_is_narrow(self):
        from scripts.validate_branding import inspect_svg
        raw = self.assets["study-python-en.svg"].decode()
        with self.assertRaises(ValueError):
            inspect_svg(raw, (207, 34))
        inspect_svg(raw, (207, 34), study_badge=True)
        for bad in (raw.replace("<text ", '<text onload="x" '),
                    raw.replace("Arial,Helvetica,sans-serif", "url(https://example.com)"),
                    raw.replace("</svg>", "<script/></svg>")):
            with self.assertRaises(ValueError):
                inspect_svg(bad, (207, 34), study_badge=True)

    def test_source_lock(self):
        self.assertEqual(len(self.assets), 9)
        self.assertEqual(len(self.lock["source_commit"]), 40)

    def test_all_consumers_projection_and_idempotence(self):
        for target in TARGETS:
            with self.subTest(target=target):
                root = self.consumer(target)
                outputs = plan(target, root)
                self.assertEqual(len(outputs), 6)
                self.assertEqual(sum(old is None for old, _ in outputs.values()), 3)
                self.assertEqual(sum(old != new for old, new in outputs.values()), 6)
                for path, (old, new) in outputs.items():
                    if old is not None:
                        self.assertEqual(path.read_bytes(), old)
                        self.assertTrue(new.startswith("prefix é\n".encode()))
                        self.assertTrue(new.endswith("\nsuffix ñ\n".encode()))
                        self.assertLess(new.index(b"study-python-"), new.index(b"study-git-"))
                        self.assertIn(b"github.com/RamonRDR/learning-hub/blob/main/", new)
                    path.write_bytes(new)
                self.assertTrue(all(old == new for old, new in plan(target, root).values()))

    def test_localized_return_links_and_current_guide(self):
        for target in TARGETS:
            root = self.consumer(target)
            paths = PROFILE_READMES if target == "RamonRDR" else READMES
            outputs = plan(target, root)
            for locale, relative in paths.items():
                body = outputs[root / relative][1].decode()
                self.assertIn("github.com/RamonRDR/learning-hub/blob/main/" + READMES[locale], body)
                if target != "RamonRDR":
                    name = "Python" if target == "python-study-guide" else "Git"
                    self.assertIn(": " + name + "</sub>", body)
                    self.assertIn("related-guides", body)

    def test_profile_editorial_table_preserved(self):
        root = self.consumer("RamonRDR")
        for path, (old, new) in plan("RamonRDR", root).items():
            if old is not None:
                self.assertEqual(old.split(b"<table>", 1)[1], new.split(b"<table>", 1)[1])

    def test_cli_check_write(self):
        root = self.consumer("python-study-guide")
        before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        args = ["synchronize_consumers.py", "--target", "python-study-guide", "--root", str(root)]
        with patch("sys.argv", args):
            self.assertEqual(main(), 1)
        self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
        with patch("sys.argv", args + ["--write"]):
            self.assertEqual(main(), 0)
        with patch("sys.argv", args):
            self.assertEqual(main(), 0)

    def test_invalid_later_locale_no_writes(self):
        target = "git-study-guide"
        root = self.consumer(target)
        path = root / READMES["es"]
        path.write_bytes(path.read_bytes().replace(END.encode(), b"missing"))
        before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
        with patch("sys.argv", ["sync", "--target", target, "--root", str(root), "--write"]):
            self.assertEqual(main(), 1)
        self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_unrecognized_guide_block_rejected(self):
        root = self.consumer("python-study-guide")
        p = root / "README.md"
        p.write_bytes(p.read_bytes().replace(START.encode(), START.encode() + b"\nmanual"))
        with self.assertRaises(ValueError):
            plan("python-study-guide", root)

    def test_profile_release_drift_rejected(self):
        root = self.consumer("RamonRDR")
        p = root / "README.md"
        p.write_bytes(p.read_bytes().replace(b"releases/tag/v2.0.0", b"releases/tag/v1.0.0"))
        with self.assertRaises(ValueError):
            plan("RamonRDR", root)

    def test_existing_asset_drift_rejected(self):
        root = self.consumer("git-study-guide")
        (root / ASSETS / "study-git-en.svg").write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            plan("git-study-guide", root)

    def test_existing_institutional_asset_drift_rejected(self):
        root = self.consumer("git-study-guide")
        (root / ASSETS / "badge-en.svg").write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            plan("git-study-guide", root)

    def test_symlink_and_hardlink_rejected(self):
        root = self.consumer("git-study-guide")
        path = root / ASSETS / "badge-en.svg"
        path.symlink_to(root / "README.md")
        with self.assertRaises(ValueError):
            plan("git-study-guide", root)
        path.unlink()
        os.link(root / "README.md", path)
        with self.assertRaises(ValueError):
            plan("git-study-guide", root)

    def test_separate_root_required(self):
        with self.assertRaises(ValueError):
            plan("git-study-guide", ROOT)
        with self.assertRaises(ValueError):
            plan("git-study-guide", ROOT.parent)

    def test_catalog_drift_rejected(self):
        root = self.source()
        path = root / "catalog/technologies.json"
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "catalog snapshot"):
            verify_source(root)

    def test_source_asset_drift_rejected(self):
        root = self.source()
        path = root / ASSETS / "badge-en.svg"
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "asset snapshot"):
            verify_source(root)

    def test_lock_inventory_rejected(self):
        root = self.source()
        path = root / LOCK
        data = load(path)
        data["assets"]["../escape.svg"] = "0" * 40
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "asset lock"):
            verify_source(root)
