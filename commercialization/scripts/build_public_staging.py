#!/usr/bin/env python3
"""Build an allowlisted public staging tree without reading user-home Git state."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import stat
from pathlib import Path

ROOT_FILES = {
    ".gitignore",
    "CITATION.cff",
    "CONTRIBUTING.md",
    "LICENSE",
    "NOTICE",
    "README.md",
    "SECURITY.md",
    "suite-manifest.v1.json",
}
ROOT_DIRS = {
    "academic-research-suite",
    "public-patent-suite",
    "conformance",
    "docs",
    "casebook",
    "commercialization",
    "channels",
    "marketing",
}
EXCLUDED_PARTS = {
    ".git",
    ".cache",
    ".venv",
    "__pycache__",
    "channel-packages",
    "release-assets",
}
EXCLUDED_SUFFIXES = {".tif", ".tiff", ".pyc", ".p12", ".pfx", ".pem", ".key"}
EXCLUDED_FILENAMES = {
    ".DS_Store",
    "credentials.json",
    "round2_run_receipt.json",
    "round3_run_receipt.json",
}


def allowed(path: Path, root: Path) -> bool:
    rel = path.relative_to(root)
    if any(part in EXCLUDED_PARTS for part in rel.parts):
        return False
    if path.name in EXCLUDED_FILENAMES or path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    if path.is_symlink():
        raise ValueError(f"symlink rejected: {rel}")
    return True


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    args = parser.parse_args()
    source = args.source.resolve()
    target = args.target.resolve()
    if target.exists():
        raise SystemExit("target already exists; refuse to overwrite")
    if source == target or source in target.parents:
        raise SystemExit("unsafe target")
    target.mkdir(parents=True)

    for name in sorted(ROOT_FILES):
        src = source / name
        if src.exists():
            shutil.copy2(src, target / name)
    for dirname in sorted(ROOT_DIRS):
        src_dir = source / dirname
        if not src_dir.exists():
            continue
        for src in sorted(src_dir.rglob("*")):
            if not allowed(src, source) or not src.is_file():
                continue
            rel = src.relative_to(source)
            dst = target / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    files = sorted(path for path in target.rglob("*") if path.is_file())
    skill_files = [path for path in files if path.name == "SKILL.md"]
    openai_files = [path for path in files if path.name == "openai.yaml" and path.parent.name == "agents"]
    if len(skill_files) != 21 or len(openai_files) != 21:
        raise SystemExit(f"expected 21 Skills/openai files, found {len(skill_files)}/{len(openai_files)}")
    for path in files:
        rel = path.relative_to(target)
        if path.stat().st_size >= 10 * 1024 * 1024:
            raise SystemExit(f"file too large: {rel}")
        if stat.S_ISLNK(path.lstat().st_mode):
            raise SystemExit(f"symlink escaped validation: {rel}")
    total = sum(path.stat().st_size for path in files)
    if total >= 25 * 1024 * 1024:
        raise SystemExit(f"tracked tree too large: {total}")

    manifest = {
        "schema_version": "public_staging_manifest/v1",
        "line_id": "ACADEMIC_SKILL",
        "product_id": "ACADEMIC-SKILL-001",
        "package_version": "1.1.0",
        "file_count": len(files),
        "skill_count": len(skill_files),
        "openai_yaml_count": len(openai_files),
        "total_size": total,
        "files": [
            {"path": path.relative_to(target).as_posix(), "size": path.stat().st_size, "sha256": digest(path)}
            for path in files
        ],
        "excluded": [
            "academic-patent-evidence",
            "academic-patent-evidence.zip",
            "dist",
            "large TIFF artifacts",
            "historical transient receipts",
            "credentials and signing keys",
        ],
        "external_actions": {"push": False, "publish": False, "upload": False, "billing": False},
    }
    manifest_path = target / "public-staging.manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: manifest[k] for k in ("file_count", "skill_count", "openai_yaml_count", "total_size")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
