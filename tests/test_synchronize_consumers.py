import json
import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.catalog import ROOT, READMES, load
from scripts.synchronize_consumers import (
    ASSETS, END, LABELS, LOCK, NAMES, PREVIOUS_SLOGANS, PROFILE_READMES, START, TARGETS,
    block_range, guide_block, guide_url, image_link, local_ref, main, plan, published, related_path,
    testing_initial_block, verify_source,
)

FIXTURES = ROOT / "tests/fixtures/synchronization"
EARLIER = ("python-study-guide", "git-study-guide", "RamonRDR")
REFERENCE = ("http-api-study-guide", "fastapi-study-guide")
TESTING = "software-testing-study-guide"


class SynchronizationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name).resolve()
        self.data, self.lock, self.assets = verify_source()
        # Pre-integration blocks (D2 inputs), the blocks integrated at the pinned
        # consumer commits (the two-guide D2 outputs and the SQL v1.0.0 block) and the
        # current three-guide blocks (with the Terminal v1.0.0 block).
        self.fixtures = {"legacy": load(FIXTURES / "consumer-blocks.json"),
                         "integrated": load(FIXTURES / "integrated-blocks.json"),
                         "current": load(FIXTURES / "current-blocks.json")}

    def profile_cell(self, adapter, title, readme, locale):
        guide = next(g for g in self.data["guides"] if g["adapter"] == adapter)
        dest = guide_url(guide, locale)
        src = local_ref(readme, f"assets/learning-hub/study-{adapter}-{locale.lower()}.svg")
        release = f"https://github.com/{guide['repository']}/releases/tag/{guide['release']['tag']}"
        return ('<td width="50%" valign="top">\n'
                f'<h3><a href="{dest}">{title}</a></h3>\n'
                f'<p>{image_link(dest, src, LABELS[locale][2] + " " + NAMES[adapter])}</p>\n'
                f'<p><small><a href="{release}">{guide["release"]["tag"]}</a></small></p>\n'
                '</td>\n')

    def profile_rows(self, block, readme, locale, stage):
        """Editorial cells as the profile maintainer adds them: SQL opens a second
        two-column row (already published at the current stage) and Terminal fills it."""
        self.assertEqual(block.count("</table>"), 1)
        # The maintainer also moves the release links to the tags of the catalog.
        for guide in self.data["guides"]:
            link = f'{guide["repository"]}/releases/tag/'
            block = re.sub(re.escape(link) + r'v[\d.]+">v[\d.]+<', lambda _: f'{link}{guide["release"]["tag"]}">{guide["release"]["tag"]}<', block)
        terminal = self.profile_cell("terminal", "Terminal &amp; CLI Study Guide", readme, locale)
        if stage == "current":
            self.assertTrue(block.endswith("</td>\n</tr>\n</table>\n" + END))
            block = block.replace("</tr>\n</table>", terminal + "</tr>\n</table>")
        else:
            sql = self.profile_cell("sql", "SQL Study Guide", readme, locale)
            block = block.replace("</table>", "<tr>\n" + sql + terminal + "</tr>\n</table>")
        http = self.profile_cell("http-api", "HTTP &amp; API Study Guide", readme, locale)
        fastapi = self.profile_cell("fastapi", "FastAPI Study Guide", readme, locale)
        testing = self.profile_cell("software-testing", "Software Testing Study Guide", readme, locale)
        return block.replace("</table>", "<tr>\n" + http + fastapi + "</tr>\n<tr>\n" + testing + "</tr>\n</table>")

    def consumer(self, target, stage=None, editorial=True):
        stage = stage or {"sql-study-guide": "integrated",
                          "terminal-cli-study-guide": "current",
                          "http-api-study-guide": "current",
                          "fastapi-study-guide": "current",
                          TESTING: "current"}.get(target, "legacy")
        root = self.work / f"{target}-{stage}"
        root.mkdir()
        directory = root / ("assets/learning-hub" if target == "RamonRDR" else ASSETS)
        directory.mkdir(parents=True)
        for name, raw in self.assets.items():
            # Each consumer holds the study badges of the guides published before its
            # stage (plus its own); integrated and current ones also hold the
            # institutional badges.
            later = {"legacy": ("study-sql-", "study-terminal-"),
                     "integrated": ("study-terminal-",) if target == "sql-study-guide"
                     else ("study-sql-", "study-terminal-"),
                     "current": () if target in ("terminal-cli-study-guide", *REFERENCE, TESTING)
                     else ("study-terminal-",)}[stage]
            later += {"http-api-study-guide": ("study-fastapi-", "study-software-testing-"),
                      "fastapi-study-guide": ("study-software-testing-",), TESTING: ()}.get(
                target, ("study-http-api-", "study-fastapi-", "study-software-testing-"))
            if not name.startswith(later) and (name.startswith("study-") or stage != "legacy"):
                (directory / name).write_bytes(raw)
        readmes = PROFILE_READMES if target == "RamonRDR" else READMES
        for locale, relative in readmes.items():
            block = self.fixtures[stage][target]["blocks"][relative]
            if target == "RamonRDR" and editorial:
                block = self.profile_rows(block, relative, locale, stage)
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
        self.assertEqual(len(self.assets), 24)
        self.assertEqual(len(self.lock["source_commit"]), 40)

    def test_all_consumers_projection_and_idempotence(self):
        # (target, stage): planned paths, new files, changed paths
        cases = {("python-study-guide", "legacy"): (21, 18, 21),
                 ("python-study-guide", "integrated"): (21, 15, 18),
                 ("python-study-guide", "current"): (18, 12, 15),
                 ("git-study-guide", "legacy"): (21, 18, 21),
                 ("git-study-guide", "integrated"): (21, 15, 18),
                 ("git-study-guide", "current"): (18, 12, 15),
                 ("sql-study-guide", "integrated"): (18, 12, 15),
                 ("sql-study-guide", "current"): (18, 12, 15),
                 ("terminal-cli-study-guide", "current"): (15, 9, 12),
                 # Published blocks: each guide lacks the badges of the later guides.
                 ("http-api-study-guide", "current"): (12, 6, 9),
                 ("fastapi-study-guide", "current"): (9, 3, 6),
                 (TESTING, "current"): (6, 0, 3),
                 ("RamonRDR", "legacy"): (21, 18, 21),
                 # The published profile heading carries the previous slogan.
                 ("RamonRDR", "integrated"): (21, 15, 18),
                 ("RamonRDR", "current"): (18, 12, 12)}
        for (target, stage), (planned, created, changed) in cases.items():
            with self.subTest(target=target, stage=stage):
                root = self.consumer(target, stage)
                outputs = plan(target, root)
                self.assertEqual(len(outputs), planned)
                self.assertEqual(sum(old is None for old, _ in outputs.values()), created)
                self.assertEqual(sum(old != new for old, new in outputs.values()), changed)
                for path, (old, new) in outputs.items():
                    if old is None:
                        self.assertTrue(path.name.startswith(("badge-", "study-sql-", "study-terminal-", "study-http-api-", "study-fastapi-",
                                                              "study-software-testing-")))
                    elif path.suffix == ".md":
                        self.assertEqual(path.read_bytes(), old)
                        self.assertTrue(new.startswith("prefix é\n".encode()))
                        self.assertTrue(new.endswith("\nsuffix ñ\n".encode()))
                        self.assertLess(new.index(b"study-python-"), new.index(b"study-git-"))
                        self.assertLess(new.index(b"study-git-"), new.index(b"study-sql-"))
                        self.assertLess(new.index(b"study-sql-"), new.index(b"study-terminal-"))
                        self.assertLess(new.index(b"study-terminal-"), new.index(b"study-http-api-"))
                        self.assertLess(new.index(b"study-http-api-"), new.index(b"study-fastapi-"))
                        self.assertLess(new.index(b"study-fastapi-"), new.index(b"study-software-testing-"))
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
                    name = {"python-study-guide": "Python", "git-study-guide": "Git",
                            "sql-study-guide": "SQL", "terminal-cli-study-guide": "Terminal",
                            "http-api-study-guide": "HTTP &amp; API", "fastapi-study-guide": "FastAPI",
                            TESTING: "Software Testing"}[target]
                    self.assertIn(": " + name + "</sub>", body)
                    self.assertIn("related-guides", body)

    def test_related_topics_list_all_guides(self):
        expected = {("python-study-guide", "en"): "Related learning topics: Python, Git, SQL, Terminal, HTTP &amp; API, FastAPI and Software Testing",
                    ("git-study-guide", "pt-BR"): "Temas de estudo relacionados: Git, Python, SQL, Terminal, HTTP &amp; API, FastAPI e Software Testing",
                    ("sql-study-guide", "es"): "Temas de estudio relacionados: SQL, Python, Git, Terminal, HTTP &amp; API, FastAPI y Software Testing",
                    ("terminal-cli-study-guide", "pt-BR"):
                        "Temas de estudo relacionados: Terminal, Python, Git, SQL, HTTP &amp; API, FastAPI e Software Testing",
                    ("http-api-study-guide", "en"):
                        "Related learning topics: HTTP &amp; API, Python, Git, SQL, Terminal, FastAPI and Software Testing",
                    ("fastapi-study-guide", "es"):
                        "Temas de estudio relacionados: FastAPI, Python, Git, SQL, Terminal, HTTP &amp; API y Software Testing",
                    (TESTING, "pt-BR"):
                        "Temas de estudo relacionados: Software Testing, Python, Git, SQL, Terminal, HTTP &amp; API e FastAPI"}
        for (target, locale), label in expected.items():
            root = self.consumer(target, "current")
            self.assertIn(label.encode(), plan(target, root)[root / READMES[locale]][1])

    def test_new_guide_badge_drift_rejected(self):
        root = self.consumer("python-study-guide", "integrated")
        (root / ASSETS / "study-sql-en.svg").write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            plan("python-study-guide", root)

    def test_two_column_profile_requires_editorial_review(self):
        for stage in ("legacy", "integrated"):
            root = self.consumer("RamonRDR", stage, editorial=False)
            with self.subTest(stage=stage), self.assertRaisesRegex(ValueError, "editorial"):
                plan("RamonRDR", root)

    def test_sql_initial_form_accepted_only_for_sql(self):
        root = self.consumer("python-study-guide", "integrated")
        path = root / "README.md"
        body = path.read_text(encoding="utf-8")
        start = body.index('<p align="center"><a href="docs/specs')
        path.write_text(body[:start] + body[body.index(END):], encoding="utf-8")
        with self.assertRaises(ValueError):
            plan("python-study-guide", root)

    def test_terminal_initial_form_accepted_only_for_terminal(self):
        # The four-guide block without the related-topics link is the Terminal release
        # form; SQL accepts its own initial form only from the three-guide catalog.
        root = self.consumer("sql-study-guide", "current")
        path = root / "README.md"
        body = plan("sql-study-guide", root)[path][1].decode("utf-8")
        self.assertIn("study-terminal-", body)
        start = body.index('<p align="center"><a href="docs/specs')
        path.write_text(body[:start] + body[body.index(END):], encoding="utf-8")
        with self.assertRaises(ValueError):
            plan("sql-study-guide", root)
        terminal = self.consumer("terminal-cli-study-guide")
        self.assertNotIn(b"related-guides", (terminal / "README.md").read_bytes())
        self.assertIn(b"related-guides", plan("terminal-cli-study-guide", terminal)[terminal / "README.md"][1])

    def test_unlinked_form_accepted_only_for_http_api_and_fastapi(self):
        for target in REFERENCE:
            root = self.consumer(target)
            path = root / "README.md"
            self.assertNotIn(b"related-guides", path.read_bytes())
            new = plan(target, root)[path][1]
            self.assertIn(b"related-guides", new)
            path.write_bytes(new)
            self.assertEqual(*plan(target, root)[path])
        # FastAPI was never published with fewer than six guides.
        path.write_bytes(re.sub(rb".*study-http-api-en.*\n", b"", new))
        with self.assertRaises(ValueError):
            plan("fastapi-study-guide", root)
        # The other guides never had the current block without the related-topics link.
        root = self.consumer("sql-study-guide", "current")
        path = root / "README.md"
        path.write_bytes(re.sub(rb"<p[^\n]*related-guides[^\n]*\n", b"", plan("sql-study-guide", root)[path][1]))
        with self.assertRaises(ValueError):
            plan("sql-study-guide", root)

    def test_initial_testing_form_accepted_only_for_software_testing(self):
        root = self.consumer(TESTING)
        for locale, readme in READMES.items():
            path = root / readme
            body = path.read_text(encoding="utf-8")
            start, finish = block_range(body, START, END)
            self.assertEqual(body[start:finish], testing_initial_block(self.data, readme, locale))
            new = plan(TESTING, root)[path][1]
            self.assertIn(b"related-guides", new)
            self.assertNotIn(b"overlap-map", new)
            # A different link in place of the overlap map is not a known form.
            path.write_text(body.replace("overlap-map", "other-map"), encoding="utf-8", newline="\n")
            with self.assertRaises(ValueError):
                plan(TESTING, root)
            path.write_bytes(new)
        self.assertTrue(all(old == new for old, new in plan(TESTING, root).values()))
        # The layout of that form is not accepted in another guide.
        root = self.consumer("fastapi-study-guide")
        path = root / "README.md"
        body = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r'<p align="center">(<a [^\n]*badge-en[^\n]*</a>)</p>',
                               r'<p align="center">\n  \1\n</p>', body), encoding="utf-8", newline="\n")
        self.assertNotEqual(path.read_text(encoding="utf-8"), body)
        with self.assertRaises(ValueError):
            plan("fastapi-study-guide", root)

    def test_six_guide_blocks_rewritten_to_seven(self):
        # The blocks that the first six guides integrated before Software Testing.
        for target in TARGETS[:6]:
            root = self.consumer(target, "current")
            for locale, readme in READMES.items():
                path = root / readme
                body = path.read_text(encoding="utf-8")
                start, finish = block_range(body, START, END)
                old = guide_block(published(self.data, 6), target, readme, locale)
                self.assertNotIn("software-testing", old)
                path.write_text(body[:start] + old + body[finish:], encoding="utf-8", newline="\n")
                self.assertIn(b"study-software-testing-", plan(target, root)[path][1])

    def test_bare_ampersand_topics_accepted_as_input_only(self):
        # Five-guide blocks projected before the topic names were escaped.
        for target in ("python-study-guide", "git-study-guide", "sql-study-guide", "terminal-cli-study-guide"):
            root = self.consumer(target, "current")
            current = plan(target, root)
            for locale, readme in READMES.items():
                path = root / readme
                new = current[path][1].decode()
                old = guide_block(published(self.data, 5), target, readme, locale, escape_topics=False)
                self.assertRegex(old, r"HTTP & API</a></p>")
                start, finish = block_range(new, START, END)
                path.write_text(new[:start] + old + new[finish:], encoding="utf-8", newline="\n")
                self.assertEqual(plan(target, root)[path][1].decode(), new)
                # Later blocks never had a bare ampersand.
                bare = guide_block(self.data, target, readme, locale, escape_topics=False)
                path.write_text(new[:start] + bare + new[finish:], encoding="utf-8", newline="\n")
                with self.assertRaises(ValueError):
                    plan(target, root)
                path.write_text(new, encoding="utf-8", newline="\n")

    def test_profile_editorial_table_preserved(self):
        root = self.consumer("RamonRDR")
        for path, (old, new) in plan("RamonRDR", root).items():
            if path.suffix == ".md":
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

    def previous_slogan_consumer(self, target):
        """Integrated consumers carry the previous slogan; the release blocks of the
        later guides already carry the current one, so that form is derived."""
        if target not in ("terminal-cli-study-guide", *REFERENCE, TESTING):
            return self.consumer(target, "integrated")
        root = self.consumer(target)
        for locale, relative in READMES.items():
            path = root / relative
            path.write_bytes(path.read_bytes().replace(
                LABELS[locale][0].encode(), PREVIOUS_SLOGANS[locale].encode(), 1))
        return root

    def test_previous_slogan_rewritten_to_current(self):
        for target in TARGETS:
            with self.subTest(target=target):
                root = self.previous_slogan_consumer(target)
                readmes = PROFILE_READMES if target == "RamonRDR" else READMES
                for locale, relative in readmes.items():
                    self.assertIn(PREVIOUS_SLOGANS[locale].encode(), (root / relative).read_bytes())
                outputs = plan(target, root)
                for locale, relative in readmes.items():
                    new = outputs[root / relative][1].decode()
                    self.assertEqual(new.count(LABELS[locale][0]), 1)
                    self.assertNotIn(PREVIOUS_SLOGANS[locale], new)

    def test_unknown_slogan_rejected(self):
        for target in TARGETS:
            with self.subTest(target=target):
                root = self.previous_slogan_consumer(target)
                path = root / "README.md"
                path.write_bytes(path.read_bytes().replace(
                    PREVIOUS_SLOGANS["en"].encode(), b"Explore. Learn. Ship."))
                with self.assertRaises(ValueError):
                    plan(target, root)

    def test_profile_release_drift_rejected(self):
        root = self.consumer("RamonRDR")
        p = root / "README.md"
        p.write_bytes(p.read_bytes().replace(b"releases/tag/v2.1.0", b"releases/tag/v2.0.0"))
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
