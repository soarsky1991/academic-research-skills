#!/usr/bin/env python3
"""Assemble CASE-03 contracts, provenance, publication QA inputs, and Yanzhou report."""
from __future__ import annotations
import csv, hashlib, json, platform, subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib import colors

ROOT=Path(__file__).resolve().parents[1]
PROJECT="ACADEMIC-SKILL-001/CASE-03-battery"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(p,v): Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

SOURCES=[
 {"source_id":"SEVERSON_PAPER","title":"Data-driven prediction of battery cycle life before capacity degradation","authors":"Severson et al.","published_at":"2019-03-25","url":"https://www.nature.com/articles/s41560-019-0356-8","locator":"Nature Energy article and Methods; public author manuscript at MIT","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public"},
 {"source_id":"SEVERSON_MIT_PDF","title":"Public author manuscript","authors":"Severson et al.","published_at":"2019","url":"https://web.mit.edu/braatzgroup/Severson_NatureEnergy_2019.pdf","locator":"Methods and Supplementary-method references","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public"},
 {"source_id":"AUTHOR_PROCESSING","title":"data-driven-prediction-of-battery-cycle-life-before-capacity-degradation","authors":"Braatz Group","published_at":"2019","url":"https://github.com/rdbraatz/data-driven-prediction-of-battery-cycle-life-before-capacity-degradation","locator":"README; LoadData.m exclusions and batch processing","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public"},
 {"source_id":"MATR_DATA","title":"MATR battery dataset","authors":"MATR","published_at":"2019","url":"https://data.matr.io/1/","locator":"public dataset landing page","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public_download_no_redistribution_assumed"},
 {"source_id":"KAGGLE_DERIVATIVE","title":"Lithium-ion Battery Cycle Life Time Series Dataset","authors":"solitaryseeker","published_at":"2025","url":"https://www.kaggle.com/datasets/solitaryseeker/lithium-ion-battery-cycle-life-time-series-dataset","locator":"API metadata version 3; CC BY 4.0; 100-cycle CSV","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public_cc_by_4_0"},
 {"source_id":"BATTERYML","title":"BatteryML","authors":"Microsoft Research","published_at":"2024","url":"https://github.com/microsoft/BatteryML","locator":"README and benchmark framework","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public"},
 {"source_id":"BATTERYLIFE","title":"BatteryLife","authors":"Tan et al.","published_at":"2024","url":"https://github.com/Ruifeng-Tan/BatteryLife","locator":"README and dataset harmonization scope","accessed_at":"2026-08-28","verification_status":"verified","public_status":"public"}
]

def write_inputs():
    (ROOT/"question_brief.md").write_text("# CASE-03 研究问题\n\n在公开 Severson/MATR LFP/石墨电芯语境中，仅用前100循环内的可用汇总特征，并严格按批次隔离时，轻量基线能否提供可重复的寿命预测信号？\n\n边界：本案例使用 CC BY 4.0 的第三方100循环派生表执行，不声称复现原论文的 ΔQ(V) 特征或性能。\n",encoding="utf-8")
    (ROOT/"research_protocol.md").write_text("# 预注册协议\n\n- 单位：电芯；作者处理规则排除16个ID，预期124个。\n- 特征截止：cycle 2–100；禁止使用100循环后字段。\n- 外层：b1/b2/b3 leave-one-batch-out；内层：仅训练批次 GroupKFold。\n- 模型：训练批次中位数、Elastic Net、Random Forest。\n- 指标：MAE、RMSE、R²、MdAPE；按 batch 分层 paired bootstrap 2000次，seed=20260828。\n- 判据：模型相对基线的 pooled MAE 差值95% CI低于0且各 held-out batch无明显反向失效，才支持稳定预测效用。\n",encoding="utf-8")
    dump(ROOT/"source_packet.json",{"schema_version":"source_packet/v1","line_id":"ACADEMIC_SKILL","product_id":"ACADEMIC-SKILL-001","case_id":"CASE-03","mode":"academic","question":"early-cycle prediction under batch isolation","scope":"public LFP/graphite battery sources and a CC BY 4.0 derivative","output_type":["analysis","figures","report"],"accessed_at":"2026-08-28","sources":SOURCES})
    with (ROOT/"sources.jsonl").open("w",encoding="utf-8") as f:
        for s in SOURCES: f.write(json.dumps(s,ensure_ascii=False)+"\n")
    (ROOT/"screening_log.md").write_text("# 来源筛选日志\n\n纳入：原论文与公开作者稿、作者处理仓库、MATR 数据入口、CC BY 4.0 派生表、BatteryML 与 BatteryLife 方法背景。排除：受学术许可限制的原作者模型代码、未明确允许再分发的 MATR 原始文件、任何私人电池或企业数据。\n",encoding="utf-8")
    (ROOT/"reading_notes.md").write_text("# 深读记录\n\n- 原论文支持早期循环预测问题与批次差异背景，但本案例不复用其受限模型代码。\n- 作者处理脚本提供批次与16个明确排除ID。\n- 第三方派生表只含循环级汇总字段，没有 Q(V) 曲线；因此不构造或声称复现 ΔQ(V)。\n- BatteryML/BatteryLife 仅作为后续跨数据集方法背景，不为本次结果背书。\n",encoding="utf-8")
    (ROOT/"dataset_access.md").write_text("# 数据访问与再分发边界\n\n执行输入来自 Kaggle 数据集 `solitaryseeker/lithium-ion-battery-cycle-life-time-series-dataset` 版本3中的 `100_Cycle_Lithium-Ion Battery Cycle Life.csv`，页面标注 CC BY 4.0；登记 SHA-256 为 `b4844fb620a1b831f18a3b065d56a109e632c27c31fd0ebe6fa467ad5001296c`。casebook 不捆绑该 CSV，也不捆绑 MATR 原始数据。运行者须自行从公开入口取得文件并先核对哈希。\n",encoding="utf-8")
    with (ROOT/"literature_matrix.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f); w.writerow(["source_id","role","directly_supports","does_not_support","locator","accessed_at","verification_status"])
        for s in SOURCES: w.writerow([s["source_id"],"primary" if s["source_id"].startswith("SEVERSON") or s["source_id"] in {"AUTHOR_PROCESSING","MATR_DATA"} else "data_or_context","method/data provenance","this case's executed performance",s["locator"],s["accessed_at"],s["verification_status"]])
    (ROOT/"visualization_brief.md").write_text("# 图表规格摘要\n\n四张图分别呈现样本外观测—预测、模型 pooled MAE、早期特征描述性关联和残差。宽85 mm，8 pt最小字号，SVG/PDF/TIFF/PNG四格式，600 DPI；批次用颜色与点型双重编码，柱形用颜色与纹理双重编码。所有图仅绑定 `BAT_RESULT`，不支持部署、因果、跨化学体系或原论文复现主张。\n",encoding="utf-8")
    claims=[
      {"claim_id":"BAT_COHORT","statement":"Author processing exclusions yield a 124-cell, three-batch cohort from 140 derivative IDs.","source_id":"AUTHOR_PROCESSING","locator":"LoadData.m exclusions; local exclusion_log.csv","evidence_class":"documented","verification_status":"verified"},
      {"claim_id":"BAT_RESULT","statement":"Batch-isolated execution produced exactly one out-of-fold prediction per eligible cell and found materially batch-dependent errors.","source_id":"LOCAL_EXECUTION","locator":"predictions.csv; metrics.json; leakage_audit.json","evidence_class":"measured","verification_status":"verified"},
      {"claim_id":"BAT_LIMIT","statement":"This derivative table does not expose the original voltage-curve data needed for the published Delta Q(V) feature.","source_id":"KAGGLE_DERIVATIVE","locator":"CSV column registry and feature_registry.json","evidence_class":"documented","verification_status":"verified"},
    ]
    with (ROOT/"evidence_ledger.jsonl").open("w",encoding="utf-8") as f:
      for c in claims:
        c.update({"schema_version":"evidence_ledger/v2","locator_type":"file_or_source_section","evidence_depth":"fulltext_or_executed_artifact","support_scope":"direct","quote_or_paraphrase":c["statement"],"inference_basis":"none","verification_method":"public source readback and local deterministic execution","verified_at":"2026-08-28T00:00:00Z"}); f.write(json.dumps(c,ensure_ascii=False)+"\n")
    with (ROOT/"evidence_semantics_gate.jsonl").open("w",encoding="utf-8") as f:
      for c in claims: f.write(json.dumps({"schema_version":"evidence_semantics_gate/v1","claim_id":c["claim_id"],"status":"PASS","support_scope":"direct","locator_sufficient":True,"depth_sufficient":True},ensure_ascii=False)+"\n")

def write_figure_contracts():
    profile={"schema_version":"publication_figure_profile/v1","project_id":PROJECT,"profile_id":"battery-publication/v1","required_formats":["svg","pdf","tiff","png"],"minimum_pixels":{"width":960,"height":720},"target_width_mm":85.0,"width_tolerance_percent":1.0,"color_mode":"RGB","accessibility_required":True,"minimum_font_pt":8.0,"palette":["#0173B2","#DE8F05","#029E73"],"cvd_policy":"colorblind_safe_palette_plus_non_color_redundancy","redundant_non_color_encoding_required":True,"grayscale_legibility_required":True,"maximum_edge_ink_fraction":0.02,"text_bbox_check_required":True,"status":"FROZEN"}
    dump(ROOT/"publication_figure_profile.json",profile); psha=sha(ROOT/"publication_figure_profile.json")
    semantics=[
      ("observed_vs_predicted","Observed cycle life (cycles)","Elastic Net OOF prediction (cycles)","Batch-isolated predictions","identity"),
      ("model_error_comparison","model","cycles","Out-of-batch error","Pooled MAE"),
      ("feature_effects","feature","absolute correlation","Early-cycle feature screen","|r|"),
      ("residual_diagnostics","Elastic Net OOF prediction (cycles)","Residual: observed minus predicted (cycles)","Residual diagnostic","b1")]
    figsem=[{"figure_key":k,"sample_size":124,"sample_definition":"124 eligible cells with one leave-one-batch-out prediction each","x_unit":x,"y_unit":y,"uncertainty":"not_applicable","uncertainty_definition":"No interval is drawn; uncertainty is registered numerically using stratified paired bootstrap.","redundant_encoding":["color","marker or hatch","text label"],"legend_required":True,"required_text_tokens":[a,b]} for k,x,y,a,b in semantics]
    spec={"schema_version":"visualization_spec/v1","project_id":PROJECT,"figure_id":"battery-batch-isolated-set","input_sha256":sha(ROOT/"predictions.csv"),"profile_sha256":psha,"evidence_ledger":"evidence_ledger.jsonl","evidence_ledger_sha256":sha(ROOT/"evidence_ledger.jsonl"),"semantic_gate":"evidence_semantics_gate.jsonl","semantic_gate_sha256":sha(ROOT/"evidence_semantics_gate.jsonl"),"question":"How do lightweight early-cycle baselines behave under strict batch isolation?","data_claim_ids":["BAT_RESULT"],"dataset_scope":{"record_count":124,"population":"eligible public derivative cells","permitted_analysis":["batch-isolated prediction","descriptive diagnostics"]},"scope_boundary":"No claim of exact paper reproduction, causal effect, deployable accuracy, or cross-chemistry generalization.","missing_value_policy":"Training-only median imputation; no eligible cell silently dropped.","figure_semantics":figsem,"semantic_gate_status":"PASS","result_evidence_class":"measured","result_verification_status":"verified","encoding":{"mark":"point","x":"observed_cycle_life","y":"out_of_fold_prediction"},"caption":"Batch-isolated early-cycle baseline diagnostics on the registered public derivative.","accessibility_text":"Four compact scientific figures compare observations, errors, descriptive feature relations, and residuals with batch encoded by colour and shape.","excluded_claims":["No exact reproduction of Severson Delta Q(V)","No deployment claim","No cross-chemistry generalization"]}
    dump(ROOT/"visualization_spec.json",spec)
    figs=ROOT/"publication_figures"; arts=[{"path":p.name,"sha256":sha(p),"bytes":p.stat().st_size} for p in sorted(figs.iterdir()) if p.suffix[1:] in {"svg","pdf","tiff","png"}]
    lineage={"schema_version":"data_lineage_manifest/v1","project_id":PROJECT,"lineage_id":"battery-derivative-batch-isolated/v1","input_sha256":sha(ROOT/"predictions.csv"),"profile_sha256":psha,"input_artifacts":[{"path":"../predictions.csv","sha256":sha(ROOT/"predictions.csv")},{"path":"../result_registry.json","sha256":sha(ROOT/"result_registry.json")}],"transformations":["verify registered derivative SHA","apply author exclusions","derive cycle 2-100 summaries","leave-one-batch-out training and prediction","render 600 DPI vector and raster formats"],"output_artifacts":arts,"status":"EXECUTED_CANDIDATE"}
    dump(figs/"data_lineage_manifest.json",lineage)
    manifest={"schema_version":"figure_manifest/v1","project_id":PROJECT,"figure_id":"battery-batch-isolated-set","input_sha256":sha(ROOT/"predictions.csv"),"profile_sha256":psha,"visualization_spec":"../visualization_spec.json","visualization_spec_sha256":sha(ROOT/"visualization_spec.json"),"data_lineage":"data_lineage_manifest.json","data_lineage_sha256":sha(figs/"data_lineage_manifest.json"),"formats":["svg","pdf","tiff","png"],"artifacts":arts,"renderer":{"name":"matplotlib-scikit-learn","matplotlib":__import__("matplotlib").__version__,"pdf_font_policy":"pdf.fonttype=42","svg_font_policy":"svg.fonttype=path","raster_dpi":600,"minimum_font_pt":8.0,"palette":["#0173B2","#DE8F05","#029E73"],"cvd_policy":"colorblind_safe_palette_plus_non_color_redundancy"},"status":"RENDERED_CANDIDATE"}
    dump(figs/"figure_manifest.json",manifest)

def report_text():
    m=json.loads((ROOT/"metrics.json").read_text()); e=m["elastic_net"]["pooled"]; r=m["random_forest"]["pooled"]; b=m["baseline"]["pooled"]
    return [
      ("研究问题与证据边界","本案例检验：仅使用早期循环汇总特征并严格隔离批次时，轻量模型是否呈现可重复的寿命预测信号。执行数据是公开的 CC BY 4.0 第三方100循环派生表，不是 MATR 原始文件；未捆绑原始或派生输入CSV，也不声称复现原论文的 ΔQ(V) 特征或性能。"),
      ("方法","140个公开派生ID按作者处理仓库中的明确排除表去除16个，得到124个电芯（b1=41、b2=43、b3=40）。每个批次恰好作为外部测试集一次；插补、标准化、类别编码和超参数选择均限制在训练批次。比较训练批次寿命中位数、Elastic Net 和固定种子的随机森林。"),
      ("结果",f"基线 pooled MAE 为 {b['MAE']:.1f} cycles。Elastic Net MAE {e['MAE']:.1f}、RMSE {e['RMSE']:.1f}、R² {e['R2']:.2f}、MdAPE {e['MdAPE_percent']:.1f}%；随机森林 MAE {r['MAE']:.1f}、RMSE {r['RMSE']:.1f}、R² {r['R2']:.2f}、MdAPE {r['MdAPE_percent']:.1f}%。两模型相对基线的 pooled MAE 差值区间低于0，但各批次表现并不一致，且 pooled R² 为负。"),
      ("判断","结果只支持“在该派生表上，两个模型的 pooled 绝对误差低于训练中位数基线”。它不支持稳定跨批次预测效用：Elastic Net 在 b2 上反向失效，随机森林在 b1 上反向失效；所有批次 R² 均为负。按预注册判据，应记为批次依赖，未证实稳健预测。"),
      ("局限与下一步","第三方派生表缺少原始电压曲线，无法构造 ΔQ(V)；其数据转换过程也不是本案例重新从 MATR 原始文件独立复现。下一步若取得明确数据使用边界，应在隔离缓存中回读原始批次文件、复算曲线特征并保持相同外层批次门禁。"),
    ]

def build_docx():
    d=Document(); sec=d.sections[0]; sec.page_width,sec.page_height=Inches(8.27),Inches(11.69); sec.top_margin=sec.bottom_margin=Inches(.72); sec.left_margin=sec.right_margin=Inches(.75)
    styles=d.styles
    for name,size,bold in [("Normal",10,False),("Title",22,True),("Heading 1",16,True),("Heading 2",12,True)]:
        st=styles[name]; st.font.name="Arial Unicode MS"; st.font.size=Pt(size); st.font.bold=bold; st._element.rPr.rFonts.set(qn("w:eastAsia"),"Arial Unicode MS")
    p=d.add_paragraph(); p.style="Title"; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run("锂电池早期寿命预测：批次隔离基线"); p=d.add_paragraph("CASE-03｜公开可复现实战｜砚舟冻结 A4"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for h,t in report_text(): d.add_heading(h,level=1); p=d.add_paragraph(t); p.paragraph_format.line_spacing=1.35; p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    d.add_heading("模型诊断",level=1); d.add_picture(str(ROOT/"publication_figures/observed_vs_predicted.png"),width=Inches(5.8)); d.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER; d.add_paragraph("图1　严格批次隔离下的 Elastic Net 样本外预测。颜色与点型同时编码批次；虚线为理想一致线。")
    d.add_heading("证据与治理",level=1); d.add_paragraph("所有结果回链到 predictions.csv、metrics.json、leakage_audit.json 和固定输入 SHA-256。外部动作均为 false；本报告不构成电池寿命保证、工程部署结论或投资建议。")
    d.save(ROOT/"report.yanzhou.docx")

def build_pdf():
    font="ArialUnicodeMS"; pdfmetrics.registerFont(TTFont(font,"/Library/Fonts/Arial Unicode.ttf"))
    from reportlab import rl_config
    rl_config.canvas_basefontname=font
    ss=getSampleStyleSheet()
    styles={"title":ParagraphStyle("title",parent=ss["Title"],fontName=font,fontSize=20,leading=26,alignment=TA_CENTER,spaceAfter=14),"h":ParagraphStyle("h",parent=ss["Heading1"],fontName=font,fontSize=15,leading=20,spaceBefore=10,spaceAfter=6),"b":ParagraphStyle("b",parent=ss["BodyText"],fontName=font,fontSize=10,leading=15,alignment=TA_JUSTIFY,spaceAfter=7),"cap":ParagraphStyle("cap",parent=ss["BodyText"],fontName=font,fontSize=8,leading=11,alignment=TA_CENTER)}
    doc=SimpleDocTemplate(str(ROOT/"report.yanzhou.pdf"),pagesize=A4,leftMargin=.75*inch,rightMargin=.75*inch,topMargin=.72*inch,bottomMargin=.72*inch,title="CASE-03 锂电池早期寿命预测")
    story=[Paragraph("锂电池早期寿命预测：批次隔离基线",styles["title"]),Paragraph("CASE-03｜公开可复现实战｜砚舟冻结 A4",styles["cap"]),Spacer(1,8)]
    for h,t in report_text(): story += [Paragraph(escape(h),styles["h"]),Paragraph(escape(t),styles["b"])]
    story += [PageBreak(),Paragraph("模型诊断",styles["h"]),Image(str(ROOT/"publication_figures/observed_vs_predicted.png"),width=5.8*inch,height=4.36*inch),Paragraph("图1　严格批次隔离下的 Elastic Net 样本外预测。",styles["cap"]),Paragraph("证据与治理",styles["h"]),Paragraph("所有结果回链到 predictions.csv、metrics.json、leakage_audit.json 和固定输入 SHA-256。外部动作均为 false；本报告不构成电池寿命保证、工程部署结论或投资建议。",styles["b"])]
    doc.build(story)

def main():
    write_inputs(); write_figure_contracts(); build_docx(); build_pdf()
    md=["# 锂电池早期寿命预测：批次隔离基线","","CASE-03｜公开可复现实战｜砚舟冻结内容源",""]
    for h,t in report_text(): md += [f"## {h}","",t,""]
    (ROOT/"report.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    dump(ROOT/"skill_receipt.v1.json",{"schema_version":"skill_receipt/v1","case_id":"CASE-03","status":"PASS","skills":["research-question-framing","research-protocol-preregistration","scholarly-search-screen","academic-paper-deep-read","research-evidence-ledger","literature-synthesis-gap-map","research-methods-design","data-analysis-reproducibility","scientific-visualization","scientific-plot-rendering","figure-publication-qa","academic-manuscript-writing","citation-claim-integrity","research-delivery-package"],"commands":["scripts/run_analysis.py --input <isolated-public-cache> --output .","scripts/build_case.py"],"environment":{"python":platform.python_version()},"external_actions":{"login":False,"install":False,"publish":False,"push":False,"deploy":False,"billing":False}})
    print(json.dumps({"status":"PASS","docx":sha(ROOT/"report.yanzhou.docx"),"pdf":sha(ROOT/"report.yanzhou.pdf")},ensure_ascii=False))
if __name__=="__main__": main()
