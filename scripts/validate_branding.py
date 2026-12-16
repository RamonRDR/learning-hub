"""Validate V1 static institutional SVGs and catalog-derived titles offline."""
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

if __package__:
    from .catalog import load
    from .hub_metrics import hub_metrics
else:
    from catalog import load
    from hub_metrics import hub_metrics

ROOT = Path(__file__).resolve().parents[1]
ASSETS = "docs/assets/learning-hub"
NS = "{http://www.w3.org/2000/svg}"
TAGS = {"svg", "title", "g", "rect", "path", "circle", "ellipse"}
ATTRS = {"width", "height", "viewBox", "role", "aria-labelledby", "id", "transform",
         "stroke-linecap", "stroke-linejoin", "stroke-width", "fill", "stroke",
         "x", "y", "rx", "ry", "d", "cx", "cy", "r"}
DIMENSIONS = {"logo-mark.svg": (384, 384), "logo-mark-light.svg": (384, 384),
              "logo-mark-mono-dark.svg": (384, 384), "logo-mark-mono-light.svg": (384, 384),
              "logo.svg": (900, 240), "logo-vertical.svg": (420, 320),
              "banner.svg": (1280, 400), "banner-pt-br.svg": (1280, 400),
              "banner-es.svg": (1280, 400), "repository-preview.svg": (1280, 640)}
LABELS = {
    "en": ("Published guides", "Modules", "Curriculum entries", "Supported languages"),
    "pt-br": ("Guias publicados", "Módulos", "Entradas curriculares", "Idiomas disponíveis"),
    "es": ("Guías publicadas", "Módulos", "Entradas curriculares", "Idiomas disponibles"),
}
for locale in LABELS:
    DIMENSIONS[f"badge-{locale}.svg"] = (207, 34)
    DIMENSIONS[f"learning-hub-card-{locale}.svg"] = (640, 400)


def inspect_svg(raw, dimensions, *, study_badge=False):
    if re.search(r"<!DOCTYPE|<!ENTITY|<\?", raw, re.I):
        raise ValueError("unsafe XML")
    root = ET.fromstring(raw)
    w, h = dimensions
    if root.tag != NS + "svg" or root.get("width") != str(w) or root.get("height") != str(h) or root.get("viewBox") != f"0 0 {w} {h}":
        raise ValueError("wrong dimensions")
    for e in root.iter():
        allowed_tags = TAGS | ({"text"} if study_badge else set())
        allowed_attrs = ATTRS
        if study_badge and e.tag == NS + "text":
            allowed_attrs = ATTRS | {"text-anchor", "font-family", "font-size", "font-weight"}
        elif study_badge and e.tag == NS + "g":
            allowed_attrs = ATTRS | {"aria-label"}
        if e.tag not in {NS + t for t in allowed_tags} or set(e.attrib) - allowed_attrs:
            raise ValueError("unsupported SVG element or attribute")
        if any(re.search(r"url\s*\(|javascript:|https?://|data:", v, re.I) for v in e.attrib.values()):
            raise ValueError("external or active reference")
    title = root.find(NS + "title")
    if title is None or not title.text:
        raise ValueError("missing accessible title")
    return title.text


def validate(root=ROOT):
    errors = []
    try:
        catalog = load(root / "catalog/technologies.json")
        guides = catalog["guides"]
        metrics = hub_metrics(catalog)
        for name, dimensions in sorted(DIMENSIONS.items()):
            path = root / ASSETS / name
            if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
                raise ValueError("unsafe asset path")
            title = inspect_svg(path.read_text(encoding="utf-8"), dimensions)
            if name.startswith("learning-hub-card-"):
                locale = name.removeprefix("learning-hub-card-").removesuffix(".svg")
                expected = "Learning Hub. " + ", ".join(f"{v} {label}" for v, label in zip(metrics, LABELS[locale]))
                if title != expected:
                    errors.append(f"{name}: catalog snapshot title differs")
        for locale, readme in {"en": "README.md", "pt-br": "docs/localized/README.pt-BR.md", "es": "docs/localized/README.es.md"}.items():
            body = (root / readme).read_text(encoding="utf-8")
            prefix = "" if locale == "en" else "../../"
            for code, name, dest in (("en", "English", "README.md"), ("pt-br", "Português", "docs/localized/README.pt-BR.md"), ("es", "Español", "docs/localized/README.es.md")):
                link = f"[![{name}]({prefix}docs/assets/language-badges/language-{code}-v2.svg)]({prefix}{dest})"
                if link not in body:
                    errors.append(f"{readme}: localized badge link missing")
            centered, separator, _rest = body.partition("\n</div>\n")
            if not separator or not centered.startswith('<div align="center">\n\n<h1 align="center">Ramon Rodriguez Learning Hub</h1>') or '<h2 align="center">' not in centered:
                errors.append(f"{readme}: centered presentation missing")
            positions = []
            for guide in guides:
                badge = f"{prefix}{ASSETS}/study-{guide['adapter']}-{locale}.svg"
                target = f"https://github.com/{guide['repository']}/blob/main/{guide['navigation']['readme'][{'pt-br': 'pt-BR'}.get(locale, locale)]}"
                pattern = re.escape("](" + badge + ")](" + target + ")")
                match = re.search(pattern, centered)
                if not match:
                    errors.append(f"{readme}: guide badge missing from centered presentation")
                else:
                    positions.append(match.start())
            if positions != sorted(positions):
                errors.append(f"{readme}: guide badges differ from catalog order")
            if f"{ASSETS}/learning-hub-card-{locale}.svg" not in centered:
                errors.append(f"{readme}: centered hub card missing")
            if "![undefined]" in body:
                errors.append(f"{readme}: invalid image alt text")
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError):
        errors.append("branding asset validation failed")
    return errors


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("Institutional branding: PASS (16 static SVG assets, dimensions and catalog snapshot titles)")
