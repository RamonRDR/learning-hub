"""Real anonymous GitHub visual QA: four-case capture pilot only."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import itertools
import json
import os
import re
import struct
import subprocess
import time
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urljoin

ROOT = Path(__file__).resolve().parents[1]
BASELINE = {
    "learning-hub": "2091dd15ccadd97c2950831ca6da1e3c7c3e4e61",
    "python-study-guide": "8d7b167ec09e2b8c5d794bf6c7b76dc791b44c58",
    "git-study-guide": "c0b8b35e285cf9632868810500aec625f2501478",
    "RamonRDR": "cff8b11d0d738f97bfe3bd6574b58feff3fa25a5",
}
LANGUAGES = ("EN", "PT-BR", "ES")
VIEWPORTS = {"desktop": {"width": 1440, "height": 900}, "mobile": {"width": 390, "height": 844}}
THEMES = ("light", "dark")
PILOT = [
    "learning-hub--en--desktop--light",
    "python-study-guide--pt-br--desktop--dark",
    "git-study-guide--es--mobile--light",
    "RamonRDR--en--mobile--dark",
]
LIMIT = 10_000_000
HOSTS = {"github.com", "github.githubassets.com", "avatars.githubusercontent.com",
         "raw.githubusercontent.com", "user-images.githubusercontent.com",
         "private-user-images.githubusercontent.com", "camo.githubusercontent.com",
         "media.githubusercontent.com", "objects.githubusercontent.com", "img.shields.io",
         "github-readme-stats.vercel.app"}


def readme_path(repo, lang):
    if lang == "EN":
        return "README.md"
    prefix = "docs/" if repo == "RamonRDR" else "docs/localized/"
    return prefix + ("README.pt-BR.md" if lang == "PT-BR" else "README.es.md")


def blob_url(repo, lang):
    return f"https://github.com/RamonRDR/{repo}/blob/main/{readme_path(repo, lang)}"


def scenario(repo, lang, device, theme):
    return {"id": f"{repo}--{lang.lower()}--{device}--{theme}", "repo": repo,
            "sha": BASELINE[repo], "language": lang, "device": device, "theme": theme,
            "path": readme_path(repo, lang),
            "url": "https://github.com/RamonRDR" if repo == "RamonRDR" and lang == "EN"
            else blob_url(repo, lang)}


def validate_matrix(matrix):
    expected = [scenario(*args) for args in itertools.product(BASELINE, LANGUAGES, VIEWPORTS, THEMES)]
    if (matrix.get("schema_version") != 1 or matrix.get("viewports") != VIEWPORTS
            or matrix.get("pilot") != PILOT or matrix.get("scenarios") != expected):
        raise ValueError("Matrix differs from the approved 48 scenarios and four pilot cases")


def select_pilot(matrix):
    validate_matrix(matrix)
    by_id = {s["id"]: s for s in matrix["scenarios"]}
    return [by_id[key] for key in PILOT]


def permitted_request(url, method):
    try:
        parsed = urlsplit(url)
        return (method in {"GET", "HEAD"} and parsed.scheme == "https"
                and parsed.hostname in HOSTS and parsed.port in (None, 443)
                and not parsed.username and not parsed.password)
    except ValueError:
        return False


VIEWSCREEN = "viewscreen.githubusercontent.com"
PROFILE_URL = "https://github.com/RamonRDR"
MERMAID_PATH = "/markdown/mermaid"
MERMAID_COUNT = 4
LINK_INTERVAL = 1.0
LINK_WAIT_BUDGET = 90.0


def is_mermaid_frame(url):
    try:
        p = urlsplit(url)
        return (p.scheme == "https" and p.hostname == VIEWSCREEN
                and p.port in (None, 443) and not p.username and not p.password
                and p.path == MERMAID_PATH)
    except ValueError:
        return False


def permitted_mermaid_request(url, method, resource_type, frame_url, parent_url, scenario_url):
    # Official GitHub rich renderer; required by four Mermaid blocks in pinned Profile EN.
    # No blanket host permission, no top-level navigation, no other rendering formats.
    if scenario_url != PROFILE_URL or parent_url.rstrip("/") != PROFILE_URL or method not in {"GET", "HEAD"}:
        return False
    if resource_type == "document":
        return is_mermaid_frame(url)
    try:
        p = urlsplit(url)
        return (is_mermaid_frame(frame_url) and p.scheme == "https"
                and p.hostname == VIEWSCREEN and p.port in (None, 443)
                and not p.username and not p.password
                and resource_type in {"script", "stylesheet", "font", "image"}
                and p.path.startswith("/static/assets/")
                and not any(part in {".", ".."} for part in p.path.split("/"))
                and "%" not in p.path)
    except ValueError:
        return False


def retry_delay(value, now=None):
    # Retry-After can be delta-seconds or an HTTP date. Missing/malformed -> 60s.
    if value:
        if value.strip().isascii() and value.strip().isdigit():
            try:
                return float(int(value.strip()))
            except (ValueError, OverflowError):
                return float("inf")
        try:
            target = parsedate_to_datetime(value)
            if target.tzinfo is not None:
                return max(0.0, (target - (now or datetime.now(timezone.utc))).total_seconds())
        except (TypeError, ValueError, OverflowError):
            pass
    return 60.0


class LinkVerifier:
    """One run-scoped cache; serial probes, one retry, shared wait budget, stop on persistent 429."""
    def __init__(self, sleep=time.sleep, clock=time.monotonic, budget=LINK_WAIT_BUDGET):
        self.cache = {}
        self.sleep = sleep
        self.clock = clock
        self.budget = budget
        self.last_request = None
        self.stopped = False

    def observe_navigation(self, url, status):
        if status == 200:
            self.cache[url] = {"status": 200, "source": "live_navigation", "attempts": 0}
        elif status == 429:
            self.cache[url] = {"status": 429, "source": "live_navigation", "attempts": 0}
            self.stopped = True

    def check(self, url, request):
        if url in self.cache:
            return self.cache[url]
        if self.stopped:
            return {"status": None, "source": "rate_limit_stop", "attempts": 0}
        # Only callers' fixed matrix targets are accepted; no redirects.
        if url not in {blob_url(r, l) for r in BASELINE for l in LANGUAGES}:
            raise ValueError("Link target outside canonical matrix")
        attempts = 0
        for _ in range(2):
            if self.last_request is not None:
                self.sleep(max(0.0, LINK_INTERVAL - (self.clock() - self.last_request)))
            self.last_request = self.clock()
            attempts += 1
            try:
                resp = request.get(url, timeout=15000, max_redirects=0)
                try:
                    status = resp.status
                    header = resp.headers.get("retry-after")
                finally:
                    resp.dispose()
            except Exception:
                self.cache[url] = {"status": None, "source": "probe_error", "attempts": attempts}
                return self.cache[url]
            if status != 429:
                self.cache[url] = {"status": status, "source": "probe", "attempts": attempts}
                return self.cache[url]
            delay = max(LINK_INTERVAL, retry_delay(header))
            if attempts == 2 or delay > self.budget:
                self.stopped = True
                self.cache[url] = {"status": 429, "source": "rate_limit", "attempts": attempts}
                return self.cache[url]
            self.budget -= delay
            self.sleep(delay)
        raise AssertionError("unreachable")


def finalize_links(result, verifier, request):
    if "expected_links" not in result:
        return
    details = {url: verifier.check(url, request) for url in result.pop("expected_links")}
    result["institutional_links"] = {url: item["status"] for url, item in details.items()}
    result["link_evidence"] = details
    checks = result["checks"]
    checks["institutional_links_reachable"] = all(item["status"] == 200 for item in details.values())
    transient = any(item["status"] in {None, 429} for item in details.values())
    other_failure = any(not value for key, value in checks.items() if key != "institutional_links_reachable")
    hard_link_failure = any(item["status"] not in {None, 429, 200} for item in details.values())
    if result.get("capture_complete") and transient and not other_failure and not hard_link_failure:
        result["status"] = "blocked"
        result["block_reason"] = "link_verification_unavailable"
    elif result.get("capture_complete"):
        result["status"] = automated_status(checks)


REDIRECT_LIMIT = 3
REDIRECT_STATUSES = {301, 302, 303, 307, 308}
IMAGE_REDIRECT_HOSTS = {"github.com", "raw.githubusercontent.com", "media.githubusercontent.com",
                        "user-images.githubusercontent.com", "camo.githubusercontent.com",
                        "objects.githubusercontent.com"}


def image_redirect_target(current, location, method, resource_type):
    # Only public image delivery on existing explicitly approved GitHub hosts.
    # Documents, scripts, styles, Mermaid frames and other requests cannot redirect.
    if not location or resource_type != "image" or method not in {"GET", "HEAD"}:
        return None
    if any(ord(ch) < 33 or ord(ch) == 127 or ch == chr(92) for ch in location):
        return None
    try:
        target = urljoin(current, location)
        src, dst = urlsplit(current), urlsplit(target)
        if (src.hostname not in IMAGE_REDIRECT_HOSTS or dst.hostname not in IMAGE_REDIRECT_HOSTS
                or not permitted_request(target, method) or dst.fragment):
            return None
        return target
    except ValueError:
        return None


def deliver_checked_response(route, redirect_log):
    """No automatic redirect; validate each image hop before requesting it."""
    req = route.request
    current = req.url
    visited = {current}
    for hop in range(REDIRECT_LIMIT + 1):
        options = {"max_redirects": 0, "max_retries": 0, "timeout": 15000}
        if hop:
            # Do not forward authentication, cookies, referer or arbitrary headers.
            options.update(url=current, method=req.method, headers={"accept": "image/*"})
        response = route.fetch(**options)
        try:
            if response.status in REDIRECT_STATUSES:
                target = image_redirect_target(current, response.headers.get("location"), req.method, req.resource_type)
                source_host = urlsplit(current).hostname or "unknown"
                target_host = urlsplit(target).hostname if target else "denied"
                if not target or target in visited or hop == REDIRECT_LIMIT:
                    redirect_log.add((source_host, target_host, req.resource_type, "blocked"))
                    route.abort()
                    return False
                redirect_log.add((source_host, target_host, req.resource_type, "allowed"))
                visited.add(target)
                current = target
                continue
            if 300 <= response.status < 400 and response.status != 304:
                route.abort()
                return False
            if hop:
                # A redirect may not convert an image request into executable HTML.
                if response.status != 200 or not response.headers.get("content-type", "").lower().startswith("image/"):
                    route.abort()
                    return False
                route.fulfill(status=response.status,
                              headers={"content-type": response.headers["content-type"],
                                       "x-content-type-options": "nosniff"},
                              body=response.body())
            else:
                route.fulfill(response=response)
            return True
        finally:
            response.dispose()
    raise AssertionError("unreachable")


def navigate_pilot(page, url, verifier):
    response = page.goto(url, wait_until="domcontentloaded", timeout=35000)
    statuses = [response.status if response else None]
    if response and response.status == 503 and page.url.rstrip("/") == url.rstrip("/"):
        # One bounded retry for a transient 503, sharing the existing wait budget.
        delay = max(LINK_INTERVAL, retry_delay(response.headers.get("retry-after")))
        if not verifier.stopped and delay <= verifier.budget:
            verifier.budget -= delay
            verifier.sleep(delay)
            response = page.goto(url, wait_until="domcontentloaded", timeout=35000)
            statuses.append(response.status if response else None)
    return response, statuses


def evaluate_layout(metrics, width):
    # Internal table scrolling is allowed, document/README overflow is not.
    return (abs(metrics["viewport"] - width) <= 2
            and metrics["scroll"] <= metrics["viewport"] + 2
            and metrics["article_scroll"] <= metrics["article"] + 2)


def pack_evidence(root, limit):
    hashes = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("Evidence may not contain symlinks")
        if p.is_file() and p.name != "checksums.sha256":
            data = p.read_bytes()
            hashes[p.relative_to(root).as_posix()] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
    if not hashes:
        raise ValueError("No evidence files")
    checksums = "".join(f'{v["sha256"]}  {k}\n' for k, v in hashes.items())
    if sum(v["bytes"] for v in hashes.values()) + len(checksums.encode()) > limit:
        raise ValueError("Evidence exceeds pilot storage ceiling")
    (root / "checksums.sha256").write_text(checksums, encoding="utf-8")
    return hashes


def utc():
    return datetime.now(timezone.utc).isoformat()


def main_refs():
    refs = {}
    env = {k: v for k, v in os.environ.items() if k in {"PATH", "HOME", "SSL_CERT_FILE", "SSL_CERT_DIR"}}
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
    for repo in BASELINE:
        out = subprocess.run(["git", "-c", "credential.helper=", "ls-remote",
                              f"https://github.com/RamonRDR/{repo}.git", "refs/heads/main"],
                             check=True, capture_output=True, text=True, timeout=20, env=env).stdout
        match = re.fullmatch(r"([0-9a-f]{40})\s+refs/heads/main\s*", out)
        if not match:
            raise RuntimeError("Could not identify public main ref")
        refs[repo] = match.group(1)
    return refs


def expected_links(s):
    repo, lang = s["repo"], s["language"]
    return set([blob_url(repo, l) for l in LANGUAGES] +
               [blob_url(r, lang) for r in ("learning-hub", "python-study-guide", "git-study-guide") if r != repo])


def png_dimensions(path):
    with path.open("rb") as fh:
        data = fh.read(24)
    if len(data) != 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("Screenshot is not PNG")
    return list(struct.unpack(">II", data[16:24]))


def automated_status(checks):
    return "pass" if checks.get("keyboard_focus") is True and all(checks.values()) else "fail"


def blocked_result(s, reason):
    return {"id": s["id"], "url": s["url"], "expected_sha": s["sha"], "language": s["language"],
            "device": s["device"], "requested_theme": s["theme"], "viewport": VIEWPORTS[s["device"]],
            "utc": utc(), "status": "blocked", "visual_acceptance": "pending", "checks": {},
            "block_reason": reason, "attempted": False}


def capture(browser, s, output, verifier):
    viewport = VIEWPORTS[s["device"]]
    mobile = s["device"] == "mobile"
    result = {"id": s["id"], "url": s["url"], "expected_sha": s["sha"], "language": s["language"],
              "device": s["device"], "requested_theme": s["theme"], "viewport": viewport,
              "utc": utc(), "status": "blocked", "visual_acceptance": "pending", "checks": {}}
    result["attempted"] = True
    checks = result["checks"]
    blocked = set()
    blocked_details = set()
    mermaid_requests = set()
    redirect_blocks = set()
    redirect_hops = set()
    transport_errors = set()
    ctx = browser.new_context(viewport=viewport, screen=viewport, device_scale_factor=1, is_mobile=mobile,
                              has_touch=mobile, color_scheme=s["theme"], service_workers="block",
                              locale="en-US", reduced_motion="reduce", accept_downloads=False)
    def network(route):
        req = route.request
        host = urlsplit(req.url).hostname or "non-https"
        allowed = permitted_request(req.url, req.method)
        if not allowed:
            try:
                frame = req.frame
                parent = frame.parent_frame
                allowed = permitted_mermaid_request(req.url, req.method, req.resource_type,
                                                    frame.url, parent.url if parent else "", s["url"])
            except Exception:
                allowed = False
            if allowed:
                mermaid_requests.add(req.resource_type)
        if allowed:
            try:
                if not deliver_checked_response(route, redirect_hops):
                    redirect_blocks.add((host, req.resource_type))
            except Exception:
                transport_errors.add((host, req.resource_type))
                try:
                    route.abort()
                except Exception:
                    pass
            return
        if req.resource_type in {"image", "stylesheet", "font", "document", "script"}:
            host = urlsplit(req.url).hostname or "non-https"
            blocked.add(host)
            blocked_details.add((host, req.resource_type))
        route.abort()
    ctx.route("**/*", network)
    ctx.route_web_socket("**/*", lambda ws: ws.close())
    page = ctx.new_page()
    page.set_default_timeout(15_000)
    try:
        response, statuses = navigate_pilot(page, s["url"], verifier)
        result["navigation_statuses"] = statuses
        result["final_url"] = page.url if permitted_request(page.url, "GET") else "unexpected destination"
        result["http_status"] = response.status if response else None
        checks["live_page"] = bool(response and response.status == 200 and page.url.rstrip("/") == s["url"].rstrip("/"))
        if response and page.url.rstrip("/") == s["url"].rstrip("/"):
            verifier.observe_navigation(s["url"], response.status)
        if not checks["live_page"]:
            result["block_reason"] = "navigation_http_" + str(result["http_status"])
            raise RuntimeError("Live page identity not proven")
        article = page.locator("article.markdown-body")
        article.wait_for(state="visible")
        if article.count() != 1:
            raise RuntimeError("README container not unique")
        text = article.inner_text()
        markers = {
            "learning-hub": ["Ramon Rodriguez Learning Hub", "Explore. Learn. Build."],
            "python-study-guide": ["Guia de Estudos de Python", "Estude. Entenda. Pratique."],
            "git-study-guide": ["Git Study Guide", "Estudia. Comprende. Practica."],
            "RamonRDR": ["Ramon Rodriguez", "Explore. Learn. Build.", "Software Developer"],
        }
        checks["identity_language"] = all(marker in text for marker in markers[s["repo"]])
        checks["semantic_heading"] = article.locator("h1").count() >= 1
        checks["accessible_links"] = article.locator("a[href]").evaluate_all(
            "(links) => links.every(a => Boolean((a.innerText || a.getAttribute('aria-label') || a.getAttribute('title') || '').trim() || [...a.querySelectorAll('img')].some(i => (i.alt || '').trim()) || a.querySelector('svg[aria-hidden=true]')))")
        # GitHub uses lazy loading. Request all README images without changing layout.
        article.locator("img").evaluate_all("(imgs) => imgs.forEach(i => i.loading = 'eager')")
        try:
            page.wait_for_function("() => [...document.querySelectorAll('article.markdown-body img')].every(i => i.complete && i.naturalWidth > 0)", timeout=25_000)
        except Exception:
            pass
        image_metrics = article.locator("img").evaluate_all("""imgs => ({
          total: imgs.length,
          loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
          alt: imgs.filter(i => (i.alt || '').trim()).length,
          outside: imgs.filter(i => i.getBoundingClientRect().width > i.closest('article').clientWidth + 2).length
        })""")
        result["images"] = image_metrics
        checks["images_loaded"] = image_metrics["total"] > 0 and image_metrics["loaded"] == image_metrics["total"]
        checks["alt_present"] = image_metrics["alt"] == image_metrics["total"]
        checks["image_width"] = image_metrics["outside"] == 0
        theme = page.evaluate("""() => {
          const root = document.documentElement;
          const dark = matchMedia('(prefers-color-scheme: dark)').matches;
          const mode = root.getAttribute('data-color-mode');
          let bg = getComputedStyle(document.body).backgroundColor;
          if (bg === 'rgba(0, 0, 0, 0)' || bg === 'transparent') bg = getComputedStyle(root).backgroundColor;
          const rgb = bg.match(/[\\d.]+/g)?.slice(0, 3).map(Number);
          const luminance = rgb?.length === 3 ? (0.2126*rgb[0]+0.7152*rgb[1]+0.0722*rgb[2])/255 : null;
          return {mode, prefers_dark: dark, background: bg, luminance,
                  effective: luminance === null ? 'unknown' : luminance < .5 ? 'dark' : 'light'};
        }""")
        result["theme"] = theme
        checks["theme_applied"] = theme["effective"] == s["theme"] and theme["prefers_dark"] == (s["theme"] == "dark") and theme["mode"] in {"auto", s["theme"]}
        metrics = article.evaluate("""a => ({
          viewport: window.innerWidth, scroll: document.documentElement.scrollWidth,
          article: a.clientWidth, article_scroll: a.scrollWidth,
          height: document.documentElement.scrollHeight,
          touch: navigator.maxTouchPoints
        })""")
        result["layout"] = metrics
        checks["viewport_overflow"] = evaluate_layout(metrics, viewport["width"]) and (metrics["touch"] > 0) == mobile
        hrefs = set(article.locator("a[href]").evaluate_all("(links) => links.map(a => a.href)"))
        expected = expected_links(s)
        checks["institutional_links_present"] = expected.issubset(hrefs)
        # Defer link probes until after the four real navigations. Reuse exact HTTP 200 evidence.
        result["expected_links"] = sorted(expected)
        if s["url"] == PROFILE_URL:
            # The four rich displays are part of the pinned README, not optional decoration.
            frames = article.locator('iframe[src^="https://viewscreen.githubusercontent.com/markdown/mermaid"]')
            try:
                frames.first.wait_for(state="attached", timeout=15000)
                for index in range(min(frames.count(), MERMAID_COUNT)):
                    frames.nth(index).scroll_into_view_if_needed(timeout=5000)
                rendered = 0
                for frame in page.frames:
                    if is_mermaid_frame(frame.url):
                        try:
                            frame.locator("svg").first.wait_for(state="visible", timeout=5000)
                            rendered += 1
                        except Exception:
                            pass
                result["mermaid"] = {"expected": MERMAID_COUNT, "frames": frames.count(), "rendered": rendered}
                checks["mermaid_rendered"] = frames.count() == MERMAID_COUNT and rendered == MERMAID_COUNT
            except Exception:
                result["mermaid"] = {"expected": MERMAID_COUNT, "frames": frames.count(), "rendered": 0}
                checks["mermaid_rendered"] = False
        # Measure again after rich rendering, immediately before screenshots.
        result["layout_before_rich_render"] = metrics
        metrics = article.evaluate("""a => ({
          viewport: window.innerWidth, scroll: document.documentElement.scrollWidth,
          article: a.clientWidth, article_scroll: a.scrollWidth,
          height: document.documentElement.scrollHeight,
          touch: navigator.maxTouchPoints
        })""")
        result["layout"] = metrics
        checks["viewport_overflow"] = evaluate_layout(metrics, viewport["width"]) and (metrics["touch"] > 0) == mobile
        checks["image_width"] = article.locator("img").evaluate_all(
            "(imgs) => imgs.every(i => i.getBoundingClientRect().width <= i.closest('article').clientWidth + 2)")
        # Capture top and full page; all visual judgments remain pending.
        page.evaluate("window.scrollTo(0,0)")
        shotdir = output / "screenshots"
        shotdir.mkdir(exist_ok=True)
        shots = {}
        result["screenshots"] = shots
        for kind, full in (("viewport", False), ("full", True)):
            path = shotdir / f'{s["id"]}--{kind}.png'
            page.screenshot(path=str(path), full_page=full, animations="disabled", scale="css", timeout=25_000)
            dims = png_dimensions(path)
            shots[kind] = {"path": path.relative_to(output).as_posix(), "dimensions": dims}
        result["screenshots"] = shots
        checks["capture"] = (shots["viewport"]["dimensions"] == [viewport["width"], viewport["height"]]
                             and shots["full"]["dimensions"][1] >= metrics["height"])
        checks["network_policy"] = not blocked
        # Check one real tab focus traversal; not a complete keyboard/a11y audit.
        page.keyboard.press("Tab")
        result["keyboard_focus"] = bool(page.evaluate("() => document.activeElement && document.activeElement !== document.body"))
        checks["keyboard_focus"] = result["keyboard_focus"]
        result["capture_complete"] = True
        result["status"] = "blocked"
        result["block_reason"] = "link_verification_pending"
    except Exception as exc:
        # Do not dump arbitrary page content, URLs, headers or exception strings to CI.
        result["error_type"] = type(exc).__name__
    finally:
        result["blocked_resource_hosts"] = sorted(blocked)
        result["blocked_resource_types"] = [list(item) for item in sorted(blocked_details)]
        result["mermaid_allowed_resource_types"] = sorted(mermaid_requests)
        result["redirect_blocks"] = [list(item) for item in sorted(redirect_blocks)]
        result["redirect_hops"] = [list(item) for item in sorted(redirect_hops)]
        result["transport_errors"] = [list(item) for item in sorted(transport_errors)]
        if result.get("capture_complete"):
            checks["network_policy"] = not blocked and not redirect_blocks and not transport_errors
        ctx.close()
    return result


def lookup_baseline():
    try:
        refs = main_refs()
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        return None, {"status": "unavailable", "error_type": type(exc).__name__}
    return refs, {"status": "verified" if refs == BASELINE else "drift"}


def apply_final_baseline(results, before, after, outcome):
    if before != BASELINE or after != BASELINE or outcome["status"] != "verified":
        for result in results:
            result["status"] = "blocked"
            result["baseline_verification"] = outcome["status"]
            if result.get("attempted"):
                result["block_reason"] = "final_baseline_" + outcome["status"]
    return results


def sandbox_preflight(browser):
    ctx = browser.new_context(service_workers="block", offline=True)
    try:
        page = ctx.new_page()
        page.set_content("<button>Sandbox probe</button>")
        if page.locator("button").inner_text() != "Sandbox probe":
            raise RuntimeError("Sandbox renderer probe failed")
    finally:
        ctx.close()


def run_pilot(pilot, output):
    before, before_outcome = lookup_baseline()
    results = [blocked_result(item, "baseline_before_" + before_outcome["status"]) for item in pilot]
    version = None
    preflight = {"status": "not_run"}
    dependency_version = None
    if before_outcome["status"] == "verified":
        results = [blocked_result(item, "browser_preflight_failed") for item in pilot]
        try:
            from playwright.sync_api import sync_playwright
            dependency_version = importlib.metadata.version("playwright")
            with sync_playwright() as pw:
                options = {"headless": True, "chromium_sandbox": True}
                if os.getenv("GITHUB_ACTIONS") == "true":
                    executable = "/opt/lh-visual-qa/chrome-headless-shell-linux64/chrome-headless-shell"
                    if not Path(executable).is_file():
                        raise RuntimeError("Scoped browser executable unavailable")
                    options["executable_path"] = executable
                browser = pw.chromium.launch(**options)
                try:
                    version = browser.version
                    sandbox_preflight(browser)
                    preflight = {"status": "passed", "chromium_sandbox": True}
                    verifier = LinkVerifier()
                    for index, item in enumerate(pilot):
                        if verifier.stopped:
                            results[index] = blocked_result(item, "navigation_rate_limit_stop")
                            continue
                        try:
                            results[index] = capture(browser, item, output, verifier)
                        except Exception as exc:
                            results[index] = blocked_result(item, "capture_infrastructure_failure")
                            results[index]["attempted"] = True
                            results[index]["error_type"] = type(exc).__name__
                    # One anonymous request context and serial, deduplicated fixed-target probes.
                    request = pw.request.new_context()
                    try:
                        for result in results:
                            finalize_links(result, verifier, request)
                            if result.get("capture_complete") and result["status"] != "blocked":
                                result.pop("block_reason", None)
                    finally:
                        request.dispose()
                finally:
                    browser.close()
        except Exception as exc:
            if preflight["status"] != "passed":
                preflight = {"status": "failed", "error_type": type(exc).__name__, "chromium_sandbox": True}
            else:
                preflight["cleanup_error_type"] = type(exc).__name__
                for result in results:
                    result["status"] = "blocked"
                    result["block_reason"] = "browser_cleanup_failure"
    after, after_outcome = lookup_baseline()
    apply_final_baseline(results, before, after, after_outcome)
    return {"schema_version": 1, "mode": "pilot", "run_id": os.getenv("GITHUB_RUN_ID", "local"),
            "head": os.getenv("VISUAL_QA_HEAD", "local"), "utc": utc(),
            "playwright": dependency_version, "browser": version, "preflight": preflight,
            "baseline_before": before, "baseline_after": after,
            "baseline_before_outcome": before_outcome, "baseline_after_outcome": after_outcome,
            "results": results, "visual_acceptance": "pending",
            "upload_status": "blocked_pending_free_storage_verification"}


def validate_schema(value, schema, path="$"):
    """Strict, offline validator for the explicitly supported contract vocabulary."""
    supported = {"$schema", "title", "type", "required", "properties", "items", "minItems",
                 "maxItems", "const", "enum", "format", "pattern", "minimum"}
    if set(schema) - supported:
        raise ValueError("Unsupported schema keyword at " + path)
    kinds = {"object": dict, "array": list, "string": str, "boolean": bool,
             "integer": int, "null": type(None), "number": (int, float)}
    if "type" in schema:
        types = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(isinstance(value, kinds[t]) and not (isinstance(value, bool) and t in {"integer", "number"}) for t in types):
            raise ValueError("Schema type mismatch at " + path)
    if "const" in schema and (value != schema["const"] or type(value) is not type(schema["const"])):
        raise ValueError("Schema constant mismatch at " + path)
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError("Schema enum mismatch at " + path)
    if "pattern" in schema and (not isinstance(value, str) or not re.fullmatch(schema["pattern"], value)):
        raise ValueError("Schema pattern mismatch at " + path)
    if schema.get("format") == "date-time":
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                raise ValueError("timezone required")
        except (ValueError, AttributeError, TypeError) as exc:
            raise ValueError("Schema date-time mismatch at " + path) from exc
    if "minimum" in schema and value < schema["minimum"]:
        raise ValueError("Schema minimum mismatch at " + path)
    if isinstance(value, dict):
        if set(schema.get("required", [])) - set(value):
            raise ValueError("Missing required field at " + path)
        for key, child in schema.get("properties", {}).items():
            if key in value:
                validate_schema(value[key], child, path + "." + key)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", len(value)):
            raise ValueError("Schema array size mismatch at " + path)
        if "items" in schema:
            for index, item in enumerate(value):
                validate_schema(item, schema["items"], f"{path}[{index}]")


def validate_report(report, pilot, schema):
    validate_schema(report, schema)
    if [r["id"] for r in report["results"]] != [s["id"] for s in pilot]:
        raise ValueError("Evidence IDs differ from approved pilot")
    required_checks = {"live_page", "identity_language", "semantic_heading", "accessible_links",
                       "images_loaded", "alt_present", "image_width", "theme_applied",
                       "viewport_overflow", "institutional_links_present", "institutional_links_reachable",
                       "capture", "network_policy", "keyboard_focus"}
    for result, scenario_item in zip(report["results"], pilot):
        for result_key, scenario_key in (("url", "url"), ("expected_sha", "sha"), ("language", "language"),
                                         ("device", "device"), ("requested_theme", "theme")):
            if result[result_key] != scenario_item[scenario_key]:
                raise ValueError("Evidence identity mismatch")
        if result["viewport"] != VIEWPORTS[scenario_item["device"]]:
            raise ValueError("Evidence viewport mismatch")
        shots = result.get("screenshots", {})
        for kind, shot in shots.items():
            if kind not in {"viewport", "full"} or shot["path"] != f'screenshots/{result["id"]}--{kind}.png':
                raise ValueError("Unexpected screenshot path")
        if result["status"] == "pass":
            required = required_checks | ({"mermaid_rendered"} if scenario_item["url"] == PROFILE_URL else set())
            checks = result["checks"]
            if not result["attempted"] or not required.issubset(checks) or not all(v is True for v in checks.values()):
                raise ValueError("PASS lacks mandatory successful checks")
            if set(shots) != {"viewport", "full"}:
                raise ValueError("PASS lacks screenshot pair")
            if report["baseline_before"] != BASELINE or report["baseline_after"] != BASELINE:
                raise ValueError("PASS without verified baseline")
            if report["preflight"].get("status") != "passed" or report["preflight"].get("chromium_sandbox") is not True:
                raise ValueError("PASS without sandbox preflight")


def verify_evidence(root, report, hashes, limit):
    expected = {"manifest.json", "summary.md"}
    for result in report["results"]:
        for shot in result.get("screenshots", {}).values():
            name = shot["path"]
            expected.add(name)
            if png_dimensions(root / name) != shot["dimensions"]:
                raise ValueError("Screenshot dimensions mismatch")
    if set(hashes) != expected:
        raise ValueError("Evidence inventory differs from manifest")
    actual = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("Evidence may not contain symlinks")
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
    if actual != expected | {"checksums.sha256"}:
        raise ValueError("Unexpected or missing evidence file")
    checksum_text = "".join(f'{hashes[name]["sha256"]}  {name}\n' for name in sorted(expected))
    if (root / "checksums.sha256").read_text(encoding="utf-8") != checksum_text:
        raise ValueError("Checksums inventory mismatch")
    total = (root / "checksums.sha256").stat().st_size
    for name in sorted(expected):
        data = (root / name).read_bytes()
        total += len(data)
        if hashes[name] != {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}:
            raise ValueError("Evidence digest or size mismatch")
    if total > limit:
        raise ValueError("Evidence exceeds pilot storage ceiling")
    return total


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise SystemExit("Output must be a fresh directory")
    matrix = json.loads((ROOT / "qa/visual/matrix.json").read_text(encoding="utf-8"))
    pilot = select_pilot(matrix)
    output.mkdir(parents=True)
    report = run_pilot(pilot, output)
    results = report["results"]
    (output / "manifest.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary = "# Visual QA capture pilot\n\nVisual acceptance: PENDING; artifact upload: BLOCKED (free storage unverified).\n\n"
    summary += "\n".join(f'- {r["id"]}: {r["status"]}' for r in results) + "\n"
    (output / "summary.md").write_text(summary, encoding="utf-8")
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    try:
        schema = json.loads((ROOT / "qa/visual/evidence.schema.json").read_text(encoding="utf-8"))
        validate_report(report, pilot, schema)
        hashes = pack_evidence(output, LIMIT)
        total = verify_evidence(output, report, hashes, LIMIT)
        print(json.dumps({"files": hashes, "verified_bytes": total, "evidence_validation": "pass",
                          "upload_status": report["upload_status"]}, sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"evidence_validation": "blocked", "error_type": type(exc).__name__}))
        return 1
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write(summary)
    return int(any(r["status"] != "pass" for r in results) or report["baseline_after"] != BASELINE)


if __name__ == "__main__":
    raise SystemExit(main())
