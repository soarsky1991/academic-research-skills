#!/usr/bin/env python3
"""Build deterministic SkillHub and RED Skill candidates from public staging."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import zipfile
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree_hash(root: Path) -> str:
    lines = []
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        lines.append(f"{path.relative_to(root).as_posix()}:{sha256(path)}\n")
    return hashlib.sha256("".join(lines).encode()).hexdigest()


def yaml_value(text: str, key: str) -> str:
    match = re.search(rf"^\s*{re.escape(key)}:\s*[\"']?(.*?)[\"']?\s*$", text, re.MULTILINE)
    return match.group(1).strip() if match else ""


def core_frontmatter(text: str) -> tuple[dict[str, str], str]:
    parts = text.split("---", 2)
    if len(parts) != 3:
        raise ValueError("invalid SKILL frontmatter")
    fm = parts[1]
    return {
        "name": yaml_value(fm, "name"),
        "description": yaml_value(fm, "description"),
    }, parts[2]


def skillhub_text(core: str, entry: dict, title_zh: str, summary_zh: str) -> str:
    meta, body = core_frontmatter(core)
    tags = ["academic-research", entry["stage"]]
    if entry["package_id"] == "public-patent-suite":
        tags.append("public-patent")
    clean_title = title_zh.replace('"', "'")
    clean_summary = summary_zh.replace('"', "'")
    clean_description = meta["description"].replace('"', "'")
    tag_text = ", ".join(tags)
    return (
        "---\n"
        f"name: {entry['skill_id']}\n"
        f"description: \"{clean_description}\"\n"
        f"slug: {entry['skill_id']}\n"
        "version: 1.1.0\n"
        f"displayName: \"{clean_title}\"\n"
        f"summary: \"{clean_summary}\"\n"
        f"tags: [{tag_text}]\n"
        "license: Apache-2.0\n"
        "homepage: https://github.com/soarsky1991/academic-research-skills\n"
        "---"
        + body
    )


def copy_skill(src: Path, dst: Path, staging: Path) -> None:
    for path in sorted(src.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symlink rejected: {path}")
        if path.is_file():
            rel = path.relative_to(src)
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
    for legal_name in ("LICENSE", "NOTICE"):
        legal_src = staging / legal_name
        if not legal_src.is_file():
            raise ValueError(f"missing distribution legal file: {legal_name}")
        shutil.copy2(legal_src, dst / legal_name)


def deterministic_zip(src: Path, dest: Path) -> None:
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(p for p in src.rglob("*") if p.is_file()):
            info = zipfile.ZipInfo(path.relative_to(src).as_posix(), (2026, 8, 29, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, path.read_bytes())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--staging", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    staging = args.staging.resolve()
    output = args.output.resolve()
    if output.exists():
        raise SystemExit("output exists; refuse to overwrite")
    manifest = json.loads((staging / "suite-manifest.v1.json").read_text())
    entries = []
    skillhub_root = output / "skillhub"
    redskill_root = output / "redskill"
    for entry in manifest["skills"]:
        src = staging / entry["path"]
        core_text = (src / "SKILL.md").read_text(encoding="utf-8")
        core_meta, _ = core_frontmatter(core_text)
        openai = (src / "agents" / "openai.yaml").read_text(encoding="utf-8")
        title_zh = yaml_value(openai, "display_name") or entry["skill_id"]
        summary_zh = yaml_value(openai, "short_description") or core_meta["description"]
        title_en = entry["skill_id"].replace("-", " ").title()
        sh_dir = skillhub_root / entry["skill_id"]
        red_dir = redskill_root / entry["skill_id"]
        copy_skill(src, sh_dir, staging)
        copy_skill(src, red_dir, staging)
        cover_src = staging / "marketing" / "exports" / "skill-covers" / f"{entry['skill_id']}.png"
        if not cover_src.is_file():
            raise ValueError(f"missing marketplace cover: {entry['skill_id']}")
        shutil.copy2(cover_src, sh_dir / "cover.png")
        shutil.copy2(cover_src, red_dir / "cover.png")
        (sh_dir / "SKILL.md").write_text(skillhub_text(core_text, entry, title_zh, summary_zh), encoding="utf-8")
        record = {
            "skill_id": entry["skill_id"],
            "package_id": entry["package_id"],
            "stage": entry["stage"],
            "version": "1.1.0",
            "license": "Apache-2.0",
            "source_path": entry["path"],
            "source_sha256": tree_hash(src),
            "title_zh": title_zh,
            "title_en": title_en,
            "description_zh": summary_zh,
            "description_en": core_meta["description"],
            "input_boundary": "public or user-authorized sanitized material; no company secrets, private patent matters, unpublished claims, account data, credentials, or publish queues",
            "github": {"status": "STAGED_NOT_PUBLISHED", "repository": "https://github.com/soarsky1991/academic-research-skills"},
            "skillhub": {"status": "DRY_RUN_PENDING", "slug": entry["skill_id"]},
            "redskill": {"status": "WAITING_FOR_MANUAL_UPLOAD", "platform_id": None},
            "cover": {"path": f"marketing/exports/skill-covers/{entry['skill_id']}.png", "sha256": sha256(cover_src)},
        }
        entries.append(record)
    output.mkdir(parents=True, exist_ok=True)
    zip_root = output / "zips"
    zip_root.mkdir()
    for channel_root in (skillhub_root, redskill_root):
        channel_zip_root = zip_root / channel_root.name
        channel_zip_root.mkdir()
        for skill_dir in sorted(p for p in channel_root.iterdir() if p.is_dir()):
            deterministic_zip(skill_dir, channel_zip_root / f"{skill_dir.name}-1.1.0.zip")
    catalog = {
        "schema_version": "channel_catalog/v1",
        "product_id": "ACADEMIC-SKILL-001",
        "version": "1.1.0",
        "skill_count": len(entries),
        "entries": entries,
        "external_actions": {"login": False, "publish": False, "upload": False, "billing": False},
    }
    (output / "channel_catalog.v1.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    package_hashes = []
    for path in sorted((output / "zips").rglob("*.zip")):
        package_hashes.append({"path": path.relative_to(output).as_posix(), "sha256": sha256(path), "size": path.stat().st_size})
    (output / "package_hashes.json").write_text(json.dumps(package_hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    checklist = ["# RED Skill manual upload checklist", "", "All paths are local candidates; no upload has occurred.", ""]
    for index, item in enumerate(entries, start=1):
        path = redskill_root / item["skill_id"]
        checklist.append(f"{index}. `{item['title_zh']}` — `{path}` — `WAITING_FOR_MANUAL_UPLOAD`")
    (output / "REDSKILL-UPLOAD-CHECKLIST.md").write_text("\n".join(checklist) + "\n", encoding="utf-8")
    print(json.dumps({"status": "STAGED", "skill_count": len(entries), "zip_count": len(package_hashes), "external_actions": catalog["external_actions"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
