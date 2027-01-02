"""Offline registry validation; not a remote content consumer."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
READMES = {"en": "README.md", "pt-BR": "docs/localized/README.pt-BR.md", "es": "docs/localized/README.es.md"}
START = "<!-- technology-catalog:start -->"
END = "<!-- technology-catalog:end -->"
KEYS = {"$schema", "title", "type", "properties", "required", "additionalProperties",
        "items", "minItems", "minLength", "minimum", "pattern", "const", "enum", "oneOf"}
# Adapters whose guides publish a reference catalog: guide ID and display name.
REFERENCE_ADAPTERS = {"http-api": ("http-api-study-guide", "HTTP & API"),
                      "fastapi": ("fastapi-study-guide", "FastAPI"),
                      "software-testing": ("software-testing-study-guide", "Software Testing"),
                      "docker": ("docker-study-guide", "Docker"),
                      "backend-capstone": ("backend-capstone-study-guide", "Backend Capstone"),
                      "application-security": ("application-security-study-guide", "Application Security")}
TYPES = {"object": dict, "array": list, "string": str, "integer": int}


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def reject_number(_value):
    raise ValueError("unsupported JSON numeric token")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs,
                      parse_constant=reject_number, parse_float=reject_number)


def equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(equal(a[k], b[k]) for k in a)
    return a == b


def structural(value, rule, path="$"):
    """Validate only the explicitly supported subset of schema keywords."""
    if set(rule) - KEYS:
        raise ValueError("unsupported schema keyword")
    if "type" in rule and type(value) is not TYPES[rule["type"]]:
        return [f"{path}: unexpected type"]
    errors = []
    if "const" in rule and not equal(value, rule["const"]):
        errors.append(f"{path}: unexpected constant")
    if "enum" in rule and not any(equal(value, item) for item in rule["enum"]):
        errors.append(f"{path}: unsupported value")
    if "oneOf" in rule and sum(not structural(value, alt, path) for alt in rule["oneOf"]) != 1:
        errors.append(f"{path}: unsupported or ambiguous lock")
    if isinstance(value, dict):
        props = rule.get("properties", {})
        if set(rule.get("required", [])) - value.keys():
            errors.append(f"{path}: required field missing")
        if rule.get("additionalProperties") is False and set(value) - set(props):
            errors.append(f"{path}: unexpected field")
        for key in sorted(props.keys() & value.keys()):
            errors.extend(structural(value[key], props[key], f"{path}.{key}"))
    if isinstance(value, list):
        if len(value) < rule.get("minItems", 0):
            errors.append(f"{path}: too few items")
        if "items" in rule:
            for i, item in enumerate(value):
                errors.extend(structural(item, rule["items"], f"{path}[{i}]"))
    if isinstance(value, str):
        if len(value) < rule.get("minLength", 0):
            errors.append(f"{path}: empty string")
        if "pattern" in rule and re.fullmatch(rule["pattern"], value) is None:
            errors.append(f"{path}: invalid format")
    if type(value) is int and "minimum" in rule and value < rule["minimum"]:
        errors.append(f"{path}: value below minimum")
    return errors


def safe_path(value):
    return all(part not in ("", ".", "..") for part in value.split("/"))


def registry_readme_url(guide, locale):
    """Navigation follows the protected branch of every guide; the release tag is shown beside it."""
    return f"https://github.com/{guide['repository']}/blob/{guide['navigation']['branch']}/{guide['navigation']['readme'][locale]}"


def render_block(data, locale):
    lines = [START]
    for g in data["guides"]:
        url = "https://github.com/" + g["repository"]
        tag = g["release"]["tag"]
        lines.append(f"- [{g['title']}]({registry_readme_url(g, locale)}) · "
                     f"[{tag}]({url}/releases/tag/{tag}) — {g['description'][locale]}")
    return "\n".join(lines + [END])


def check_catalog(data, schema):
    errors = structural(data, schema)
    if errors:
        return errors
    ids = [g["guide_id"] for g in data["guides"]]
    if len(ids) != len(set(ids)):
        errors.append("guide IDs must be unique")
    if len({g["repository"] for g in data["guides"]}) != len(ids):
        errors.append("repositories must be unique")
    for g in data["guides"]:
        gid = g["guide_id"]
        lock, inv, doc = g["consumer_lock"], g["inventory"], g["documentation"]
        if g["repository"] != "RamonRDR/" + gid:
            errors.append("repository identity mismatch")
        if g["content"]["manifest"] != "curriculum/manifest.json" or g["navigation"]["readme"] != READMES:
            errors.append("manifest or navigation mismatch")
        paths = [doc["reference_validator"], *doc["handoff"].values(), *doc["integration_contract"].values()]
        if not all(safe_path(p) for p in paths):
            errors.append("unsafe source path")
        if any(len(set(doc[k].values())) != len(READMES) for k in ("handoff", "integration_contract")):
            errors.append("duplicate localized documentation path")
        if inv["entries"] != sum(inv["kinds"].values()) or inv["modules"] > inv["entries"]:
            errors.append("inventory mismatch")
        if any(not value.strip() or any(c in value for c in "\r\n[]<>") for value in
               [g["title"], *g["description"].values()]):
            errors.append("invalid display text")
        reference = {"reference_entries", "reference_categories"}
        if g["adapter"] not in REFERENCE_ADAPTERS and reference & inv.keys():
            errors.append("reference inventory belongs to the adapters with a reference catalog")
        if g["adapter"] == "python":
            if gid != "python-study-guide" or "lock_version" not in lock or {"guideId", "guide_id"} & lock.keys() or inv["exercise_kind"] != "coding-exercise" or {"commands", "command_categories", "operations", "operation_categories"} & inv.keys():
                errors.append("Python adapter mismatch")
        elif g["adapter"] == "git":
            if gid != "git-study-guide" or lock.get("guide_id") != gid or inv["exercise_kind"] != "challenge" or not {"commands", "command_categories"} <= inv.keys() or {"operations", "operation_categories"} & inv.keys():
                errors.append("Git adapter mismatch")
            elif not 0 < inv["command_categories"] <= inv["commands"]:
                errors.append("command inventory mismatch")
        elif g["adapter"] == "sql":
            if (gid != "sql-study-guide" or lock.get("guideId") != gid or inv["exercise_kind"] != "query-exercise"
                    or not {"operations", "operation_categories"} <= inv.keys() or {"commands", "command_categories"} & inv.keys()):
                errors.append("SQL adapter mismatch")
            elif not 0 < inv["operation_categories"] <= inv["operations"] or inv["kinds"].get("reference") != inv["operation_categories"]:
                errors.append("operation inventory mismatch")
            elif (g["content"]["tree"] != lock["tree"]
                  or g["content"]["manifest_blob"] != lock["blobs"][g["content"]["manifest"]]):
                errors.append("SQL lock and content snapshot mismatch")
        elif g["adapter"] == "terminal":
            if (gid != "terminal-cli-study-guide" or lock.get("guideId") != gid or inv["exercise_kind"] != "challenge"
                    or not {"commands", "command_categories"} <= inv.keys() or {"operations", "operation_categories"} & inv.keys()):
                errors.append("Terminal adapter mismatch")
            elif not 0 < inv["command_categories"] <= inv["commands"] or inv["kinds"].get("reference") != inv["command_categories"]:
                errors.append("command inventory mismatch")
            elif (g["content"]["tree"] != lock["tree"]
                  or g["content"]["manifest_blob"] != lock["blobs"][g["content"]["manifest"]]):
                errors.append("Terminal lock and content snapshot mismatch")
        elif g["adapter"] in REFERENCE_ADAPTERS:
            expected_id, label = REFERENCE_ADAPTERS[g["adapter"]]
            if (gid != expected_id or lock.get("guideId") != gid
                    or inv["exercise_kind"] != "challenge" or not reference <= inv.keys()
                    or {"commands", "command_categories", "operations", "operation_categories"} & inv.keys()):
                errors.append(f"{label} adapter mismatch")
            elif (not 0 < inv["reference_categories"] <= inv["reference_entries"]
                  or inv["kinds"].get("reference") != inv["reference_categories"]):
                errors.append(f"{label} reference inventory mismatch")
            elif (g["content"]["tree"] != lock["tree"]
                  or g["content"]["manifest_blob"] != lock["blobs"][g["content"]["manifest"]]):
                errors.append(f"{label} lock and content snapshot mismatch")
    return errors


def validate(root=ROOT):
    try:
        data = load(root / "catalog/technologies.json")
        schema = load(root / "schemas/technology-catalog.schema.json")
        errors = check_catalog(data, schema)
        if errors:
            return errors
        for locale, path in READMES.items():
            body = (root / path).read_text(encoding="utf-8")
            if body.count(START) != 1 or body.count(END) != 1 or body.find(START) >= body.find(END):
                errors.append(f"{path}: missing or duplicate catalog markers")
            elif body[body.index(START):body.index(END) + len(END)] != render_block(data, locale):
                errors.append(f"{path}: catalog projection differs")
        return errors
    except (OSError, UnicodeError, ValueError, KeyError, TypeError, AttributeError, re.error):
        return ["Catalog metadata or schema could not be validated (details withheld)"]


if __name__ == "__main__":
    problems = validate()
    if problems:
        print("\n".join(problems))
        sys.exit(1)
    print("Technology catalog: PASS (strict JSON, schema subset, identities, locks, inventory, localized README projection)")
