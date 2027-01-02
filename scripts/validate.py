"""Deterministic offline validation of registry foundation documents."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import sys

GROUPS = [
    ("README.md", "docs/localized/README.pt-BR.md", "docs/localized/README.es.md"),
    ("docs/constitution.md", "docs/constitution.pt-BR.md", "docs/constitution.es.md"),
    ("docs/adr/0001-central-registry.md", "docs/adr/0001-central-registry.pt-BR.md", "docs/adr/0001-central-registry.es.md"),
    ("CONTRIBUTING.md", "CONTRIBUTING.pt-BR.md", "CONTRIBUTING.es.md"),
    ("docs/catalog.md", "docs/catalog.pt-BR.md", "docs/catalog.es.md"),
    ("docs/branding.md", "docs/branding.pt-BR.md", "docs/branding.es.md"),
    ("docs/adr/0002-deterministic-cards.md", "docs/adr/0002-deterministic-cards.pt-BR.md", "docs/adr/0002-deterministic-cards.es.md"),
    ("docs/adr/0003-consumer-synchronization.md", "docs/adr/0003-consumer-synchronization.pt-BR.md", "docs/adr/0003-consumer-synchronization.es.md"),
    ("docs/synchronization.md", "docs/synchronization.pt-BR.md", "docs/synchronization.es.md"),
    ("docs/card-generation.md", "docs/card-generation.pt-BR.md", "docs/card-generation.es.md"),
    ("docs/practice-policy.md", "docs/practice-policy.pt-BR.md", "docs/practice-policy.es.md"),
    ("docs/integration-qa-ac27.md", "docs/integration-qa-ac27.pt-BR.md", "docs/integration-qa-ac27.es.md"),
    ("docs/adr/0004-pinned-consumer-qa.md", "docs/adr/0004-pinned-consumer-qa.pt-BR.md", "docs/adr/0004-pinned-consumer-qa.es.md"),
    ("docs/adr/0005-sql-study-guide.md", "docs/adr/0005-sql-study-guide.pt-BR.md", "docs/adr/0005-sql-study-guide.es.md"),
    ("docs/adr/0006-guide-slogan.md", "docs/adr/0006-guide-slogan.pt-BR.md", "docs/adr/0006-guide-slogan.es.md"),
    ("docs/adr/0007-guide-banner-layout.md", "docs/adr/0007-guide-banner-layout.pt-BR.md", "docs/adr/0007-guide-banner-layout.es.md"),
    ("docs/adr/0008-terminal-cli-study-guide.md", "docs/adr/0008-terminal-cli-study-guide.pt-BR.md", "docs/adr/0008-terminal-cli-study-guide.es.md"),
    ("docs/adr/0009-card-guide-slogan.md", "docs/adr/0009-card-guide-slogan.pt-BR.md", "docs/adr/0009-card-guide-slogan.es.md"),
    ("docs/adr/0010-card-footer-http-api.md", "docs/adr/0010-card-footer-http-api.pt-BR.md", "docs/adr/0010-card-footer-http-api.es.md"),
    ("docs/adr/0011-card-footer-fastapi.md", "docs/adr/0011-card-footer-fastapi.pt-BR.md", "docs/adr/0011-card-footer-fastapi.es.md"),
    ("docs/adr/0012-software-testing-study-guide.md", "docs/adr/0012-software-testing-study-guide.pt-BR.md", "docs/adr/0012-software-testing-study-guide.es.md"),
    ("docs/adr/0013-docker-capstone-security.md", "docs/adr/0013-docker-capstone-security.pt-BR.md", "docs/adr/0013-docker-capstone-security.es.md"),
]
LINK = re.compile(r"!?\[[^\]\n]+\]\(([^)\s]+)\)")
PRINCIPLE = re.compile(r"^## (\d{2})\. ", re.M)
SECRET = re.compile(r"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|(?:AKIA|ASIA)[A-Z0-9]{16}|sk-(?:proj-)?[A-Za-z0-9_-]{24,})\b")


def resolve(root, source, value):
    if not value or "\\" in value:
        raise ValueError("malformed reference")
    url = urlsplit(value)
    if url.scheme or url.netloc:
        if url.scheme == "https" and url.hostname and not url.username and not url.password:
            return None
        raise ValueError("unsupported URL")
    if not url.path and url.fragment:
        return None
    if not url.path or url.path.startswith("/"):
        raise ValueError("invalid relative path")
    path = (source.parent / unquote(url.path)).resolve()
    if not path.is_relative_to(root):
        raise ValueError("reference escapes repository")
    if not path.is_file():
        raise ValueError("missing local target")
    return path.relative_to(root).as_posix()


def validate(root):
    root = root.resolve()
    errors = []
    required = {p for group in GROUPS for p in group} | {"LICENSE"}
    for name in sorted(required):
        if not (root / name).is_file():
            errors.append(f"{name}: required file missing")
    groups = {p: set(group) for group in GROUPS for p in group}
    docs = sorted(set(root.glob("*.md")) | set((root / "docs").rglob("*.md")))
    for source in docs:
        if source.is_symlink() or not source.resolve().is_relative_to(root):
            errors.append("unsafe document path")
            continue
        name = source.relative_to(root).as_posix()
        try:
            body = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            errors.append(f"{name}: unreadable UTF-8")
            continue
        centered_title = name in GROUPS[0] and body.startswith('<div align="center">\n\n<h1 align="center">Ramon Rodriguez Learning Hub</h1>\n')
        if not (body.startswith("# ") or centered_title) or not body.strip():
            errors.append(f"{name}: missing title")
        if SECRET.search(body):
            errors.append(f"{name}: suspected secret (value withheld)")
        targets = set()
        for link in LINK.findall(body):
            try:
                targets.add(resolve(root, source, link))
            except ValueError as exc:
                errors.append(f"{name}: {exc}")
        if name in groups and not groups[name].issubset(targets):
            errors.append(f"{name}: incomplete locale navigation")
        if name in GROUPS[1] and PRINCIPLE.findall(body) != [f"{n:02}" for n in range(1, 11)]:
            errors.append(f"{name}: constitution principle inventory mismatch")
    return errors


if __name__ == "__main__":
    problems = validate(Path(__file__).resolve().parents[1])
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("Registry quality: PASS (foundation structure, locale navigation, local links, constitution inventory, selected secret patterns)")
