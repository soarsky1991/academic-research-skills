#!/usr/bin/env python3
"""Build deterministic local GitHub Release candidates without publishing."""
from __future__ import annotations
import argparse, hashlib, json, zipfile
from pathlib import Path

FIXED=(2026,8,29,0,0,0)
def sha(path: Path) -> str: return hashlib.sha256(path.read_bytes()).hexdigest()
def make_zip(src: Path, dst: Path, legal_root: Path) -> None:
    with zipfile.ZipFile(dst,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(x for x in src.rglob("*") if x.is_file() and not x.is_symlink()):
            info=zipfile.ZipInfo(p.relative_to(src).as_posix(),FIXED); info.create_system=3
            info.external_attr=0o100644<<16; info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
        for legal_name in ("LICENSE", "NOTICE"):
            p=legal_root/legal_name
            if not p.is_file(): raise SystemExit(f"missing release legal file: {legal_name}")
            info=zipfile.ZipInfo(legal_name,FIXED); info.create_system=3
            info.external_attr=0o100644<<16; info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
def main() -> int:
    ap=argparse.ArgumentParser(); ap.add_argument("--staging",type=Path,required=True); ap.add_argument("--source",type=Path); ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args(); staging=a.staging.resolve(); source=(a.source or a.staging).resolve(); out=a.output.resolve()
    if out.exists(): raise SystemExit("output exists; refuse to overwrite")
    out.mkdir(parents=True)
    items=[]
    for name,rel,kind in (("academic-research-suite-1.1.0.zip","academic-research-suite","heavy-source"),("public-patent-suite-1.1.0.zip","public-patent-suite","staging"),("casebook-public-1.1.0.zip","casebook","heavy-source")):
        root=source if kind=="heavy-source" else staging
        dest=out/name; make_zip(root/rel,dest,staging); items.append({"path":name,"sha256":sha(dest),"size":dest.stat().st_size,"source_kind":kind})
    (out/"release_manifest.v1.json").write_text(json.dumps({"schema_version":"release_manifest/v1","product_id":"ACADEMIC-SKILL-001","version":"1.1.0","assets":items,"external_actions":{"push":False,"release":False,"upload":False}},ensure_ascii=False,indent=2)+"\n")
    (out/"SHA256SUMS").write_text("".join(f"{x['sha256']}  {x['path']}\n" for x in items))
    print(json.dumps({"status":"STAGED_NOT_PUBLISHED","asset_count":len(items)},ensure_ascii=False)); return 0
if __name__=="__main__": raise SystemExit(main())
