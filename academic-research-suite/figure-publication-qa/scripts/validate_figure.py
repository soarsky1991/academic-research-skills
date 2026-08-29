#!/usr/bin/env python3
"""Dependency-free header/hash QA for figure_manifest/v1."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import unicodedata
from pathlib import Path
from xml.etree import ElementTree

try:
    from PIL import Image
except ImportError:  # isolated golden renderer dependency missing
    Image = None

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def validate_claim_scope(spec_path: Path, spec: dict) -> tuple[bool, str]:
    try:
        ledger_path = (spec_path.parent / spec["evidence_ledger"]).resolve()
        gate_path = (spec_path.parent / spec["semantic_gate"]).resolve()
        if sha256(ledger_path) != spec["evidence_ledger_sha256"] or sha256(gate_path) != spec["semantic_gate_sha256"]:
            return False, "ledger/gate hash mismatch"
        ledger = {row["claim_id"]: row for row in read_jsonl(ledger_path)}
        gates = {row["claim_id"]: row for row in read_jsonl(gate_path)}
        claim_ids = spec["data_claim_ids"]
    except (OSError, KeyError, json.JSONDecodeError):
        return False, "ledger/gate missing or unreadable"
    if not claim_ids or not spec.get("scope_boundary") or not spec.get("dataset_scope", {}).get("record_count"):
        return False, "empty claim or dataset scope"
    for claim_id in claim_ids:
        claim, gate = ledger.get(claim_id), gates.get(claim_id)
        if not claim or not gate:
            return False, f"missing ledger/gate row for {claim_id}"
        if claim.get("evidence_class") not in {"measured", "documented"} or claim.get("verification_status") not in {"verified", "verified_public_readback"} or claim.get("support_scope") != "direct":
            return False, f"unverified or indirect ledger row for {claim_id}"
        if gate.get("status") != "PASS" or gate.get("support_scope") != "direct" or not gate.get("locator_sufficient") or not gate.get("depth_sufficient"):
            return False, f"semantic gate did not pass for {claim_id}"
    return True, f"{len(claim_ids)} claim(s), {spec['dataset_scope']['record_count']} records"


def fixed_contract_policy(spec: dict, profile: dict, manifest: dict) -> tuple[bool, str]:
    semantics = {item.get("figure_key"): item for item in spec.get("figure_semantics", []) if isinstance(item, dict)}
    profile_ok = (
        profile.get("status") == "FROZEN"
        and profile.get("required_formats") == ["svg", "pdf", "tiff", "png"]
        and float(profile.get("minimum_font_pt", 0)) >= 8
        and len(profile.get("palette", [])) >= 3
        and profile.get("cvd_policy") == "colorblind_safe_palette_plus_non_color_redundancy"
        and profile.get("redundant_non_color_encoding_required") is True
        and profile.get("grayscale_legibility_required") is True
        and profile.get("text_bbox_check_required") is True
    )
    semantics_ok = len(semantics) == 4 and None not in semantics and all(
        item.get("sample_size", 0) > 0
        and item.get("x_unit") not in {None, "", "unknown"}
        and item.get("y_unit") not in {None, "", "unknown"}
        and item.get("uncertainty") in {"bootstrap_95_ci", "standard_error", "not_applicable"}
        and len(item.get("redundant_encoding", [])) >= 2
        and len(item.get("required_text_tokens", [])) >= 2
        for item in semantics.values()
    )
    manifest_ok = manifest.get("status") == "RENDERED_CANDIDATE" and manifest.get("formats") == ["svg", "pdf", "tiff", "png"]
    return profile_ok and semantics_ok and manifest_ok, f"frozen_profile={profile_ok} figure_semantics={semantics_ok} candidate_manifest={manifest_ok}"


def schema_validate(instance: dict, schema_path: Path) -> tuple[bool, str]:
    if Draft202012Validator is None:
        return False, "jsonschema unavailable"
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        errors = sorted(Draft202012Validator(schema).iter_errors(instance), key=lambda item: list(item.path))
    except (OSError, json.JSONDecodeError):
        return False, f"schema unreadable: {schema_path.name}"
    if errors:
        return False, f"{schema_path.name}: {errors[0].message}"
    return True, f"{schema_path.name}: valid"


def result(check_id, passed, evidence, unverified=False):
    return {"check_id": check_id, "status": "NOT_VERIFIED" if unverified else ("PASS" if passed else "FAIL"), "evidence": evidence}


def paths(records, suffix):
    return [name for name in records if name.endswith("." + suffix)]


def all_hashes(root, records, suffix, magic):
    names = paths(records, suffix)
    def valid(name):
        path = root / name
        if not path.is_file() or not records[name].get("sha256"):
            return False
        raw = path.read_bytes()
        header = raw.startswith(magic) if isinstance(magic, tuple) else magic in raw[:512]
        return bool(path.stat().st_size and header and sha256(path) == records[name]["sha256"])
    return names, bool(names) and all(valid(name) for name in names)


def normalized_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).split()).lower()


def pdf_text_and_boxes(path: Path) -> tuple[str, list[tuple[float, float, float, float]], tuple[float, float]]:
    text_run = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, check=False)
    bbox_run = subprocess.run(["pdftotext", "-bbox", str(path), "-"], capture_output=True, text=True, check=False)
    if text_run.returncode or bbox_run.returncode:
        raise RuntimeError("pdftotext failed")
    root = ElementTree.fromstring(bbox_run.stdout)
    page = next(element for element in root.iter() if element.tag.rsplit("}", 1)[-1] == "page")
    size = (float(page.attrib["width"]), float(page.attrib["height"]))
    boxes = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "word":
            boxes.append(tuple(float(element.attrib[key]) for key in ("xMin", "yMin", "xMax", "yMax")))
    return normalized_text(text_run.stdout), boxes, size


def box_layout_ok(boxes: list[tuple[float, float, float, float]], size: tuple[float, float], minimum_font_pt: float) -> tuple[bool, str]:
    width, height = size
    inside = all(0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height for x1, y1, x2, y2 in boxes)
    minimum_height = min((y2 - y1 for _, y1, _, y2 in boxes), default=0)
    # Glyph bounding boxes are smaller than nominal point size; 75% is a conservative lower bound.
    font_ok = minimum_height >= minimum_font_pt * 0.75
    severe_overlaps = 0
    for index, a in enumerate(boxes):
        ax1, ay1, ax2, ay2 = a
        area_a = (ax2 - ax1) * (ay2 - ay1)
        for b in boxes[index + 1:]:
            bx1, by1, bx2, by2 = b
            overlap = max(0, min(ax2, bx2) - max(ax1, bx1)) * max(0, min(ay2, by2) - max(ay1, by1))
            area_b = (bx2 - bx1) * (by2 - by1)
            if overlap and overlap / min(area_a, area_b) > 0.5:
                severe_overlaps += 1
    return inside and font_ok and severe_overlaps == 0, f"words={len(boxes)} min_bbox_height={minimum_height:.2f}pt severe_overlaps={severe_overlaps}"


def raster_legibility(path: Path, maximum_edge_ink_fraction: float) -> tuple[bool, str]:
    if Image is None:
        return False, "Pillow unavailable"
    image = Image.open(path).convert("L")
    width, height = image.size
    def pixels(crop):
        data = crop.get_flattened_data() if hasattr(crop, "get_flattened_data") else crop.getdata()
        return list(data)
    edge = pixels(image.crop((0, 0, width, 3))) + pixels(image.crop((0, height - 3, width, height))) + pixels(image.crop((0, 3, 3, height - 3))) + pixels(image.crop((width - 3, 3, width, height - 3)))
    edge_ink = sum(value < 245 for value in edge) / max(1, len(edge))
    histogram = image.histogram()
    occupied_levels = sum(bool(count) for count in histogram)
    nonwhite = 1 - sum(histogram[245:]) / (width * height)
    ok = edge_ink <= maximum_edge_ink_fraction and occupied_levels >= 64 and nonwhite >= 0.01
    return ok, f"edge_ink={edge_ink:.5f} grayscale_levels={occupied_levels} nonwhite={nonwhite:.5f}"


def pdffonts_all_embedded(output: str) -> tuple[bool, str]:
    lines = output.splitlines()
    separator = next((index for index, line in enumerate(lines) if line.strip().startswith("---")), None)
    rows = [line.split() for line in lines[(separator + 1 if separator is not None else len(lines)):] if line.strip()]
    states = []
    for row in rows:
        if len(row) < 8:
            return False, "unparseable pdffonts row"
        states.append(tuple(value.lower() for value in row[-5:-2]))
    ok = bool(states) and all(state == ("yes", "yes", "yes") for state in states)
    return ok, f"fonts={len(states)} emb_sub_uni={states}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    manifest, profile = json.loads(args.manifest.read_text(encoding="utf-8")), json.loads(args.profile.read_text(encoding="utf-8"))
    if Draft202012Validator is None:
        print("NOT_VERIFIED: jsonschema is required for independent contract validation")
        return 2
    root, records, statuses = args.manifest.parent, {item["path"]: item for item in manifest["artifacts"]}, []
    required = {"project_id", "input_sha256", "profile_sha256", "visualization_spec_sha256", "data_lineage_sha256"}
    if not required.issubset(manifest) or manifest["profile_sha256"] != sha256(args.profile) or manifest["project_id"] != profile.get("project_id"):
        print("BLOCKED: missing or mismatched project/input/profile lineage binding")
        return 1
    svg_names, svg_ok = all_hashes(root, records, "svg", b"<svg")
    pdf_names, pdf_ok = all_hashes(root, records, "pdf", b"%PDF-")
    tiff_names, tiff_ok = all_hashes(root, records, "tiff", (b"MM\x00*", b"II*\x00"))
    png_names, png_ok = all_hashes(root, records, "png", b"\x89PNG\r\n\x1a\n")
    lineage_path = root / manifest["data_lineage"]
    lineage_ok = lineage_path.is_file() and sha256(lineage_path) == manifest["data_lineage_sha256"]
    lineage = json.loads(lineage_path.read_text(encoding="utf-8")) if lineage_path.is_file() else {}
    spec_path = (root / manifest["visualization_spec"]).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8")) if spec_path.is_file() else {}
    contract_root = Path(__file__).resolve().parents[2] / "contracts"
    schema_results = [
        schema_validate(spec, contract_root / "visualization_spec.v1.schema.json"),
        schema_validate(profile, contract_root / "publication_figure_profile.v1.schema.json"),
        schema_validate(manifest, contract_root / "figure_manifest.v1.schema.json"),
    ]
    fixed_ok, fixed_evidence = fixed_contract_policy(spec, profile, manifest)
    if not all(ok for ok, _ in schema_results) or not fixed_ok:
        print("BLOCKED: contract schema/frozen-policy validation failed: " + "; ".join(evidence for _, evidence in schema_results) + "; " + fixed_evidence)
        return 1
    statuses.append(result("FQ01_lineage_hash", lineage_ok, manifest["data_lineage"]))
    claim_scope_ok, claim_scope_evidence = validate_claim_scope(spec_path, spec)
    input_ok = lineage.get("input_sha256") == manifest["input_sha256"] == spec.get("input_sha256") and sha256(spec_path) == manifest["visualization_spec_sha256"] and bool(lineage.get("input_artifacts")) and claim_scope_ok
    statuses.append(result("FQ02_spec_input_hash", input_ok, f"manifest/spec/lineage input hash; {claim_scope_evidence}"))
    renderer = manifest.get("renderer", {})
    profile_ok = manifest["profile_sha256"] == sha256(args.profile) == spec.get("profile_sha256") and renderer.get("minimum_font_pt") == profile.get("minimum_font_pt") and renderer.get("palette") == profile.get("palette") and renderer.get("cvd_policy") == profile.get("cvd_policy")
    statuses.append(result("FQ03_profile_hash", profile_ok, "manifest/spec/profile hash plus font/palette/CVD renderer policy"))
    semantics = {item.get("figure_key"): item for item in spec.get("figure_semantics", [])}
    semantic_ok = len(semantics) == 4 and None not in semantics and all(
        item.get("sample_size", 0) > 0
        and len(item.get("redundant_encoding", [])) >= 2
        and item.get("required_text_tokens")
        for item in semantics.values()
    )
    coverage_ok = len(records) == 16 and all(len(paths(records, suffix)) == 4 for suffix in profile["required_formats"]) and semantic_ok
    statuses.append(result("FQ04_manifest_artifact_coverage", coverage_ok, f"{len(records)} artifacts; {len(semantics)} unit/n/uncertainty/redundancy records"))
    xml_ok, safe_ok = bool(svg_names), bool(svg_names)
    for name in svg_names:
        try:
            tree = ElementTree.parse(root / name)
            node = tree.getroot()
            tags = [element.tag.rsplit("}", 1)[-1] for element in node.iter()]
            xml_ok = xml_ok and "title" in tags and "desc" in tags
            safe_ok = safe_ok and "script" not in tags and all(not (key.rsplit("}", 1)[-1] == "href" and str(value).startswith(("http:", "https:"))) for element in node.iter() for key, value in element.attrib.items())
        except ElementTree.ParseError:
            xml_ok = safe_ok = False
    statuses.append(result("FQ05_svg_xml_accessibility", xml_ok and svg_ok, "XML parse plus title/desc"))
    statuses.append(result("FQ06_svg_no_external_active_content", safe_ok, "no script or external href"))
    widths, pdf_semantic_ok, pdf_layout_ok, pdf_evidence = [], True, True, []
    for name in pdf_names:
        match = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([0-9.]+)", (root / name).read_bytes())
        widths.append(float(match.group(1)) * 25.4 / 72 if match else 0)
        try:
            text_value, boxes, page_size = pdf_text_and_boxes(root / name)
            key = Path(name).stem
            tokens = [normalized_text(token) for token in semantics.get(key, {}).get("required_text_tokens", [])]
            missing = [token for token in tokens if token not in text_value]
            layout_ok, layout_evidence = box_layout_ok(boxes, page_size, profile["minimum_font_pt"])
            pdf_semantic_ok = pdf_semantic_ok and not missing
            pdf_layout_ok = pdf_layout_ok and layout_ok
            pdf_evidence.append(f"{key}:missing={missing or 'none'} {layout_evidence}")
        except (OSError, RuntimeError, ElementTree.ParseError, StopIteration):
            pdf_semantic_ok = pdf_layout_ok = False
            pdf_evidence.append(f"{name}:pdftotext/bbox failed")
    width_ok = bool(widths) and all(abs(width - profile["target_width_mm"]) / profile["target_width_mm"] * 100 <= profile["width_tolerance_percent"] for width in widths)
    statuses.append(result("FQ07_pdf_header_hash", pdf_ok and width_ok and pdf_semantic_ok and pdf_layout_ok, ", ".join(f"{width:.2f}mm" for width in widths) + "; " + " | ".join(pdf_evidence)))
    try:
        font_reports = []
        font_ok = bool(pdf_names)
        for name in pdf_names:
            completed = subprocess.run(["pdffonts", str(root / name)], capture_output=True, text=True, check=False)
            row_ok, row_evidence = pdffonts_all_embedded(completed.stdout)
            font_ok = font_ok and completed.returncode == 0 and row_ok
            font_reports.append(f"{name}:exit={completed.returncode} {row_evidence}")
        statuses.append(result("FQ08_pdf_font_embedding", font_ok, " | ".join(font_reports)))
    except FileNotFoundError:
        statuses.append(result("FQ08_pdf_font_embedding", False, "pdffonts unavailable", unverified=True))
    png_sizes = [(int.from_bytes((root / name).read_bytes()[16:20], "big"), int.from_bytes((root / name).read_bytes()[20:24], "big")) for name in png_names]
    png_dim_ok = bool(png_sizes) and all(width >= profile["minimum_pixels"]["width"] and height >= profile["minimum_pixels"]["height"] for width, height in png_sizes)
    raster_checks = [raster_legibility(root / name, profile["maximum_edge_ink_fraction"]) for name in png_names]
    raster_ok = bool(raster_checks) and all(ok for ok, _ in raster_checks)
    statuses.append(result("FQ09_png_dimensions", png_dim_ok and png_ok and raster_ok, str(png_sizes) + "; " + " | ".join(evidence for _, evidence in raster_checks)))
    if Image is None:
        statuses.append(result("FQ10_tiff_dimensions_dpi", False, "Pillow unavailable", unverified=True))
    else:
        tiff_meta = [(Image.open(root / name).size, Image.open(root / name).info.get("dpi")) for name in tiff_names]
        tiff_dim_ok = bool(tiff_meta) and all(size[0] >= profile["minimum_pixels"]["width"] and size[1] >= profile["minimum_pixels"]["height"] and dpi and min(dpi) >= 599 for size, dpi in tiff_meta)
        tiff_raster = [raster_legibility(root / name, profile["maximum_edge_ink_fraction"]) for name in tiff_names]
        statuses.append(result("FQ10_tiff_dimensions_dpi", tiff_dim_ok and all(ok for ok, _ in tiff_raster), str(tiff_meta) + "; " + " | ".join(evidence for _, evidence in tiff_raster)))
    statuses.append(result("FQ11_tiff_header_hash", tiff_ok, f"{len(tiff_names)} TIFF files"))
    statuses.append(result("FQ12_png_header_hash", png_ok, f"{len(png_names)} PNG files"))
    overall = "PASS" if all(item["status"] == "PASS" for item in statuses) else "BLOCKED"
    receipt = {"schema_version": "figure_qa_receipt/v1", "project_id": manifest["project_id"], "figure_id": manifest["figure_id"], "input_sha256": manifest["input_sha256"], "profile_sha256": manifest["profile_sha256"], "visualization_spec_sha256": manifest["visualization_spec_sha256"], "manifest_sha256": sha256(args.manifest), "artifact_hashes": [{"path": item["path"], "sha256": item["sha256"]} for item in manifest["artifacts"]], "checks": statuses, "status": overall, "command": "validate_figure.py --manifest figure_manifest.json --profile publication_figure_profile.json", "exit_code": 0 if overall == "PASS" else 1}
    receipt_schema_ok, receipt_schema_evidence = schema_validate(receipt, contract_root / "figure_qa_receipt.v1.schema.json")
    if not receipt_schema_ok:
        print(f"NOT_VERIFIED: receipt schema validation failed: {receipt_schema_evidence}")
        return 2
    args.receipt.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{overall}: {len(statuses)} figure checks")
    return receipt["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
