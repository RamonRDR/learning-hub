"""Generate only marked registry README blocks; default is read-only check."""
import argparse
import sys
from pathlib import Path

if __package__:
    from .catalog import ROOT, READMES, START, END, check_catalog, load, registry_readme_url, render_block
    from .hub_metrics import hub_metrics
else:
    from catalog import ROOT, READMES, START, END, check_catalog, load, registry_readme_url, render_block
    from hub_metrics import hub_metrics

PSTART = "<!-- hub-presentation:start -->"
PEND = "<!-- hub-presentation:end -->"
LABELS = {
    "en": ("published guides", "modules", "curriculum entries", "supported languages", "Study"),
    "pt-BR": ("guias publicados", "módulos", "entradas curriculares", "idiomas disponíveis", "Estude"),
    "es": ("guías publicadas", "módulos", "entradas curriculares", "idiomas disponibles", "Estudia"),
}
BADGE_NAMES = {"python": "Python", "git": "Git", "sql": "SQL", "terminal": "Terminal", "http-api": "HTTP & API",
               "fastapi": "FastAPI", "software-testing": "Software Testing", "docker": "Docker",
               "backend-capstone": "Backend Capstone", "application-security": "Application Security"}


def confined(root, relative):
    path = root / relative
    if not path.resolve().is_relative_to(root) or any(
        p.is_symlink() for p in (path, *path.parents) if p.is_relative_to(root)
    ):
        raise ValueError("unsafe input or output path")
    if not path.is_file():
        raise ValueError("required file missing")
    return path


def block_range(body, start, end):
    if body.count(start) != 1 or body.count(end) != 1:
        raise ValueError("missing or duplicate projection markers")
    a, b = body.index(start), body.index(end)
    if a >= b:
        raise ValueError("reversed projection markers")
    for index, marker in ((a, start), (b, end)):
        finish = index + len(marker)
        if index > 0 and body[index - 1] != "\n":
            raise ValueError("marker must begin a line")
        if body[finish:finish + 1] not in ("", "\n"):
            raise ValueError("marker must end a line")
    return a, b + len(end)


def validate_layout(body):
    """Validate both original ranges before replacing any projection."""
    presentation_start, presentation_end = block_range(body, PSTART, PEND)
    catalog_start, catalog_end = block_range(body, START, END)
    if not (presentation_end <= catalog_start or catalog_end <= presentation_start):
        raise ValueError("overlapping projection blocks")


def replace_block(body, start, end, replacement):
    a, finish = block_range(body, start, end)
    return body[:a] + replacement + body[finish:]


def presentation(data, locale, root):
    guides = data["guides"]
    counts = hub_metrics(data)
    labels = LABELS[locale]
    key = locale.lower()
    prefix = "" if locale == "en" else "../../"
    assets = "docs/assets/learning-hub"
    card = f"{assets}/learning-hub-card-{key}.svg"
    confined(root, card)
    alt = "Learning Hub: " + ", ".join(f"{n} {label}" for n, label in zip(counts, labels[:4]))
    badges = []
    for guide in guides:
        adapter = guide["adapter"]
        badge = f"{assets}/study-{adapter}-{key}.svg"
        confined(root, badge)
        dest = registry_readme_url(guide, locale)
        badges.append(f"[![{labels[4]} {BADGE_NAMES[adapter]}]({prefix}{badge})]({dest})")
    return "\n".join((PSTART, f"![{alt}]({prefix}{card})", "", " ".join(badges), PEND))


def plan(root=ROOT):
    root = root.resolve()
    data = load(confined(root, "catalog/technologies.json"))
    schema = load(confined(root, "schemas/technology-catalog.schema.json"))
    if check_catalog(data, schema):
        raise ValueError("invalid catalog")
    outputs = {}
    for locale, relative in READMES.items():
        path = confined(root, relative)
        original = path.read_bytes()
        body = original.decode("utf-8")
        validate_layout(body)
        updated = replace_block(body, PSTART, PEND, presentation(data, locale, root))
        updated = replace_block(updated, START, END, render_block(data, locale))
        outputs[path] = (original, updated.encode("utf-8"))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="update only marked README blocks")
    args = parser.parse_args()
    try:
        outputs = plan()
        changes = [path for path, (old, new) in outputs.items() if old != new]
        if changes and not args.write:
            print("README projections differ; run python scripts/generate_readmes.py --write")
            return 1
        if args.write:
            for path in changes:
                path.write_bytes(outputs[path][1])
        print("README projections: PASS")
        return 0
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError):
        print("README projection failed (details withheld)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
