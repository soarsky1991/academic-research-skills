#!/usr/bin/env python3
"""Hermetic structural, portability, and privacy validation for the suite."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path


ALLOWED_FRONTMATTER = {"name", "description", "license", "allowed-tools", "metadata"}
FORBIDDEN_DIRS = {".git", "__pycache__", "node_modules", ".venv", ".pytest_cache", ".mypy_cache"}
TEXT_SUFFIXES = {".md", ".json", ".jsonl", ".yaml", ".yml", ".py", ".sh", ".csv", ".txt", ".toml"}
PATH_PATTERNS = [
    re.compile(r"/Users/[A-Za-z0-9._-]+/"),
    re.compile(r"/home/[A-Za-z0-9._-]+/"),
    re.compile(r"(?:^|[\s'\"`])~/(?:\.|[A-Za-z])"),
    re.compile(r"\$(?:HOME|CODEX_HOME)\b"),
    re.compile(r"[A-Za-z]:\\\\Users\\\\"),
]
SECRET_PATTERNS = [
    re.compile(r"sealed_token=", re.I),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    re.compile(r"(?i)(?:cookie|authorization)\s*:\s*(?:bearer\s+)?[A-Za-z0-9._~+/=-]{16,}"),
]


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, [f"{path}: missing YAML frontmatter"]
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, [f"{path}: unclosed YAML frontmatter"]
    data: dict[str, str] = {}
    for line in lines[1:end]:
        if not line or line[0].isspace():
            continue
        match = re.match(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$", line)
        if not match:
            errors.append(f"{path}: invalid top-level frontmatter line: {line}")
            continue
        key, value = match.groups()
        data[key] = value.strip().strip("'\"")
    unexpected = sorted(set(data) - ALLOWED_FRONTMATTER)
    if unexpected:
        errors.append(f"{path}: unsupported frontmatter keys: {', '.join(unexpected)}")
    return data, errors


def validate_openai_yaml(path: Path, skill_id: str) -> list[str]:
    if not path.is_file():
        return [f"{path}: missing agents/openai.yaml"]
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    values: dict[str, str] = {}
    for key in ("display_name", "short_description", "default_prompt"):
        match = re.search(rf"^\s*{key}:\s*([\"'])(.*?)\1\s*$", text, re.M)
        if not match:
            errors.append(f"{path}: {key} must be a quoted string")
        else:
            values[key] = match.group(2)
    short = values.get("short_description", "")
    if short and not 25 <= len(short) <= 64:
        errors.append(f"{path}: short_description length {len(short)} is outside 25-64")
    prompt = values.get("default_prompt", "")
    if prompt and f"${skill_id}" not in prompt:
        errors.append(f"{path}: default_prompt must mention ${skill_id}")
    return errors


def validate_links(skill_md: Path) -> list[str]:
    text = skill_md.read_text(encoding="utf-8")
    errors: list[str] = []
    for raw in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
        target = raw.split("#", 1)[0].strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (skill_md.parent / target).resolve().exists():
            errors.append(f"{skill_md}: broken local link {raw}")
    return errors


def scan_tree(root: Path) -> list[str]:
    errors: list[str] = []
    inode_seen: dict[tuple[int, int], Path] = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in FORBIDDEN_DIRS for part in rel.parts):
            errors.append(f"{rel}: forbidden dependency/cache/VCS path")
            continue
        try:
            info = path.lstat()
        except OSError as exc:
            errors.append(f"{rel}: cannot stat: {exc}")
            continue
        if stat.S_ISLNK(info.st_mode):
            errors.append(f"{rel}: symlink is not portable")
            continue
        if path.is_file():
            inode = (info.st_dev, info.st_ino)
            previous = inode_seen.get(inode)
            if previous is not None or info.st_nlink > 1:
                errors.append(f"{rel}: hardlink detected")
            inode_seen[inode] = path
            if path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                errors.append(f"{rel}: declared text file is not UTF-8")
                continue
            for pattern in PATH_PATTERNS:
                if pattern.search(text):
                    errors.append(f"{rel}: private or absolute local path pattern")
                    break
            for pattern in SECRET_PATTERNS:
                if pattern.search(text):
                    errors.append(f"{rel}: credential or token-like content")
                    break
    return errors


def validate_suite(root: Path) -> dict[str, object]:
    manifest_path = root / "suite-manifest.v1.json"
    errors: list[str] = []
    if not manifest_path.is_file():
        return {"status": "FAIL", "errors": ["missing suite-manifest.v1.json"]}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"status": "FAIL", "errors": [f"invalid suite manifest: {exc}"]}
    skills = manifest.get("skills", [])
    if len(skills) != 21:
        errors.append(f"suite manifest declares {len(skills)} skills, expected 21")
    ids = [item.get("skill_id") for item in skills]
    if len(ids) != len(set(ids)):
        errors.append("suite manifest contains duplicate skill IDs")
    by_package: dict[str, int] = {}
    for item in skills:
        skill_id = str(item.get("skill_id", ""))
        package_id = str(item.get("package_id", ""))
        by_package[package_id] = by_package.get(package_id, 0) + 1
        skill_dir = root / str(item.get("path", ""))
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{skill_id}: missing SKILL.md at {skill_dir.relative_to(root)}")
            continue
        metadata, fm_errors = parse_frontmatter(skill_md)
        errors.extend(fm_errors)
        if metadata.get("name") != skill_id:
            errors.append(f"{skill_md}: name does not match manifest/folder")
        description = metadata.get("description", "")
        if not description or len(description) > 1024 or "TODO" in description or "<" in description or ">" in description:
            errors.append(f"{skill_md}: invalid description")
        if skill_dir.name != skill_id:
            errors.append(f"{skill_id}: folder name mismatch")
        errors.extend(validate_openai_yaml(skill_dir / "agents" / "openai.yaml", skill_id))
        errors.extend(validate_links(skill_md))
    expected_counts = {p["package_id"]: p["skill_count"] for p in manifest.get("packages", [])}
    if by_package != expected_counts:
        errors.append(f"package skill counts disagree: observed {by_package}, expected {expected_counts}")
    for package in manifest.get("packages", []):
        package_root = root / package["path"]
        if not package_root.is_dir():
            errors.append(f"missing package directory {package['path']}")
            continue
        child_manifest_path = package_root / "suite_manifest.v1.json"
        if not child_manifest_path.is_file():
            errors.append(f"{package['path']}: missing suite_manifest.v1.json")
        else:
            try:
                child_manifest = json.loads(child_manifest_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                errors.append(f"{package['path']}: invalid child manifest: {exc}")
            else:
                root_ids = {
                    item["skill_id"] for item in skills
                    if item.get("package_id") == package["package_id"]
                }
                child_ids = {item.get("skill_id") for item in child_manifest.get("skills", [])}
                if child_manifest.get("suite_id") != package["package_id"]:
                    errors.append(f"{package['path']}: child suite_id disagrees with root")
                if child_ids != root_ids:
                    errors.append(
                        f"{package['path']}: child/root skill IDs disagree: "
                        f"child={sorted(child_ids)}, root={sorted(root_ids)}"
                    )
                if len(child_ids) != package["skill_count"]:
                    errors.append(f"{package['path']}: child manifest skill count disagrees")
                contract_hash = hashlib.sha256(
                    (root / "conformance" / "references" / "skill-local-contracts.md").read_bytes()
                ).hexdigest()
                for child in child_manifest.get("skills", []):
                    if child.get("contract_hashes") != [contract_hash]:
                        errors.append(
                            f"{package['path']}/{child.get('skill_id')}: contract hash disagrees"
                        )
        total = sum(p.stat().st_size for p in package_root.rglob("*") if p.is_file())
        if total >= 10 * 1024 * 1024:
            errors.append(f"{package['path']}: package size {total} exceeds 10 MB")
        errors.extend(f"{package['path']}/{err}" for err in scan_tree(package_root))
    external = manifest.get("external_actions", {})
    if not external or any(external.values()):
        errors.append("external_actions must be present and all false")
    return {
        "status": "PASS" if not errors else "FAIL",
        "skill_count": len(skills),
        "package_counts": by_package,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    result = validate_suite(args.root.resolve())
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
