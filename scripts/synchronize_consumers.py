"""Offline, explicit one-consumer projection from a pinned registry snapshot."""
import argparse
import hashlib
import html
import os
import posixpath
import re
import sys
from xml.etree import ElementTree as ET
from pathlib import Path

if __package__:
    from .catalog import ROOT, READMES, check_catalog, load
    from .generate_readmes import block_range, confined
    from .validate_branding import inspect_svg
else:
    from catalog import ROOT, READMES, check_catalog, load
    from generate_readmes import block_range, confined
    from validate_branding import inspect_svg

SOURCE_REPO = "RamonRDR/learning-hub"
LOCK = "catalog/synchronization-lock.json"
ASSETS = "docs/assets/learning-hub"
TARGETS = ("python-study-guide", "git-study-guide", "sql-study-guide", "terminal-cli-study-guide",
           "http-api-study-guide", "fastapi-study-guide", "software-testing-study-guide", "docker-study-guide",
           "backend-capstone-study-guide", "application-security-study-guide", "RamonRDR")
PROFILE_READMES = {"en": "README.md", "pt-BR": "docs/README.pt-BR.md",
                   "es": "docs/README.es.md"}
RELATED = {"python-study-guide": "docs/specs/learning-hub-foundation",
           "git-study-guide": "docs/specs/project-foundation",
           "sql-study-guide": "docs/specs/learning-hub-foundation",
           "terminal-cli-study-guide": "docs/specs/learning-hub-foundation",
           "http-api-study-guide": "docs/specs/learning-hub-foundation",
           "fastapi-study-guide": "docs/specs/learning-hub-foundation",
           "software-testing-study-guide": "docs/specs/project-foundation",
           "docker-study-guide": "docs/specs/project-foundation",
           "backend-capstone-study-guide": "docs/specs/project-foundation",
           "application-security-study-guide": "docs/specs/project-foundation"}
START, END = "<!-- learning-hub:start -->", "<!-- learning-hub:end -->"
LABELS = {
    "en": ("Study. Understand. Practice.", "Explore Learning Hub", "Study",
           "Current guide", "Related learning topics: ", " and "),
    "pt-BR": ("Estude. Entenda. Pratique.", "Explore o Learning Hub", "Estude",
              "Guia atual", "Temas de estudo relacionados: ", " e "),
    "es": ("Estudia. Comprende. Practica.", "Explora Learning Hub", "Estudia",
           "Guía actual", "Temas de estudio relacionados: ", " y "),
}
# Slogan published before LH-05 (ADR 0006); accepted only as an input to rewrite.
PREVIOUS_SLOGANS = {"en": "Explore. Learn. Build.", "pt-BR": "Explore. Aprenda. Construa.",
                    "es": "Explora. Aprende. Construye."}
NAMES = {"python": "Python", "git": "Git", "sql": "SQL", "terminal": "Terminal", "http-api": "HTTP & API",
         "fastapi": "FastAPI", "software-testing": "Software Testing", "docker": "Docker",
         "backend-capstone": "Backend Capstone", "application-security": "Application Security"}
# Reviewed adapter inventory in publication order; additions require adapter review.
ADAPTERS = ["python", "git", "sql", "terminal", "http-api", "fastapi", "software-testing",
            "docker", "backend-capstone", "application-security"]
# Guides whose README, before their integration, has the current projection without the related-topics link.
UNLINKED_INITIAL = ("http-api-study-guide", "fastapi-study-guide")
# Current-guide label authored in the Terminal v1.0.0 README; accepted only as an input.
TERMINAL_INITIAL_NAME = "Terminal & CLI"
# Link authored in the Software Testing v1.0.0 README; accepted only as an input.
TESTING_INITIAL_LINKS = {"en": "What the other guides already teach about testing",
                         "pt-BR": "O que os outros guias já ensinam sobre testes",
                         "es": "Lo que ya enseñan las otras guías sobre pruebas"}
# Guides released together after the first seven. Their v1.0.0 READMEs list those seven and
# themselves, and link to the overlap map; that form is accepted only as an input.
OVERLAP_INITIAL = ("docker-study-guide", "backend-capstone-study-guide", "application-security-study-guide")
OVERLAP_INITIAL_LINKS = {"en": "What the other guides already teach",
                         "pt-BR": "O que os outros guias já ensinam",
                         "es": "Lo que ya enseñan las otras guías"}
SHA = re.compile(r"[0-9a-f]{40}")


def blob_id(data):
    """Git blob identity; not an authenticity or signature assertion."""
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def verify_source(root=ROOT):
    root = root.resolve()
    lock = load(confined(root, LOCK))
    if (type(lock) is not dict
            or set(lock) != {"version", "source_repository", "source_commit", "catalog_blob", "assets"}
            or lock["version"] != "1.0.0" or lock["source_repository"] != SOURCE_REPO
            or not isinstance(lock["source_commit"], str) or not SHA.fullmatch(lock["source_commit"])):
        raise ValueError("invalid synchronization lock")
    catalog_path = confined(root, "catalog/technologies.json")
    if blob_id(catalog_path.read_bytes()) != lock["catalog_blob"]:
        raise ValueError("catalog snapshot drift")
    data = load(catalog_path)
    if check_catalog(data, load(confined(root, "schemas/technology-catalog.schema.json"))):
        raise ValueError("invalid catalog")
    if [g["adapter"] for g in data["guides"]] != ADAPTERS:
        raise ValueError("unsupported publication order or adapter inventory")
    names = {f"{prefix}-{locale.lower()}.svg" for locale in READMES
             for prefix in ("badge", *(f"study-{g['adapter']}" for g in data["guides"]))}
    if type(lock["assets"]) is not dict or set(lock["assets"]) != names:
        raise ValueError("asset lock inventory mismatch")
    assets = {}
    for name in sorted(names):
        raw = confined(root, f"{ASSETS}/{name}").read_bytes()
        if blob_id(raw) != lock["assets"][name]:
            raise ValueError("asset snapshot drift")
        inspect_svg(raw.decode("utf-8"), (207, 34), study_badge=name.startswith("study-"))
        assets[name] = raw
    return data, lock, assets


def target_path(root, relative, allow_missing=False):
    """Only fixed adapter paths; reject symlinks, hard links and missing parents."""
    p = root / relative
    if not p.resolve().is_relative_to(root) or any(
            x.is_symlink() for x in (p, *p.parents) if x.is_relative_to(root)):
        raise ValueError("unsafe target path")
    if not p.parent.is_dir():
        raise ValueError("missing target directory")
    if p.exists():
        if not p.is_file() or p.stat().st_nlink != 1:
            raise ValueError("unsafe target file")
    elif not allow_missing:
        raise ValueError("missing target file")
    return p


def local_ref(readme, path):
    return posixpath.relpath(path, posixpath.dirname(readme) or ".")


def image_link(href, src, alt, title=None):
    a = f' title="{html.escape(title, quote=True)}"' if title else ""
    return (f'<a href="{html.escape(href, quote=True)}"{a}>'
            f'<img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" '
            'width="207" height="34" /></a>')


def guide_url(guide, locale):
    return f"https://github.com/{guide['repository']}/blob/{guide['navigation']['branch']}/{guide['navigation']['readme'][locale]}"


def hub_badge(readme, asset_dir, locale):
    url = f"https://github.com/{SOURCE_REPO}/blob/main/{READMES[locale]}"
    src = local_ref(readme, f"{asset_dir}/badge-{locale.lower()}.svg")
    return '<p align="center">' + image_link(url, src, LABELS[locale][1]) + "</p>"


def related_path(target, locale):
    suffix = "" if locale == "en" else "." + locale
    return f"{RELATED[target]}/related-guides{suffix}.md"


def join_names(names, comma, join):
    return names[0] if len(names) == 1 else comma.join(names[:-1]) + join + names[-1]


def published(data, count):
    """Catalog view of the first `count` guides in publication order.

    Consumer blocks integrated before a later guide was published list only these.
    """
    view = dict(data)
    view["guides"] = data["guides"][:count]
    return view


def guide_block(data, target, readme, locale, legacy=False, sql_initial=False,
                terminal_initial=False, slogan=None, related_link=True,
                escape_topics=True):
    """Project one consumer block.

    legacy: Python/Git blocks before the institutional badge (D2 inputs).
    sql_initial: the block authored in the SQL v1.0.0 README (no related-topics link,
    docs-rooted localized asset paths); accepted only as an input to rewrite.
    terminal_initial: the block authored in the Terminal v1.0.0 README: as sql_initial,
    plus a docs-rooted localized own link and the "Terminal & CLI" current-guide label;
    accepted only as an input to rewrite.
    related_link: False only for the blocks published by the HTTP & API and FastAPI
    guides before this integration; accepted only as an input to rewrite.
    escape_topics: False only for the topic names with a bare ampersand that the synchronizer
    projected for the first five guides; accepted only as an input to rewrite.
    slogan: override the current slogan, used only to recognize published inputs.
    """
    authored = sql_initial or terminal_initial
    label, _, study, current, related, join = LABELS[locale]
    slogan = label if slogan is None else slogan
    guides = data["guides"]
    own = next(g for g in guides if g["guide_id"] == target)
    own_name = NAMES[own["adapter"]]
    current_name = TERMINAL_INITIAL_NAME if terminal_initial else own_name
    # Only Git's legacy projection places the current guide first.
    ordered = list(reversed(guides)) if legacy and target == "git-study-guide" else guides
    lines = [START, '<p align="center"><strong>Ramon Rodriguez Learning Hub</strong>'
             f'<br/><sub>{slogan}</sub></p>']
    long_prefix = "../../" if locale != "en" and (target == "git-study-guide" or authored) else ""
    if not legacy:
        badge = hub_badge(readme, ASSETS, locale)
        if authored and long_prefix:
            badge = badge.replace(f'src="{local_ref(readme, ASSETS)}/', f'src="{long_prefix}{ASSETS}/')
        lines.append(badge)
    lines.append('<p align="center">')
    for g in ordered:
        adapter = g["adapter"]
        is_own = g["guide_id"] == target
        name = NAMES[adapter]
        alt = f"{study} {name}"
        title = None
        if is_own and (not legacy or target == "python-study-guide"):
            title = current
            alt += f" ({current})"
        href = posixpath.basename(readme) if is_own else guide_url(g, locale)
        if is_own and terminal_initial and long_prefix:
            href = long_prefix + readme
        # Keep the existing Git localized asset-path spelling, equivalent to ../assets.
        asset = f"{ASSETS}/study-{adapter}-{locale.lower()}.svg"
        src = long_prefix + asset if long_prefix else local_ref(readme, asset)
        lines.append("  " + image_link(href, src, alt, title))
    lines.append(f"  <br/><sub>{current}: {html.escape(current_name)}</sub>")
    lines.append("</p>")
    # Preserve the independently authored related-topics link and its existing label:
    # the current guide first, then the others in publication order.
    topic_order = [own_name, *(NAMES[g["adapter"]] for g in guides if g is not own)]
    if not authored and related_link:
        topics = join_names(topic_order, ", ", join)
        if escape_topics:
            topics = html.escape(topics)
        lines.append(f'<p align="center"><a href="{local_ref(readme, related_path(target, locale))}">'
                     f'{related}{topics}</a></p>')
    lines.append(END)
    return "\n".join(lines)


def testing_initial_block(data, readme, locale, slogan=None):
    """The block authored in the Software Testing v1.0.0 README; accepted only as an input to rewrite.

    It is the current projection with the institutional badge on its own line and a
    link to the overlap map in place of the related-topics link.
    """
    target = "software-testing-study-guide"
    block = guide_block(data, target, readme, locale, slogan=slogan, related_link=False)
    badge = hub_badge(readme, ASSETS, locale)
    image = badge.removeprefix('<p align="center">').removesuffix("</p>")
    overlap = local_ref(readme, related_path(target, locale).replace("related-guides", "overlap-map"))
    link = f'<a href="{overlap}">{TESTING_INITIAL_LINKS[locale]}</a>'
    block = block.replace(badge, f'<p align="center">\n  {image}\n</p>', 1)
    return block.removesuffix(END) + f'<p align="center">\n  {link}\n</p>\n{END}'


def overlap_initial_block(data, target, readme, locale, slogan=None):
    """The block authored in the v1.0.0 README of the OVERLAP_INITIAL guides; accepted only as an input to rewrite."""
    view = dict(data)
    first = data["guides"][:ADAPTERS.index("software-testing") + 1]
    view["guides"] = first + [g for g in data["guides"] if g["guide_id"] == target]
    block = guide_block(view, target, readme, locale, slogan=slogan, related_link=False)
    overlap = local_ref(readme, related_path(target, locale).replace("related-guides", "overlap-map"))
    link = f'<p align="center"><a href="{overlap}">{OVERLAP_INITIAL_LINKS[locale]}</a></p>'
    return block.removesuffix(END) + link + "\n" + END


def profile_block(body, data, readme, locale):
    """Preserve the authored profile badges and table verbatim; verify catalog links/order/tags.

    The badges are one paragraph above a table with one row per guide.
    """
    slogan = f'<p align="center"><strong>{LABELS[locale][0]}</strong></p>'
    previous = f'<p align="center"><strong>{PREVIOUS_SLOGANS[locale]}</strong></p>'
    badge = hub_badge(readme, "assets/learning-hub", locale)
    # The previously published heading is accepted once and rewritten to the current one.
    if body.count(previous) == 1 and body.count(slogan) == 0:
        body = body.replace(previous, slogan, 1)
    if body.count(slogan) != 1 or body.count(badge) > 1:
        raise ValueError("unexpected profile heading or duplicate badge")
    # Only the supported original or already-generated badge line is accepted.
    if body.count(badge) == 1:
        if slogan + "\n" + badge not in body:
            raise ValueError("unexpected profile badge position")
        original = body.replace(slogan + "\n" + badge, slogan, 1)
    else:
        original = body
    if re.search(r'badge-(?:en|pt-br|es)\.svg|github\.com/RamonRDR/learning-hub(?:/|")', original):
        raise ValueError("unexpected registry link in profile block")
    if original.count("<table") != 1 or original.count("</table>") != 1:
        raise ValueError("unexpected profile table")
    if original.count("<tbody>") != 1 or original.count("</tbody>") != 1:
        raise ValueError("profile adapter requires editorial review")
    above = original.split("<table", 1)[0]
    table = original.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    if table.count("<tr>") != len(data["guides"]) or above.count("/study-") != len(data["guides"]):
        raise ValueError("profile adapter requires editorial review")
    positions, badges = [], []
    for g in data["guides"]:
        dest = guide_url(g, locale)
        name = html.escape(g["title"].removesuffix(" Study Guide"))
        heading = f'<tr><td><a href="{dest}"><strong>{name}</strong></a>'
        source = local_ref(readme, f"assets/learning-hub/study-{g['adapter']}-{locale.lower()}.svg")
        link = image_link(dest, source, f"{LABELS[locale][2]} {NAMES[g['adapter']]}")
        release = f'https://github.com/{g["repository"]}/releases/tag/{g["release"]["tag"]}'
        if table.count(heading) != 1 or above.count(link) != 1 or table.count(f'href="{release}"') != 1:
            raise ValueError("profile catalog mismatch; requires editorial review")
        positions.append(table.index(heading))
        badges.append(above.index(link))
    if positions != sorted(positions) or badges != sorted(badges):
        raise ValueError("profile publication order mismatch")
    return original.replace(slogan, slogan + "\n" + badge, 1)


def plan(target, target_root, source_root=ROOT):
    if target not in TARGETS:
        raise ValueError("unsupported target")
    # Resolve explicitly supplied checkout roots. The registry must never be a target.
    source_root = source_root.resolve()
    root = target_root.resolve()
    if (not root.is_dir() or root == source_root or root.is_relative_to(source_root)
            or source_root.is_relative_to(root)):
        raise ValueError("target must be a separate existing checkout")
    data, _, assets = verify_source(source_root)
    profile = target == "RamonRDR"
    readmes = PROFILE_READMES if profile else next(
        g["navigation"]["readme"] for g in data["guides"] if g["guide_id"] == target)
    asset_dir = "assets/learning-hub" if profile else ASSETS
    outputs = {}
    # Existing badge copies must agree with the pinned source. Institutional badges and
    # badges of guides published after the consumer may be new; divergent existing
    # artwork requires review.
    for name, raw in assets.items():
        institutional = name.startswith("badge-")
        path = target_path(root, f"{asset_dir}/{name}", allow_missing=True)
        old = path.read_bytes() if path.exists() else None
        if old is not None and old != raw:
            raise ValueError("consumer asset differs from pinned source")
        if institutional or old is None:
            outputs[path] = (old, raw)
    for locale, readme in readmes.items():
        path = target_path(root, readme)
        old = path.read_bytes()
        body = old.decode("utf-8")
        start, finish = block_range(body, START, END)
        block = body[start:finish]
        if profile:
            projected = profile_block(block, data, readme, locale)
        else:
            target_path(root, related_path(target, locale))
            projected = guide_block(data, target, readme, locale)
            known = {projected}
            own = ADAPTERS.index(next(g["adapter"] for g in data["guides"] if g["guide_id"] == target))
            for slogan in (LABELS[locale][0], PREVIOUS_SLOGANS[locale]):
                # Blocks integrated while fewer guides were published, from the
                # consumer's own publication onwards (the full count is the projection).
                for count in range(max(own + 1, 2), len(ADAPTERS) + 1):
                    view = published(data, count)
                    known.add(guide_block(view, target, readme, locale, slogan=slogan))
                    if count == ADAPTERS.index("http-api") + 1:
                        known.add(guide_block(view, target, readme, locale, slogan=slogan,
                                              escape_topics=False))
                    if count == 2:
                        known.add(guide_block(view, target, readme, locale, legacy=True,
                                              slogan=slogan))
                if target == "sql-study-guide":
                    known.add(guide_block(published(data, 3), target, readme, locale,
                                          sql_initial=True, slogan=slogan))
                if target == "terminal-cli-study-guide":
                    known.add(guide_block(published(data, 4), target, readme, locale, terminal_initial=True,
                                          slogan=slogan))
                if target in UNLINKED_INITIAL:
                    known.add(guide_block(published(data, own + 1), target, readme, locale,
                                          slogan=slogan, related_link=False))
                if target == "software-testing-study-guide":
                    known.add(testing_initial_block(published(data, own + 1), readme, locale, slogan=slogan))
                if target in OVERLAP_INITIAL:
                    known.add(overlap_initial_block(data, target, readme, locale, slogan=slogan))
            if block not in known:
                raise ValueError("unrecognized guide block; review before rewriting")
        outputs[path] = (old, (body[:start] + projected + body[finish:]).encode("utf-8"))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS)
    parser.add_argument("--root", type=Path, help="separate trusted consumer checkout")
    parser.add_argument("--write", action="store_true", help="write only planned consumer paths")
    args = parser.parse_args()
    if bool(args.target) != bool(args.root) or (args.write and not args.target):
        parser.error("--target and --root are required together; --write requires both")
    try:
        if not args.target:
            _, lock, assets = verify_source()
            print(f"Synchronization source: PASS ({len(assets)} locked assets; {lock['source_commit']})")
            return 0
        outputs = plan(args.target, args.root)
        changes = [p for p, (old, new) in outputs.items() if old != new]
        for path in changes:
            print(f"Projection differs: {path.relative_to(args.root.resolve()).as_posix()}")
        if changes and not args.write:
            return 1
        if args.write:
            for path in changes:
                path.write_bytes(outputs[path][1])
        print("Consumer projections: PASS")
        return 0
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError,
            StopIteration, re.error, ET.ParseError):
        print("Synchronization failed (details withheld; inspect source/target compatibility)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
