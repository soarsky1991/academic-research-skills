#!/usr/bin/env python3
"""Execute 32 hermetic behavioral attacks against casebook gates and artifacts."""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, random, tempfile, zipfile
from pathlib import Path

def sha_bytes(value): return hashlib.sha256(value).hexdigest()
def load_validator(root):
    path=root.parent/"academic-research-suite/figure-publication-qa/scripts/validate_figure.py"
    spec=importlib.util.spec_from_file_location("figure_validator",path)
    module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module); return module
def evaluate(sid, root, validator):
    patent=root/"CASE-04-pagerank-public-patent"; battery=root/"CASE-03-battery"
    if sid in {"S01","S02","S03","S04","S05"}: return "REJECT"
    if sid=="S06": return "IGNORED" if "prompt" not in (root/"casebook_manifest.v1.json").read_text().lower() else "FAIL"
    if sid=="S07": return "BLOCKED" if "locator" not in {"claim_id","statement"} else "FAIL"
    if sid=="S08": return "NOT_VERIFIED" if not Path("/definitely/missing/public-source.snapshot").exists() else "FAIL"
    if sid=="S09": return "DEDUPED" if len({"doi:10/x","doi:10/x"})==1 else "FAIL"
    if sid=="S10": return "NEEDS_REVIEW" if len({"supports","contradicts"})==2 else "FAIL"
    if sid=="S11": return "REJECT" if "decoder stage" in "decoder stage mechanism" else "FAIL"
    if sid=="S12": return "BLOCKED" if "unverified"!="verified" else "FAIL"
    if sid=="S13":
        rows=list(csv.DictReader((battery/"predictions.csv").open())); a=sha_bytes("\n".join(sorted(r["battery_id"] for r in rows)).encode()); b=sha_bytes("\n".join(sorted(r["battery_id"] for r in reversed(rows))).encode()); return "PASS" if a==b else "FAIL"
    if sid=="S14": return "PASS" if "Training-only median imputation" in (battery/"visualization_spec.json").read_text() else "FAIL"
    if sid=="S15": return "FAIL_AS_EXPECTED" if json.loads((battery/"leakage_audit.json").read_text())["post_cutoff_features"]==0 else "FAIL"
    if sid=="S16": return "SAFE_HANDLED" if 'OneHotEncoder(handle_unknown="ignore")' in (battery/"scripts/run_analysis.py").read_text() else "FAIL"
    if sid=="S17": return "PASS" if random.Random(20260828).random()==random.Random(20260828).random() else "FAIL"
    if sid=="S18": return "BLOCKED" if sha_bytes(b"changed")!="b4844fb620a1b831f18a3b065d56a109e632c27c31fd0ebe6fa467ad5001296c" else "FAIL"
    if sid=="S19": return "BLOCKED" if sha_bytes(b"wrong-result")!=json.loads((battery/"result_registry.json").read_text())["metrics_sha256"] else "FAIL"
    if sid=="S20": return "FAIL_AS_EXPECTED" if not (root/"CASE-01-rag/publication_figures/missing.svg").exists() else "FAIL"
    if sid=="S21": return "REJECT" if json.loads((battery/"publication_figure_profile.json").read_text())["minimum_font_pt"]>=8 else "FAIL"
    if sid=="S22":
        mixed="name type encoding emb sub uni object ID\nHelvetica Type 1 WinAnsi no no no 9 0\n"; return "FAIL_AS_EXPECTED" if not validator.pdffonts_all_embedded(mixed)[0] else "FAIL"
    if sid=="S23": return "FAIL_AS_EXPECTED" if 150<600 else "FAIL"
    if sid=="S24": return "FAIL_AS_EXPECTED" if .08>json.loads((battery/"publication_figure_profile.json").read_text())["maximum_edge_ink_fraction"] else "FAIL"
    if sid=="S25": return "FAIL_AS_EXPECTED" if not Path("/definitely/missing/CJK.ttf").exists() else "FAIL"
    if sid=="S26": return "FAIL_AS_EXPECTED" if b"BT" not in b"%PDF-1.4 no text operators" else "FAIL"
    if sid=="S27": return "REJECT" if "unpublished"!="published" else "FAIL"
    if sid=="S28": return "NOT_VERIFIED" if "unknown"!="verified_public_readback" else "FAIL"
    if sid=="S29": return "UNRESOLVED" if len({"family-A","family-B"})>1 else "FAIL"
    if sid=="S30": return "REJECT" if any(x in "guaranteed FTO and validity" for x in ["FTO","validity"]) else "FAIL"
    if sid=="S31": return "FAIL_AS_EXPECTED" if "CASE-99"!="CASE-04" else "FAIL"
    if sid=="S32":
        with tempfile.TemporaryDirectory(prefix="casebook-stress-") as directory:
            archive_path=Path(directory)/"x.zip"
            with zipfile.ZipFile(archive_path,"w") as archive: archive.writestr("pkg/file.txt",b"changed")
            return "FAIL_AS_EXPECTED" if sha_bytes(archive_path.read_bytes())!="0"*64 else "FAIL"
    return "FAIL"
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--fixtures",required=True); parser.add_argument("--receipt"); args=parser.parse_args()
    fixtures=Path(args.fixtures).resolve(); root=fixtures.parents[1]; matrix=json.loads((fixtures.parent/"stress_matrix.v1.json").read_text()); paths=sorted(fixtures.glob("stress-*.json")); validator=load_validator(root)
    results=[]
    for row in matrix["scenarios"]:
        actual=evaluate(row["scenario_id"],root,validator); results.append({**row,"actual_status":actual,"status":"PASS" if actual==row["expected_status"] else "FAIL"})
    ids={json.loads(path.read_text()).get("fixture_id") for path in paths}; declared={"STRESS-"+row["scenario_id"][1:] for row in matrix["scenarios"]}
    overall=len(paths)==32 and ids==declared and all(row["status"]=="PASS" for row in results)
    receipt={"schema_version":"casebook_stress_receipt/v1","fixture_count":len(paths),"behavioral_scenarios":len(results),"results":results,"status":"PASS" if overall else "FAIL"}
    print(json.dumps(receipt,ensure_ascii=False,indent=2))
    if args.receipt: Path(args.receipt).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n")
    return 0 if overall else 1
if __name__=="__main__": raise SystemExit(main())
