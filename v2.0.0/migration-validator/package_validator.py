#!/usr/bin/env python3
"""Hermetic validator for the extracted V2 migration-and-case-preview package."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


TEXT_SUFFIXES = {".md", ".json", ".csv"}
FOREIGN_PREFIXES = (
    "casebook/",
    "academic-research-suite/",
    "public-patent-suite/",
    "aggregate-v2/",
)
PATHLIKE_PARTS = ("path", "file", "artifact", "member")


def is_foreign_path(value: object) -> bool:
    return isinstance(value, str) and value.startswith(FOREIGN_PREFIXES)


def locator_is_valid(value: object) -> bool:
    return (
        isinstance(value, dict)
        and value.get("kind") == "source_repository_locator"
        and value.get("requirement") == "non_required"
        and value.get("bundle_status") == "not_bundled"
        and value.get("not_bundled") is True
        and isinstance(value.get("relative_path"), str)
        and bool(value["relative_path"])
    )


def external_release_locator_is_valid(value: object) -> bool:
    return (
        isinstance(value, dict)
        and value.get("kind") == "external_release_asset_locator"
        and value.get("requirement") == "non_required"
        and value.get("bundle_status") == "not_bundled"
        and value.get("not_bundled") is True
        and isinstance(value.get("channel"), str)
        and isinstance(value.get("archive"), str)
        and isinstance(value.get("archive_sha256"), str)
        and isinstance(value.get("member"), str)
        and isinstance(value.get("sha256"), str)
    )


def is_pathlike_key(key: str) -> bool:
    return any(part in key.lower() for part in PATHLIKE_PARTS)


def looks_like_path(value: object) -> bool:
    if not isinstance(value, str):
        return False
    suffixes = (".json", ".md", ".csv", ".png", ".pdf", ".docx", ".yaml", ".yml", ".txt")
    return "/" in value or value.endswith(suffixes)


def is_archive_member(value: str, current_member: str, members: set[str]) -> bool:
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts:
        return False
    return value in members or (Path(current_member).parent / relative).as_posix() in members


def validate_path_keys(value: object, member: str, members: set[str], path: Path) -> int:
    """Every path-like string must close over this archive or a typed locator."""
    if isinstance(value, dict):
        locator_count = 0
        for key, child in value.items():
            if key == "source_repository_locator":
                if not locator_is_valid(child):
                    raise ValueError(f"invalid source-repository locator: {path}")
                locator_count += 1
                continue
            if key == "source_repository_locators":
                if not isinstance(child, list) or not all(locator_is_valid(item) for item in child):
                    raise ValueError(f"invalid source-repository locator list: {path}")
                locator_count += len(child)
                continue
            if key == "external_release_asset_locator":
                if not external_release_locator_is_valid(child):
                    raise ValueError(f"invalid external-release locator: {path}")
                locator_count += 1
                continue
            if is_pathlike_key(key) and looks_like_path(child) and not is_archive_member(child, member, members):
                raise ValueError(f"unclosed path-like reference: {path} ({key})")
            locator_count += validate_path_keys(child, member, members, path)
        return locator_count
    elif isinstance(value, list):
        return sum(validate_path_keys(child, member, members, path) for child in value)
    return 0


def validate(root: Path) -> dict:
    root = root.resolve()
    if not (root / "README.md").is_file() or not (root / "package_validator.py").is_file():
        raise ValueError("run this validator from the extracted migration package root")
    files = [path for path in root.rglob("*") if path.is_file()]
    if len(files) >= 200:
        raise ValueError(f"package has too many files: {len(files)}")
    size = sum(path.stat().st_size for path in files)
    if size >= 10 * 1024 * 1024:
        raise ValueError(f"package is too large: {size}")
    if not (root / "tests" / "test_package_validator.py").is_file():
        raise ValueError("bundled package test is missing")
    members = {path.relative_to(root).as_posix() for path in files}
    locator_count = 0
    for path in files:
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        content = path.read_text(encoding="utf-8")
        if path.suffix.lower() == ".json":
            locator_count += validate_path_keys(json.loads(content), path.relative_to(root).as_posix(), members, path)
        elif any(prefix in content for prefix in FOREIGN_PREFIXES):
            raise ValueError(f"external repository path in package text: {path}")
    return {"status": "PASS", "file_count": len(files), "size": size, "locator_count": locator_count}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(args.root), sort_keys=True))
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}, sort_keys=True))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
