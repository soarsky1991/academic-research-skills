#!/usr/bin/env python3
"""Validate marketplace cover bytes and their public-artifact provenance."""

from __future__ import annotations

import hashlib
import json
import struct
import sys
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "marketing" / "exports" / "skill-covers" / "manifest.v1.json"
ASSET_MAP = ROOT / "marketing" / "marketing-asset-map.v1.json"
REQUIRED = {
    "visual_family",
    "case_id",
    "source_asset_id",
    "source_artifact_path",
    "source_artifact_sha256",
    "crop_locator",
    "verification_status",
}
EXPECTED_FAMILIES = {
    "research_evidence": 7,
    "methods_figures": 6,
    "writing_delivery": 4,
    "public_patent": 4,
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def png_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:24]
    if data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("not_png")
    return struct.unpack(">II", data[16:24])


def validate(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    manifest = json.loads((root / MANIFEST.relative_to(ROOT)).read_text(encoding="utf-8"))
    asset_map = json.loads((root / ASSET_MAP.relative_to(ROOT)).read_text(encoding="utf-8"))
    assets = {item["asset_id"]: item for item in asset_map["assets"]}
    items = manifest.get("items", [])
    if manifest.get("cover_count") != 21 or len(items) != 21:
        errors.append("cover_count")
    if set(manifest.get("required_provenance_fields", [])) != REQUIRED:
        errors.append("required_provenance_fields")
    if len({item.get("skill_id") for item in items}) != 21:
        errors.append("skill_id_uniqueness")

    family_counts: Counter[str] = Counter()
    for item in items:
        skill_id = item.get("skill_id", "unknown")
        if not REQUIRED.issubset(item):
            errors.append(f"missing_provenance:{skill_id}")
            continue
        family_counts[item["visual_family"]] += 1
        cover = root / item["path"]
        source = root / item["source_artifact_path"]
        asset = assets.get(item["source_asset_id"])
        if not cover.is_file() or sha256(cover) != item.get("sha256"):
            errors.append(f"cover_hash:{skill_id}")
        else:
            try:
                if png_size(cover) != (item.get("width"), item.get("height")):
                    errors.append(f"cover_dimensions:{skill_id}")
            except ValueError:
                errors.append(f"cover_format:{skill_id}")
        if not source.is_file() or sha256(source) != item["source_artifact_sha256"]:
            errors.append(f"source_hash:{skill_id}")
        if not asset:
            errors.append(f"asset_join:{skill_id}")
        elif any(
            (
                asset.get("case_id") != item["case_id"],
                asset.get("path") != item["source_artifact_path"],
                asset.get("sha256") != item["source_artifact_sha256"],
            )
        ):
            errors.append(f"asset_drift:{skill_id}")
        crop = item.get("crop_locator", {})
        if crop.get("figma_page_id") != "4:2" or crop.get("region") != "lower_artifact_strip":
            errors.append(f"crop_locator:{skill_id}")
        if item.get("verification_status") != "VERIFIED_PUBLIC_ARTIFACT":
            errors.append(f"verification_status:{skill_id}")

    if dict(family_counts) != EXPECTED_FAMILIES:
        errors.append(f"family_counts:{dict(family_counts)}")
    return errors


def main() -> int:
    errors = validate()
    result = {
        "status": "PASS" if not errors else "FAIL",
        "cover_count": 21,
        "provenance_coverage_pct": 100 if not errors else 0,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
