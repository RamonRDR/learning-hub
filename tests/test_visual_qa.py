"""Offline contract tests; no browser dependency in Registry quality."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from scripts.run_visual_qa import validate_matrix, select_pilot, permitted_request, pack_evidence, evaluate_layout, ROOT

class VisualQAContractTests(unittest.TestCase):
    def setUp(self):
        self.matrix = json.loads((ROOT / "qa/visual/matrix.json").read_text(encoding="utf-8"))

    def test_exact_matrix_and_pilot(self):
        validate_matrix(self.matrix)
        self.assertEqual(len(self.matrix["scenarios"]), 48)
        pilot = select_pilot(self.matrix)
        self.assertEqual(len(pilot), 4)
        self.assertEqual(len({s["repo"] for s in pilot}), 4)
        self.assertEqual({s["language"] for s in pilot}, {"EN", "PT-BR", "ES"})
        self.assertEqual({s["theme"] for s in pilot}, {"light", "dark"})
        self.assertEqual({s["device"] for s in pilot}, {"desktop", "mobile"})

    def test_reject_missing_duplicate_and_changed_url(self):
        for change in ("missing", "duplicate", "url", "sha", "pilot"):
            with self.subTest(change=change):
                m = copy.deepcopy(self.matrix)
                if change == "missing": m["scenarios"].pop()
                elif change == "duplicate": m["scenarios"][-1] = m["scenarios"][0]
                elif change == "url": m["scenarios"][0]["url"] = "https://example.org"
                elif change == "sha": m["scenarios"][0]["sha"] = "0" * 40
                else: m["pilot"][0] = m["pilot"][1]
                with self.assertRaises(ValueError): validate_matrix(m)

    def test_network_policy(self):
        for url in ("https://github.com/RamonRDR", "https://github.githubassets.com/a.js",
                    "https://camo.githubusercontent.com/a", "https://img.shields.io/badge/test"):
            self.assertTrue(permitted_request(url, "GET"))
        for url in ("http://github.com", "https://github.com.evil.test", "https://127.0.0.1",
                    "https://user@github.com", "https://github.com:444/x", "file:///etc/passwd"):
            self.assertFalse(permitted_request(url, "GET"))
        self.assertFalse(permitted_request("https://github.com", "POST"))

    def test_layout_distinguishes_overflow(self):
        self.assertTrue(evaluate_layout({"viewport":390,"scroll":390,"article":390,"article_scroll":390},390))
        self.assertFalse(evaluate_layout({"viewport":390,"scroll":500,"article":390,"article_scroll":390},390))
        self.assertFalse(evaluate_layout({"viewport":980,"scroll":980,"article":390,"article_scroll":390},390))
        self.assertFalse(evaluate_layout({"viewport":390,"scroll":390,"article":390,"article_scroll":500},390))

    def test_manifest_hashes_and_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"shot.png").write_bytes(b"fake bytes")
            manifest = pack_evidence(root, 10000)
            self.assertIn("shot.png", manifest)
            self.assertEqual(len(manifest["shot.png"]["sha256"]),64)
            self.assertTrue((root/"checksums.sha256").is_file())
            with self.assertRaises(ValueError): pack_evidence(root, 1)

    def test_symlink_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root/"real"
            target.write_text("data", encoding="utf-8")
            try:
                (root/"link").symlink_to(target)
            except OSError:
                self.skipTest("symlink unavailable on this host")
            with self.assertRaises(ValueError): pack_evidence(root, 10000)
