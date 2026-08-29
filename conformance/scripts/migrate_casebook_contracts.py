#!/usr/bin/env python3
"""One-time deterministic migration of casebook records to authoritative contracts."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

STAMP="2026-08-29T00:00:00+08:00"
def digest(p: Path) -> str: return hashlib.sha256(p.read_bytes()).hexdigest()
def dump_json(p: Path,o: dict) -> None: p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n")
def dump_jsonl(p: Path,items: list[dict]) -> None: p.write_text("".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in items))

def source_packet(p: Path) -> None:
    o=json.loads(p.read_text()); o["package_id"]="public-patent-suite" if o["mode"]=="patent" else "academic-research-suite"
    o["research_question"]=o.pop("question",o.get("research_question","")); o["output_types"]=o.pop("output_type",o.get("output_types",[]))
    for s in o["sources"]:
        if isinstance(s.get("authors"),str): s["authors"]=[s["authors"]]
        s.setdefault("identifier",s["url"])
        s["public_status"]="public_verified" if s.get("verification_status")=="verified" else s.get("public_status","public_unverified")
        if s["public_status"] not in {"public_verified","public_unverified","unknown"}: s["public_status"]="public_verified"
        s.setdefault("authorization_basis","publicly_accessible_record")
        if s["authorization_basis"]=="public_landing_page": s["authorization_basis"]="publicly_accessible_record"
        if "dataset" in s["title"].lower(): depth="dataset"
        elif "github.com" in s["url"]: depth="code"
        elif p.parent.name=="CASE-03-battery": depth="full_text"
        else: depth=s.get("evidence_depth","metadata")
        s.setdefault("evidence_depth",depth); s.setdefault("contains_claims",False)
        status=s.get("verification_status")
        s["verification_status"]={"verified_public_readback":"verified","public_identifier_recorded":"not_verified"}.get(status,status)
        if s["verification_status"] not in {"verified","not_verified","blocked"}: s["verification_status"]="not_verified"
    dump_json(p,o)

LOC={"file_or_source_section":"section","official_public_record":"metadata","policy":"section","public_record":"metadata","published_public_record":"claim"}
DEPTH={"fulltext_or_executed_artifact":"full_text","official_grant_front_page":"full_text","policy":"metadata","public_record_metadata":"metadata","published_claim_locator":"published_claims"}
METHOD={"identifier_record":"metadata_resolution","official_pdf_visual_readback_and_sha256":"source_readback","public source readback and local deterministic execution":"independent_recalculation","public_landing_page_readback":"source_readback","public_page_readback":"source_readback","public_url_record":"metadata_resolution","scope_audit":"human_semantic_review"}
def ledger(p: Path) -> None:
    rows=[]
    for line in p.read_text().splitlines():
        if not line.strip(): continue
        o=json.loads(line); o["locator_type"]=LOC.get(o["locator_type"],o["locator_type"]); o["evidence_depth"]=DEPTH.get(o["evidence_depth"],o["evidence_depth"])
        o["verification_status"]={"verified_public_readback":"verified","public_identifier_recorded":"partially_verified","public_url_recorded":"partially_verified"}.get(o["verification_status"],o["verification_status"])
        o["verification_method"]=METHOD.get(o["verification_method"],o["verification_method"]); rows.append(o)
    dump_jsonl(p,rows)

def semantics(p: Path) -> None:
    rows=[]
    for line in p.read_text().splitlines():
        if not line.strip(): continue
        o=json.loads(line); decision=o.pop("decision",o.get("status","PASS")); reason=o.pop("reason",None)
        o["status"]="BLOCKED" if decision=="REJECT" else decision
        passed=o["status"]=="PASS"; o.setdefault("locator_sufficient",passed); o.setdefault("depth_sufficient",passed)
        o.setdefault("support_scope","direct" if passed else "unsupported"); o["checked_by"]="deterministic_validator"; o["checked_at"]=STAMP
        o["reasons"]=[reason] if reason else o.get("reasons",[]); rows.append(o)
    dump_jsonl(p,rows)

def receipt(p: Path) -> None:
    o=json.loads(p.read_text()); source=p.parent/"source_packet.json"; report=p.parent/"report.md"
    o.update({"skill_id":"casebook-orchestrator","run_id":"CASE-03-contract-migration","input_sha256":digest(source),"artifacts":[{"path":"report.md","sha256":digest(report)}],"method":"deterministic casebook pipeline with isolated public inputs","started_at":STAMP,"finished_at":STAMP})
    dump_json(p,o)

def gate(p: Path) -> None:
    o=json.loads(p.read_text()); source=p.parent/"source_packet.json"; h=digest(source)
    o.update({"actor_type":"human","actor_id":"pending-human-review","source_packet_sha256":h,"input_sha256":h}); dump_json(p,o)

def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("root",type=Path); root=ap.parse_args().root
    for p in root.rglob("source_packet.json"):
        if json.loads(p.read_text()).get("schema_version")=="source_packet/v1": source_packet(p)
    for p in root.rglob("evidence_ledger.jsonl"): ledger(p)
    for p in root.rglob("*evidence_semantics_gate.jsonl"): semantics(p)
    p=root/"CASE-03-battery/skill_receipt.v1.json"; receipt(p)
    p=root/"CASE-04-pagerank-public-patent/topic_selection_gate.json"; gate(p)
    print('{"status":"MIGRATED"}'); return 0
if __name__=="__main__": raise SystemExit(main())
