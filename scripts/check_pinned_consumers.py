"""AC-27: prove the real synchronizer reproduces pinned integrated checkouts."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TARGETS = ("python-study-guide", "git-study-guide", "RamonRDR")
SHA = re.compile(r"[0-9a-f]{40}")


def expected_paths(target):
    if target not in TARGETS:
        raise ValueError("unsupported consumer")
    profile = target == "RamonRDR"
    docs = "docs" if profile else "docs/localized"
    assets = "assets/learning-hub" if profile else "docs/assets/learning-hub"
    return {"README.md", f"{docs}/README.pt-BR.md", f"{docs}/README.es.md",
            *(f"{assets}/badge-{locale}.svg" for locale in ("en", "pt-br", "es"))}


def snapshot(root):
    """Complete regular-file inventory (SHA-256 bytes and Git executable bit)."""
    result = {}
    for directory, dirs, files in os.walk(root, followlinks=False):
        parent = Path(directory)
        if parent == root and ".git" in dirs:
            dirs.remove(".git")
        for name in dirs + files:
            path = parent / name
            if path == root / ".git":
                continue
            if path.is_symlink():
                raise ValueError("unexpected symlink in pinned checkout")
        for name in files:
            path = parent / name
            if path == root / ".git":
                continue
            mode = path.stat().st_mode
            if not stat.S_ISREG(mode):
                raise ValueError("unexpected non-regular file")
            result[path.relative_to(root).as_posix()] = (
                hashlib.sha256(path.read_bytes()).hexdigest(), bool(mode & stat.S_IXUSR))
    return result


def changed(before, after):
    return {name for name in before.keys() | after.keys()
            if before.get(name) != after.get(name)}


def verify_checkout(root, revision):
    if not SHA.fullmatch(revision) or not (root / ".git").is_dir():
        raise ValueError("expected pinned Git checkout")
    head = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    if head != revision:
        raise ValueError("checkout HEAD mismatch")
    status = subprocess.check_output(
        ["git", "-C", str(root), "status", "--porcelain=v1", "--untracked-files=all"])
    if status:
        raise ValueError("checkout not clean")


def run_cli(target, root, expected, write=False, drift=None):
    args = [sys.executable, str(ROOT / "scripts/synchronize_consumers.py"),
            "--target", target, "--root", str(root)]
    if write:
        args.append("--write")
    proc = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != expected or proc.stderr:
        raise ValueError("unexpected synchronizer exit or stderr")
    lines = proc.stdout.splitlines()
    reported = {line.removeprefix("Projection differs: ") for line in lines
                if line.startswith("Projection differs: ")}
    expected_drift = set() if drift is None else drift
    if reported != expected_drift:
        raise ValueError("unexpected synchronizer drift inventory")
    terminal = ["Consumer projections: PASS"] if expected == 0 else []
    if sorted(lines) != sorted(
            [f"Projection differs: {p}" for p in expected_drift] + terminal):
        raise ValueError("unexpected synchronizer output")


def validate(target, current, current_sha, legacy, legacy_sha):
    roots = [ROOT.resolve(), current.resolve(), legacy.resolve()]
    if any(a == b or a.is_relative_to(b) or b.is_relative_to(a)
           for i, a in enumerate(roots) for b in roots[i + 1:]):
        raise ValueError("registry and consumer roots must be disjoint")
    _, current, legacy = roots
    verify_checkout(current, current_sha)
    verify_checkout(legacy, legacy_sha)
    scope = expected_paths(target)
    current_files, legacy_files = snapshot(current), snapshot(legacy)
    if changed(legacy_files, current_files) != scope:
        raise ValueError("pinned integration diff must be exactly six paths")
    run_cli(target, current, 0)
    run_cli(target, legacy, 1, drift=scope)
    if snapshot(current) != current_files or snapshot(legacy) != legacy_files:
        raise ValueError("read-only CLI changed a checkout")
    print("Pinned current check PASS; legacy check detected exactly six paths without writes.")
    with tempfile.TemporaryDirectory(prefix="ac27-") as temp:
        work = Path(temp) / "consumer"
        shutil.copytree(legacy, work,
                        ignore=lambda directory, names: {".git"} if Path(directory) == legacy else set())
        if snapshot(work) != legacy_files:
            raise ValueError("legacy copy mismatch")
        run_cli(target, work, 0, write=True, drift=scope)
        generated = snapshot(work)
        if changed(legacy_files, generated) != scope or generated != current_files:
            raise ValueError("regenerated tree differs from approved integrated tree")
        run_cli(target, work, 0)
        run_cli(target, work, 0, write=True)
        if snapshot(work) != generated:
            raise ValueError("second write not idempotent")
    if snapshot(current) != current_files or snapshot(legacy) != legacy_files:
        raise ValueError("original checkout changed")
    verify_checkout(current, current_sha)
    verify_checkout(legacy, legacy_sha)
    print(f"AC-27 PASS: {target}; current={current_sha}; legacy={legacy_sha}; "
          f"files={len(current_files)}; six scoped changes; full-tree equality; idempotent; originals unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--current-sha", required=True)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--legacy-sha", required=True)
    args = parser.parse_args()
    try:
        validate(args.target, args.current, args.current_sha, args.legacy, args.legacy_sha)
    except (ValueError, OSError, subprocess.SubprocessError):
        print("AC-27 FAIL: checkout, scope, CLI or full-tree verification failed.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
