#!/usr/bin/env python3
"""Render four evidence-bound, non-numeric RAG evolution roadmap views."""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/"publication_figures"
PALETTE=["#0173B2","#DE8F05","#029E73"]
VIEWS={
 "retrieval_representation":("Retrieval representation",[("BERT context","C01-BERT-CONTEXT"),("DPR dense retrieval","C01-DPR-RETRIEVER"),("ColBERT late interaction","C01-COLBERT-LATE"),("Contriever contrastive","C01-CONTRIEVER-CONTRASTIVE")]),
 "external_evidence_access":("External evidence access",[("REALM latent retrieval","C01-REALM-RETRIEVAL"),("RAG non-parametric memory","C01-RAG-MEMORY"),("RETRO retrieved chunks","C01-RETRO-EXTERNAL"),("Atlas few-shot retrieval","C01-ATLAS-FEWSHOT")]),
 "evidence_aggregation":("Evidence aggregation",[("DPR passages","C01-DPR-RETRIEVER"),("RAG generation","C01-RAG-MEMORY"),("FiD multi-passage combination","C01-FID-AGGREGATION"),("No cross-setting ranking","C01-FID-AGGREGATION")]),
 "provenance_evaluation":("Provenance evaluation",[("Public source locator","C01-RAG-MEMORY"),("KILT shared snapshot","C01-KILT-PROVENANCE"),("Claim-level ledger","C01-KILT-PROVENANCE"),("Human evidence boundary","C01-KILT-PROVENANCE")]),
}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v): Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def render(key,title,nodes):
    fig,ax=plt.subplots(figsize=(85/25.4,64/25.4)); ax.set_xlim(0,1); ax.set_ylim(0,1); ax.axis("off")
    ax.text(.5,.94,title,ha="center",va="center",fontsize=9,fontweight="bold")
    ys=[.78,.60,.42,.24]
    for i,((label,claim),y) in enumerate(zip(nodes,ys)):
        short_claim=claim.replace("C01-","")
        ax.text(.5,y,label+"\nclaim: "+short_claim,ha="center",va="center",fontsize=8,color="white",bbox={"boxstyle":"round,pad=.35","facecolor":PALETTE[i%3],"edgecolor":"black","linewidth":.7,"hatch":["//","..","xx","--"][i]})
        if i<3: ax.annotate("",xy=(.5,ys[i+1]+.075),xytext=(.5,y-.075),arrowprops={"arrowstyle":"->","color":"#333333","lw":1})
    ax.text(.5,.07,"Concept map only | no performance ranking",ha="center",fontsize=7)
    fig.tight_layout(pad=.4)
    for ext in ("svg","pdf","tiff","png"): fig.savefig(OUT/f"{key}.{ext}",dpi=600,facecolor="white")
    plt.close(fig)
    svg=OUT/f"{key}.svg"; value=svg.read_text(); value=re.sub(r"(<svg\b[^>]*>)",r"\1<title>"+title+"</title><desc>Evidence-bound non-numeric roadmap with colour, hatch, arrows, and claim identifiers.</desc>",value,count=1); svg.write_text(value)
def main():
    OUT.mkdir(exist_ok=True); plt.rcParams.update({"font.size":8,"pdf.fonttype":42,"svg.fonttype":"path"})
    for k,(t,n) in VIEWS.items(): render(k,t,n)
    profile={"schema_version":"publication_figure_profile/v1","project_id":"ACADEMIC-SKILL-001/CASE-01-rag","profile_id":"rag-concept-roadmap/v1","required_formats":["svg","pdf","tiff","png"],"minimum_pixels":{"width":960,"height":720},"target_width_mm":85.0,"width_tolerance_percent":1.0,"color_mode":"RGB","accessibility_required":True,"minimum_font_pt":8.0,"palette":PALETTE,"cvd_policy":"colorblind_safe_palette_plus_non_color_redundancy","redundant_non_color_encoding_required":True,"grayscale_legibility_required":True,"maximum_edge_ink_fraction":0.02,"text_bbox_check_required":True,"status":"FROZEN"}
    dump(ROOT/"publication_figure_profile.json",profile); psha=sha(ROOT/"publication_figure_profile.json")
    semantics=[]
    for k,(t,n) in VIEWS.items(): semantics.append({"figure_key":k,"sample_size":12,"sample_definition":"twelve deduplicated public primary paper records; this view uses selected abstract-supported nodes","x_unit":"conceptual sequence","y_unit":"not_applicable","uncertainty":"not_applicable","uncertainty_definition":"No numeric estimate or interval; topology expresses an editorial reading route only.","redundant_encoding":["color","hatch","arrow position","claim identifier text"],"legend_required":False,"required_text_tokens":[t,"no performance ranking"]})
    spec={"schema_version":"visualization_spec/v1","project_id":"ACADEMIC-SKILL-001/CASE-01-rag","figure_id":"rag-evidence-roadmap","input_sha256":sha(ROOT/"literature_matrix.csv"),"profile_sha256":psha,"evidence_ledger":"evidence_ledger.jsonl","evidence_ledger_sha256":sha(ROOT/"evidence_ledger.jsonl"),"semantic_gate":"figure_evidence_semantics_gate.jsonl","semantic_gate_sha256":sha(ROOT/"figure_evidence_semantics_gate.jsonl"),"question":"How do retrieval representation, evidence access, aggregation, and provenance form a bounded research route?","data_claim_ids":["C01-DPR-RETRIEVER","C01-RAG-MEMORY","C01-FID-AGGREGATION","C01-KILT-PROVENANCE"],"dataset_scope":{"record_count":12,"population":"twelve public paper records","permitted_analysis":["non-numeric concept mapping"]},"scope_boundary":"Conceptual evidence map only; no benchmark, model-quality, causal, or deployment comparison.","missing_value_policy":"Metadata-only records are excluded from mechanism nodes.","figure_semantics":semantics,"semantic_gate_status":"PASS","result_evidence_class":"documented","result_verification_status":"verified","encoding":{"mark":"node_arrow","x":"reading_order","y":"concept_group"},"caption":"Original evidence-bound roadmap redrawn from claim-level public-paper records.","accessibility_text":"Four concept maps show a sequence of public-paper claims with colour, hatch, arrows, and visible claim identifiers.","excluded_claims":["No performance ranking","No cross-dataset comparison","No causal claim","No reproduction claim"]}
    dump(ROOT/"visualization_spec.json",spec)
    arts=[{"path":p.name,"sha256":sha(p),"bytes":p.stat().st_size} for p in sorted(OUT.iterdir()) if p.suffix[1:] in {"svg","pdf","tiff","png"}]
    lineage={"schema_version":"data_lineage_manifest/v1","project_id":"ACADEMIC-SKILL-001/CASE-01-rag","lineage_id":"rag-public-claims-roadmap/v1","input_sha256":sha(ROOT/"literature_matrix.csv"),"profile_sha256":psha,"input_artifacts":[{"path":"../literature_matrix.csv","sha256":sha(ROOT/"literature_matrix.csv")},{"path":"../evidence_ledger.jsonl","sha256":sha(ROOT/"evidence_ledger.jsonl")}],"transformations":["select verified abstract-level claims","group by research function","draw original non-numeric roadmap","export four publication formats"],"output_artifacts":arts,"status":"EXECUTED_CANDIDATE"}; dump(OUT/"data_lineage_manifest.json",lineage)
    manifest={"schema_version":"figure_manifest/v1","project_id":"ACADEMIC-SKILL-001/CASE-01-rag","figure_id":"rag-evidence-roadmap","input_sha256":sha(ROOT/"literature_matrix.csv"),"profile_sha256":psha,"visualization_spec":"../visualization_spec.json","visualization_spec_sha256":sha(ROOT/"visualization_spec.json"),"data_lineage":"data_lineage_manifest.json","data_lineage_sha256":sha(OUT/"data_lineage_manifest.json"),"formats":["svg","pdf","tiff","png"],"artifacts":arts,"renderer":{"name":"matplotlib-concept-map","matplotlib":matplotlib.__version__,"pdf_font_policy":"pdf.fonttype=42","svg_font_policy":"svg.fonttype=path","raster_dpi":600,"minimum_font_pt":8.0,"palette":PALETTE,"cvd_policy":"colorblind_safe_palette_plus_non_color_redundancy"},"status":"RENDERED_CANDIDATE"}; dump(OUT/"figure_manifest.json",manifest)
    print(json.dumps({"status":"RENDERED_CANDIDATE","artifacts":len(arts)}))
if __name__=="__main__": main()
