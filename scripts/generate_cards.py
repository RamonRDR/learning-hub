"""Generate localized V1 cards offline; default is a read-only drift check."""
import argparse
import hashlib
import re
import sys
from xml.etree import ElementTree as ET

if __package__:
    from .catalog import ROOT, check_catalog, load
    from .generate_readmes import confined
    from .hub_metrics import hub_metrics
    from .validate_branding import inspect_svg, LABELS
else:
    from catalog import ROOT, check_catalog, load
    from generate_readmes import confined
    from hub_metrics import hub_metrics
    from validate_branding import inspect_svg, LABELS

TEMPLATES = "docs/assets/card-templates"
ASSETS = "docs/assets/learning-hub"
MARKERS = ("GUIDES", "MODULES", "ENTRIES", "LANGUAGES")
BASELINE = (2, 32, 256, 3)
# V1.7 baseline (ADR 0013): V1.6 with only the footer changed to the ten guide names in two
# centred lines, each after a dot in the guide's colour; the language line is gone.
# V1.6 (topic line extended to "Software Testing", ADR 0012) was 2637caf, 6a66d3b and b674d90.
# V1.5 (two centred lines, the six guide names and the languages, ADR 0011) was
# 39988d9, 0e8b48e and e274ab0.
# V1.4 (one line, up to "HTTP & API", ADR 0010) was b4af580, 5348317 and 5588452.
# V1.3 (guide slogan of ADR 0006) was e3c56f6, 416fa30 and 02b5816. V1.2 (footer
# topic line "Python / Git / SQL / Terminal", re-centred at x=320) was 77558ef,
# 7e9f9d7 and 9a537cd; V1.1 ("Python / Git / SQL") was fa54d05, ca005dc and
# d04052d; V1 was 42c74dd, eb53d45 and 01e0937.
BASELINE_BLOBS = {
    "en": "9ef60980aa5bb17a031bbde4521a850a547edb65",
    "pt-br": "d100b45f1a0816f60b08b8bf944df6210657218c",
    "es": "aaa934457a1680f9f35aec12918eaf6d1d189f0e",
}
# Scale from approved SVG; integer arithmetic avoids platform rounding.
SCALE = 1416016
DENOMINATOR = 100000000
MAX_WIDTH = 250  # pixels: 17 px right inset on each 284 px metric tile
DIGITS = "0123456789"
GLYPH_SHA256 = "f425202c96d1f6ec5110a2794034c512d83b1d794d5807aaee85a6c6c95a4c7a"


def validate_glyphs(glyphs):
    if type(glyphs) is not dict or set(glyphs) != set(DIGITS):
        raise ValueError("invalid digit inventory")
    for glyph in glyphs.values():
        if type(glyph) is not dict or set(glyph) != {"path", "advance", "bounds"}:
            raise ValueError("invalid digit record")
        path, advance, bounds = glyph["path"], glyph["advance"], glyph["bounds"]
        if type(path) is not str or not re.fullmatch(r"M[0-9 MCHVLZ-]+Z", path) or len(path) > 4096:
            raise ValueError("invalid digit path")
        if type(advance) is not int or not 0 < advance <= 2048:
            raise ValueError("invalid digit advance")
        if (type(bounds) is not list or len(bounds) != 4
                or any(type(v) is not int for v in bounds)):
            raise ValueError("invalid digit bounds")
        left, bottom, right, top = bounds
        if not (0 <= left < right <= advance and -32 <= bottom < top <= 1536):
            raise ValueError("digit outside approved vertical geometry")


def render_digits(value, glyphs):
    if type(value) is not int or not 0 <= value < 10**20:
        raise ValueError("metric out of range")
    position = 0
    paths = []
    for char in str(value):
        glyph = glyphs[char]
        right = position + glyph["bounds"][2]
        if right * SCALE > MAX_WIDTH * DENOMINATOR:
            raise ValueError("metric exceeds approved width")
        paths.append(f'<path d="{glyph["path"]}" transform="translate({position} 0)"/>')
        position += glyph["advance"]
    if position * SCALE > MAX_WIDTH * DENOMINATOR:
        raise ValueError("metric advance exceeds approved width")
    return "".join(paths)


def render_card(template, metrics, locale, glyphs):
    if len(metrics) != len(MARKERS):
        raise ValueError("metric count mismatch")
    replacements = {"TITLE": "Learning Hub. " + ", ".join(
        f"{v} {label}" for v, label in zip(metrics, LABELS[locale]))}
    replacements.update({marker: render_digits(value, glyphs)
                         for marker, value in zip(MARKERS, metrics)})
    for name in replacements:
        if template.count(f"@@{name}@@") != 1:
            raise ValueError("missing or duplicate template marker")
    for name, replacement in replacements.items():
        template = template.replace(f"@@{name}@@", replacement)
    if "@@" in template:
        raise ValueError("unknown template marker")
    if inspect_svg(template, (640, 400)) != replacements["TITLE"]:
        raise ValueError("accessible title mismatch")
    return template.encode("utf-8")


def blob_id(content):
    # Git blob identity, not a cryptographic authenticity claim.
    return hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()


def plan(root=ROOT):
    root = root.resolve()
    data = load(confined(root, "catalog/technologies.json"))
    schema = load(confined(root, "schemas/technology-catalog.schema.json"))
    if check_catalog(data, schema):
        raise ValueError("invalid catalog")
    glyph_file = confined(root, f"{TEMPLATES}/digit-outlines.json")
    if hashlib.sha256(glyph_file.read_bytes()).hexdigest() != GLYPH_SHA256:
        raise ValueError("digit outline provenance drift")
    glyphs = load(glyph_file)
    validate_glyphs(glyphs)
    metrics = hub_metrics(data)
    outputs = {}
    for locale, expected_blob in BASELINE_BLOBS.items():
        filename = f"learning-hub-card-{locale}.svg"
        template = confined(root, f"{TEMPLATES}/{filename}.in").read_bytes().decode("utf-8")
        # Reproduce approved V1 bytes before allowing any changed inventory.
        if blob_id(render_card(template, BASELINE, locale, glyphs)) != expected_blob:
            raise ValueError("approved V1 geometry or baseline glyph drift")
        path = confined(root, f"{ASSETS}/{filename}")
        outputs[path] = (path.read_bytes(), render_card(template, metrics, locale, glyphs))
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write only generated cards")
    args = parser.parse_args()
    try:
        outputs = plan()
        changes = [path for path, (old, new) in outputs.items() if old != new]
        if changes and not args.write:
            print("Card projections differ; run python scripts/generate_cards.py --write")
            return 1
        if args.write:
            for path in changes:
                path.write_bytes(outputs[path][1])
        print("Card projections: PASS (3 localized SVGs)")
        return 0
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError, ET.ParseError):
        print("Card projection failed (details withheld)")
        return 1


if __name__ == "__main__":
    sys.exit(main())
