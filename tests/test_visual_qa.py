"""Offline contract tests; no browser dependency in Registry quality."""
import copy
import json
import tempfile
import unittest
import subprocess
from unittest.mock import patch
from scripts import run_visual_qa as qa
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

    def test_keyboard_focus_is_mandatory(self):
        self.assertEqual(qa.automated_status({"capture": True, "keyboard_focus": False}), "fail")
        self.assertEqual(qa.automated_status({"capture": True}), "fail")
        self.assertEqual(qa.automated_status({"capture": True, "keyboard_focus": True}), "pass")

    def test_final_lookup_failure_preserves_blocked_evidence(self):
        for error in (subprocess.TimeoutExpired("git", 20), subprocess.CalledProcessError(1, "git"), RuntimeError("bad ref")):
            with self.subTest(error=type(error).__name__), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                shot = root / "shot.png"
                shot.write_bytes(b"existing screenshot bytes")
                results = [qa.blocked_result(s, "capture_incomplete") for s in select_pilot(self.matrix)]
                for result in results:
                    result.update(status="pass", attempted=True, screenshots={"full": {"path": "shot.png"}})
                with patch.object(qa, "main_refs", side_effect=error):
                    after, outcome = qa.lookup_baseline()
                qa.apply_final_baseline(results, qa.BASELINE, after, outcome)
                self.assertIsNone(after)
                self.assertEqual(outcome["status"], "unavailable")
                self.assertEqual([r["status"] for r in results], ["blocked"] * 4)
                self.assertTrue(all(r["attempted"] and "screenshots" in r for r in results))
                (root / "manifest.json").write_text(json.dumps({"results": results, "baseline_after": after}), encoding="utf-8")
                hashes = pack_evidence(root, 100000)
                self.assertIn("shot.png", hashes)
                self.assertIn("manifest.json", hashes)

    def test_initial_baseline_failure_records_four_unattempted_cases(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(qa, "main_refs", side_effect=RuntimeError("unavailable")):
            report = qa.run_pilot(select_pilot(self.matrix), Path(tmp))
        self.assertEqual(report["preflight"]["status"], "not_run")
        self.assertIsNone(report["baseline_before"])
        self.assertEqual(len(report["results"]), 4)
        self.assertTrue(all(r["status"] == "blocked" and not r["attempted"] for r in report["results"]))

    def test_final_drift_blocks_even_successful_capture(self):
        results = [{"status": "pass", "attempted": True, "screenshots": {"full": "retained"}}]
        qa.apply_final_baseline(results, qa.BASELINE, {}, {"status": "drift"})
        self.assertEqual(results[0]["status"], "blocked")
        self.assertEqual(results[0]["screenshots"]["full"], "retained")

    def test_browser_startup_failure_records_four_blocked_cases(self):
        import sys
        from types import ModuleType
        from unittest.mock import MagicMock
        api = ModuleType("playwright.sync_api")
        api.sync_playwright = MagicMock()
        pw = api.sync_playwright.return_value.__enter__.return_value
        pw.chromium.launch.side_effect = RuntimeError("no sandbox")
        with tempfile.TemporaryDirectory() as tmp, patch.dict(sys.modules, {"playwright.sync_api": api}), patch.object(qa, "main_refs", return_value=qa.BASELINE), patch.object(qa.importlib.metadata, "version", return_value="test"), patch.dict(qa.os.environ, {"GITHUB_ACTIONS": "false"}):
            report = qa.run_pilot(select_pilot(self.matrix), Path(tmp))
        pw.chromium.launch.assert_called_once_with(headless=True, chromium_sandbox=True)
        self.assertEqual(report["preflight"]["status"], "failed")
        self.assertTrue(all(r["status"] == "blocked" and not r["attempted"] for r in report["results"]))
        self.assertEqual(report["baseline_after_outcome"]["status"], "verified")

    def test_retry_after_seconds_and_date(self):
        from datetime import datetime, timezone
        now = datetime(2026, 11, 29, 0, 0, tzinfo=timezone.utc)
        self.assertEqual(qa.retry_delay("12", now), 12)
        self.assertEqual(qa.retry_delay("Sun, 29 Nov 2026 00:00:20 GMT", now), 20)
        self.assertEqual(qa.retry_delay(None, now), 60)
        self.assertEqual(qa.retry_delay("invalid", now), 60)

    def test_link_navigation_cache_and_bounded_retry(self):
        from unittest.mock import MagicMock
        clock = [0.0]
        waits = []
        def sleep(seconds):
            waits.append(seconds)
            clock[0] += seconds
        verifier = qa.LinkVerifier(sleep=sleep, clock=lambda: clock[0])
        url = qa.blob_url("learning-hub", "EN")
        other = qa.blob_url("learning-hub", "ES")
        request = MagicMock()
        first, second = MagicMock(status=429, headers={"retry-after": "5"}), MagicMock(status=200, headers={})
        request.get.side_effect = [first, second]
        verifier.observe_navigation(url, 200)
        self.assertEqual(verifier.check(url, request)["source"], "live_navigation")
        self.assertEqual(request.get.call_count, 0)
        self.assertEqual(verifier.check(other, request)["status"], 200)
        self.assertEqual(request.get.call_count, 2)
        self.assertGreaterEqual(sum(waits), 5)
        self.assertEqual(verifier.check(other, request)["attempts"], 2)
        self.assertEqual(request.get.call_count, 2)

    def test_persistent_429_or_long_wait_stops_remaining_probes(self):
        from unittest.mock import MagicMock
        for header, attempts in [("120", 1), ("1", 2)]:
            with self.subTest(header=header):
                request = MagicMock()
                request.get.return_value = MagicMock(status=429, headers={"retry-after": header})
                verifier = qa.LinkVerifier(sleep=lambda _: None, clock=lambda: 0)
                self.assertEqual(verifier.check(qa.blob_url("learning-hub", "EN"), request)["status"], 429)
                self.assertTrue(verifier.stopped)
                self.assertEqual(verifier.check(qa.blob_url("learning-hub", "ES"), request)["source"], "rate_limit_stop")
                self.assertEqual(request.get.call_count, attempts)

    def test_navigation_429_stops_probes_and_preserves_status(self):
        from unittest.mock import MagicMock
        request = MagicMock()
        verifier = qa.LinkVerifier()
        url = qa.blob_url("learning-hub", "EN")
        verifier.observe_navigation(url, 429)
        self.assertEqual(verifier.check(url, request)["status"], 429)
        self.assertIsNone(verifier.check(qa.blob_url("learning-hub", "ES"), request)["status"])
        request.get.assert_not_called()

    def test_rate_limit_blocks_not_pass_and_real_failure_remains_failure(self):
        from unittest.mock import MagicMock
        url = qa.blob_url("learning-hub", "EN")
        verifier = qa.LinkVerifier()
        verifier.observe_navigation(url, 429)
        for focus, expected in [(True, "blocked"), (False, "fail")]:
            result = {"capture_complete": True, "expected_links": [url], "checks": {"keyboard_focus": focus}}
            qa.finalize_links(result, verifier, MagicMock())
            self.assertEqual(result["status"], expected)
            self.assertFalse(result["checks"]["institutional_links_reachable"])

    def test_mermaid_permission_is_scoped(self):
        frame = "https://viewscreen.githubusercontent.com/markdown/mermaid?color_mode=dark"
        profile = qa.PROFILE_URL
        self.assertTrue(qa.permitted_mermaid_request(frame, "GET", "document", "about:blank", profile, profile))
        asset = "https://viewscreen.githubusercontent.com/static/assets/mermaid.js"
        self.assertTrue(qa.permitted_mermaid_request(asset, "GET", "script", frame, profile, profile))
        for url, method, kind, initiator, parent, target in [
            (frame, "POST", "document", "about:blank", profile, profile),
            (frame, "GET", "document", "about:blank", "", profile),
            (frame, "GET", "document", "about:blank", profile, "https://github.com/other"),
            (frame.replace("mermaid?", "geojson?"), "GET", "document", "about:blank", profile, profile),
            (asset, "GET", "script", "https://evil.test", profile, profile),
            (asset.replace("mermaid.js", "%2e%2e/a.js"), "GET", "script", frame, profile, profile),
            (asset.replace("viewscreen.githubusercontent.com", "viewscreen.githubusercontent.com.evil.test"), "GET", "script", frame, profile, profile),
        ]:
            self.assertFalse(qa.permitted_mermaid_request(url, method, kind, initiator, parent, target))
        self.assertFalse(qa.permitted_request(frame, "GET"))

    def test_redirect_is_never_delivered_to_browser(self):
        from unittest.mock import MagicMock
        for status in (301, 302, 303, 307, 308, 200):
            with self.subTest(status=status):
                route = MagicMock()
                route.request.url = "https://github.com/RamonRDR"
                route.request.method = "GET"
                route.request.resource_type = "document"
                response = MagicMock(status=status, headers={"location": "https://github.com/other"})
                route.fetch.return_value = response
                self.assertEqual(qa.deliver_checked_response(route, set()), status == 200)
                route.fetch.assert_called_once_with(max_redirects=0, max_retries=0, timeout=15000)
                response.dispose.assert_called_once()
                if status == 200:
                    route.fulfill.assert_called_once_with(response=response)
                else:
                    route.abort.assert_called_once()
                    route.fulfill.assert_not_called()

    def test_allowed_image_redirect_is_fetched_once_with_clean_headers(self):
        from unittest.mock import MagicMock
        route = MagicMock()
        route.request.url = "https://github.com/RamonRDR/learning-hub/raw/main/a.png"
        route.request.method = "GET"
        route.request.resource_type = "image"
        target = "https://raw.githubusercontent.com/RamonRDR/learning-hub/main/a.png"
        first = MagicMock(status=302, headers={"location": target})
        second = MagicMock(status=200, headers={"content-type": "image/png"})
        second.body.return_value = b"png bytes"
        route.fetch.side_effect = [first, second]
        log = set()
        self.assertTrue(qa.deliver_checked_response(route, log))
        self.assertEqual(route.fetch.call_count, 2)
        self.assertEqual(route.fetch.call_args.kwargs["url"], target)
        self.assertEqual(route.fetch.call_args.kwargs["headers"], {"accept": "image/*"})
        route.fulfill.assert_called_once_with(status=200, headers={"content-type": "image/png", "x-content-type-options": "nosniff"}, body=b"png bytes")
        self.assertIn(("github.com", "raw.githubusercontent.com", "image", "allowed"), log)
        first.dispose.assert_called_once()
        second.dispose.assert_called_once()

    def test_image_redirect_denies_unsafe_destination(self):
        from unittest.mock import MagicMock
        src = "https://github.com/RamonRDR/learning-hub/raw/main/a.png"
        for target in ("http://raw.githubusercontent.com/a", "https://evil.test/a",
                       "https://raw.githubusercontent.com.evil.test/a", "https://user@raw.githubusercontent.com/a",
                       "https://raw.githubusercontent.com:444/a", "https://127.0.0.1/a",
                       "https://viewscreen.githubusercontent.com/markdown/mermaid", src):
            with self.subTest(target=target):
                route = MagicMock()
                route.request.url = src
                route.request.method = "GET"
                route.request.resource_type = "image"
                route.fetch.return_value = MagicMock(status=302, headers={"location": target})
                self.assertFalse(qa.deliver_checked_response(route, set()))
                self.assertEqual(route.fetch.call_count, 1)
                route.fulfill.assert_not_called()

    def test_image_redirect_limit_and_final_mime(self):
        from unittest.mock import MagicMock
        for non_image in (False, True):
            route = MagicMock()
            route.request.url = "https://github.com/start"
            route.request.method = "GET"
            route.request.resource_type = "image"
            responses = [MagicMock(status=302, headers={"location": f"https://raw.githubusercontent.com/a{i}"}) for i in range(qa.REDIRECT_LIMIT + 1)]
            if non_image:
                responses = [responses[0], MagicMock(status=200, headers={"content-type": "text/html"})]
            route.fetch.side_effect = responses
            self.assertFalse(qa.deliver_checked_response(route, set()))
            self.assertEqual(route.fetch.call_count, len(responses))
            route.fulfill.assert_not_called()

    def test_navigation_503_has_one_bounded_retry(self):
        from unittest.mock import MagicMock
        url = qa.blob_url("python-study-guide", "PT-BR")
        for header, expected in [("2", [503, 200]), ("120", [503])]:
            with self.subTest(header=header):
                page = MagicMock(url=url)
                page.goto.side_effect = [MagicMock(status=503, headers={"retry-after": header}), MagicMock(status=200)]
                waits = []
                verifier = qa.LinkVerifier(sleep=waits.append)
                _, statuses = qa.navigate_pilot(page, url, verifier)
                self.assertEqual(statuses, expected)
                self.assertEqual(page.goto.call_count, len(expected))
                self.assertEqual(waits, [2] if len(expected) == 2 else [])

    def test_runtime_schema_rejects_invalid_manifest(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(qa, "main_refs", side_effect=RuntimeError("unavailable")):
            pilot = select_pilot(self.matrix)
            report = qa.run_pilot(pilot, Path(tmp))
        schema = json.loads((ROOT / "qa/visual/evidence.schema.json").read_text(encoding="utf-8"))
        qa.validate_report(report, pilot, schema)
        for kind in ("missing", "duplicate", "bad_sha", "false_pass"):
            altered = copy.deepcopy(report)
            if kind == "missing": del altered["preflight"]
            elif kind == "duplicate": altered["results"][1] = altered["results"][0]
            elif kind == "bad_sha": altered["results"][0]["expected_sha"] = "bad"
            else: altered["results"][0]["status"] = "pass"
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                qa.validate_report(altered, pilot, schema)

    def test_evidence_inventory_and_digest_are_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "manifest.json").write_text("{}", encoding="utf-8")
            (root / "summary.md").write_text("summary", encoding="utf-8")
            report = {"results": []}
            hashes = pack_evidence(root, 10000)
            self.assertGreater(qa.verify_evidence(root, report, hashes, 10000), 0)
            (root / "summary.md").write_text("tampered", encoding="utf-8")
            with self.assertRaises(ValueError):
                qa.verify_evidence(root, report, hashes, 10000)
            (root / "summary.md").write_text("summary", encoding="utf-8")
            (root / "unexpected.txt").write_text("extra", encoding="utf-8")
            with self.assertRaises(ValueError):
                qa.verify_evidence(root, report, hashes, 10000)

    def test_runtime_schema_fails_closed_on_unknown_keyword(self):
        with self.assertRaises(ValueError):
            qa.validate_schema({}, {"unsupported": True})
