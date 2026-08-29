#!/usr/bin/env python3
"""Run the public, batch-isolated battery baseline without bundling source data."""
from __future__ import annotations

import argparse, hashlib, json, math, platform, re, sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import ElasticNet
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, ParameterGrid
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 20260828
EXCLUDED = {
    "b1c8", "b1c10", "b1c12", "b1c13", "b1c22",
    "b2c7", "b2c8", "b2c9", "b2c15", "b2c16",
    "b3c2", "b3c23", "b3c32", "b3c37", "b3c42", "b3c43",
}
EXPECTED_SHA256 = "b4844fb620a1b831f18a3b065d56a109e632c27c31fd0ebe6fa467ad5001296c"
PALETTE = ["#0173B2", "#DE8F05", "#029E73"]
MARKERS = {"b1": "o", "b2": "s", "b3": "^"}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def metrics(y, p):
    return {
        "n": int(len(y)), "MAE": float(mean_absolute_error(y, p)),
        "RMSE": float(math.sqrt(mean_squared_error(y, p))),
        "R2": float(r2_score(y, p)) if len(set(y)) > 1 else None,
        "MdAPE_percent": float(np.median(100 * np.abs(np.asarray(y)-np.asarray(p))/np.asarray(y))),
    }

def features(raw: pd.DataFrame):
    required = {"IR","QC","QD","Tavg","Tmin","Tmax","chargetime","cycle","battery_id","cycle_life","C1","Q1","C2"}
    if not required.issubset(raw.columns):
        raise ValueError("missing required columns: " + ",".join(sorted(required-set(raw.columns))))
    rows, registry, exclusions = [], [], []
    for bid, frame in raw.groupby("battery_id", sort=True):
        batch = bid[:2]
        if bid in EXCLUDED:
            exclusions.append({"battery_id":bid,"batch":batch,"reason":"author_processing_exclusion"}); continue
        f = frame[(frame.cycle >= 2) & (frame.cycle <= 100)].sort_values("cycle")
        if 2 not in set(f.cycle.astype(int)) or 100 not in set(f.cycle.astype(int)):
            exclusions.append({"battery_id":bid,"batch":batch,"reason":"missing_cycle_2_or_100"}); continue
        def at(col, cyc): return float(f.loc[f.cycle.astype(int)==cyc, col].iloc[0])
        def slope(col): return float(np.polyfit(f.cycle, f[col], 1)[0])
        protocol = f"C1={f.C1.iloc[0]:g}|Q1={f.Q1.iloc[0]:g}|C2={f.C2.iloc[0]:g}"
        rows.append({
            "battery_id":bid,"batch":batch,"cycle_life":float(f.cycle_life.iloc[0]),"protocol":protocol,
            "qd_c2":at("QD",2),"qd_c100":at("QD",100),"qd_change":at("QD",100)-at("QD",2),"qd_slope":slope("QD"),
            "qc_c2":at("QC",2),"qc_change":at("QC",100)-at("QC",2),"ir_c2":at("IR",2),"ir_change":at("IR",100)-at("IR",2),
            "tavg_mean":float(f.Tavg.mean()),"tavg_slope":slope("Tavg"),"tmax_max":float(f.Tmax.max()),
            "chargetime_mean":float(f.chargetime.mean()),"chargetime_slope":slope("chargetime"),
            "log10_qd_diff_variance":float(np.log10(max(float(np.var(np.diff(f.QD), ddof=1)),1e-15))),
        })
        registry.append({"battery_id":bid,"batch":batch,"observed_cycles":int(len(f)),"first_cycle":int(f.cycle.min()),"last_cycle":int(f.cycle.max()),"eligible":True})
    return pd.DataFrame(rows), registry, exclusions

def make_model(kind, params):
    nums = ["qd_c2","qd_c100","qd_change","qd_slope","qc_c2","qc_change","ir_c2","ir_change","tavg_mean","tavg_slope","tmax_max","chargetime_mean","chargetime_slope","log10_qd_diff_variance"]
    pre = ColumnTransformer([
        ("num", Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())]), nums),
        ("cat", OneHotEncoder(handle_unknown="ignore"), ["protocol"]),
    ])
    est = ElasticNet(max_iter=50000, random_state=SEED, **params) if kind=="elastic_net" else RandomForestRegressor(random_state=SEED,n_jobs=1,**params)
    return Pipeline([("pre",pre),("model",est)])

def tune(kind, train):
    grid = ({"alpha":[0.01,0.1,1.0,10.0],"l1_ratio":[0.1,0.5,0.9]} if kind=="elastic_net" else {"n_estimators":[200],"max_depth":[3,None],"min_samples_leaf":[1,3]})
    groups=train.batch.to_numpy(); splits=min(2,len(set(groups))); cv=GroupKFold(n_splits=splits)
    best=None
    for params in ParameterGrid(grid):
        fold=[]
        for tr,va in cv.split(train,groups=groups):
            model=make_model(kind,params); model.fit(train.iloc[tr],np.log1p(train.cycle_life.iloc[tr])); pred=np.expm1(model.predict(train.iloc[va])); fold.append(mean_absolute_error(train.cycle_life.iloc[va],pred))
        score=float(np.mean(fold))
        if best is None or score<best[0]: best=(score,params)
    return best

def bootstrap(preds, model):
    rng=np.random.default_rng(SEED); diffs=[]; maes=[]
    for _ in range(2000):
        parts=[]
        for _,g in preds.groupby("batch"):
            parts.append(g.iloc[rng.integers(0,len(g),len(g))])
        s=pd.concat(parts)
        m=float(np.mean(np.abs(s.cycle_life-s[f"pred_{model}"]))); b=float(np.mean(np.abs(s.cycle_life-s.pred_baseline)))
        maes.append(m); diffs.append(m-b)
    return {"MAE_95CI":[float(x) for x in np.percentile(maes,[2.5,97.5])],"paired_MAE_minus_baseline_95CI":[float(x) for x in np.percentile(diffs,[2.5,97.5])]}

def render(fig, stem: Path):
    fig.set_size_inches(85/25.4, 64/25.4); fig.tight_layout(pad=.55)
    for ext in ("svg","pdf","tiff","png"):
        fig.savefig(stem.with_suffix("."+ext), dpi=600, bbox_inches=None, facecolor="white")
    svg=stem.with_suffix(".svg")
    value=svg.read_text(encoding="utf-8")
    insert=f"<title>{stem.name}</title><desc>Publication figure with redundant colour, marker or hatch, and text encoding.</desc>"
    value=re.sub(r"(<svg\b[^>]*>)",r"\1"+insert,value,count=1)
    svg.write_text(value,encoding="utf-8")
    plt.close(fig)

def make_figures(pred, feat, out):
    plt.rcParams.update({"font.size":8,"axes.titlesize":8,"axes.labelsize":8,"legend.fontsize":7,"xtick.labelsize":7,"ytick.labelsize":7,"pdf.fonttype":42,"svg.fonttype":"path"})
    fig,ax=plt.subplots();
    for i,b in enumerate(sorted(pred.batch.unique())):
        g=pred[pred.batch==b]; ax.scatter(g.cycle_life,g.pred_elastic_net,c=PALETTE[i],marker=MARKERS[b],s=18,label=f"{b} (n={len(g)})",edgecolor="white",linewidth=.3)
    lo=min(pred.cycle_life.min(),pred.pred_elastic_net.min()); hi=max(pred.cycle_life.max(),pred.pred_elastic_net.max()); ax.plot([lo,hi],[lo,hi],"k--",lw=.8,label="identity"); ax.set(xlabel="Observed cycle life (cycles)",ylabel="Elastic Net OOF prediction (cycles)",title=f"Batch-isolated predictions (n={len(pred)})"); ax.legend(frameon=False); render(fig,out/"observed_vs_predicted")
    fig,ax=plt.subplots(); models=["baseline","elastic_net","random_forest"]; x=np.arange(3); vals=[metrics(pred.cycle_life,pred[f"pred_{m}"])["MAE"] for m in models]; ax.bar(x,vals,color=PALETTE,edgecolor="black",hatch=["//","..","xx"]); ax.set_xticks(x,["Baseline","Elastic Net","Random Forest"]); ax.set(ylabel="Pooled MAE (cycles)",title=f"Out-of-batch error (n={len(pred)})"); [ax.text(i,v,f"{v:.0f}",ha="center",va="bottom",fontsize=7) for i,v in enumerate(vals)]; render(fig,out/"model_error_comparison")
    fig,ax=plt.subplots(); imp=[]
    for c in [x for x in feat.columns if x not in {"battery_id","batch","cycle_life","protocol"}]: imp.append((c,abs(feat[c].corr(feat.cycle_life))))
    imp=sorted(imp,key=lambda z:z[1])[-8:]; ax.barh([x[0] for x in imp],[x[1] for x in imp],color=PALETTE[2],edgecolor="black",hatch="//"); ax.set(xlabel="Absolute descriptive correlation |r|",title=f"Early-cycle feature screen (n={len(feat)})"); render(fig,out/"feature_effects")
    fig,ax=plt.subplots(); resid=pred.cycle_life-pred.pred_elastic_net
    for i,b in enumerate(sorted(pred.batch.unique())):
        g=pred[pred.batch==b]; r=g.cycle_life-g.pred_elastic_net; ax.scatter(g.pred_elastic_net,r,c=PALETTE[i],marker=MARKERS[b],s=18,label=f"{b} (n={len(g)})",edgecolor="white",linewidth=.3)
    ax.axhline(0,color="black",ls="--",lw=.8); ax.set(xlabel="Elastic Net OOF prediction (cycles)",ylabel="Residual: observed minus predicted (cycles)",title=f"Residual diagnostic (n={len(pred)})"); ax.legend(frameon=False); render(fig,out/"residual_diagnostics")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",type=Path,required=True); ap.add_argument("--output",type=Path,required=True); args=ap.parse_args()
    if sha(args.input)!=EXPECTED_SHA256: raise SystemExit("BLOCKED: input SHA-256 does not match registered public derivative")
    out=args.output; figs=out/"publication_figures"; figs.mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(args.input); feat,registry,exclusions=features(raw)
    if len(feat)!=124 or feat.groupby("batch").size().to_dict()!={"b1":41,"b2":43,"b3":40}: raise SystemExit("BLOCKED: authoritative cohort mismatch")
    predictions=[]; configs=[]
    for held in sorted(feat.batch.unique()):
        train=feat[feat.batch!=held]; test=feat[feat.batch==held]
        fold={"held_out_batch":held,"train_n":len(train),"test_n":len(test),"baseline_train_median":float(train.cycle_life.median())}
        fold["elastic_net_cv_mae"],fold["elastic_net_params"]=tune("elastic_net",train); fold["random_forest_cv_mae"],fold["random_forest_params"]=tune("random_forest",train)
        models={k:make_model(k,fold[k+"_params"]) for k in ("elastic_net","random_forest")}
        for model in models.values(): model.fit(train,np.log1p(train.cycle_life))
        for j,(_,row) in enumerate(test.iterrows()):
            predictions.append({"battery_id":row.battery_id,"batch":held,"cycle_life":row.cycle_life,"pred_baseline":fold["baseline_train_median"],"pred_elastic_net":float(np.expm1(models["elastic_net"].predict(test.iloc[[j]])[0])),"pred_random_forest":float(np.expm1(models["random_forest"].predict(test.iloc[[j]])[0]))})
        configs.append(fold)
    pred=pd.DataFrame(predictions).sort_values("battery_id")
    if len(pred)!=124 or pred.battery_id.nunique()!=124: raise SystemExit("BLOCKED: each eligible cell must have exactly one OOF prediction")
    all_metrics={m:{"pooled":metrics(pred.cycle_life,pred[f"pred_{m}"]),"by_batch":{b:metrics(g.cycle_life,g[f"pred_{m}"]) for b,g in pred.groupby("batch")}} for m in ("baseline","elastic_net","random_forest")}
    for m in ("elastic_net","random_forest"): all_metrics[m]["bootstrap"]=bootstrap(pred,m)
    feat.to_csv(out/"derived_features.csv",index=False); pred.to_csv(out/"predictions.csv",index=False); pd.DataFrame(registry).to_csv(out/"cell_registry.csv",index=False); pd.DataFrame(exclusions).to_csv(out/"exclusion_log.csv",index=False)
    dump(out/"model_config.json",{"seed":SEED,"outer_split":"leave-one-authoritative-batch-out","inner_split":"GroupKFold across remaining batches","target_transform":"log1p","folds":configs})
    dump(out/"metrics.json",all_metrics)
    dump(out/"leakage_audit.json",{"status":"PASS","unit":"cell","feature_cutoff_cycle":100,"post_cutoff_features":0,"random_cell_splits":0,"preprocessing_scope":"training folds only","oof_rows":len(pred),"unique_cells":pred.battery_id.nunique()})
    dump(out/"feature_registry.json",{"scope":"cycles 2 through 100","not_available":["Delta Q(V) curve features"],"features":[c for c in feat.columns if c not in {"battery_id","batch","cycle_life"}]})
    make_figures(pred,feat,figs)
    artifacts=[]
    for p in sorted(figs.iterdir()):
        if p.suffix.lower() in {".svg",".pdf",".tiff",".png"}: artifacts.append({"path":p.name,"sha256":sha(p),"bytes":p.stat().st_size})
    dump(out/"analysis_record.json",{"schema_version":"case_analysis_record/v1","status":"PASS","input_sha256":sha(args.input),"rows":len(raw),"eligible_cells":len(feat),"excluded_cells":len(exclusions),"environment":{"python":platform.python_version(),"pandas":pd.__version__,"numpy":np.__version__,"sklearn":sklearn.__version__,"matplotlib":matplotlib.__version__}})
    dump(out/"result_registry.json",{"schema_version":"case_result_registry/v1","status":"PASS","metrics_sha256":sha(out/"metrics.json"),"predictions_sha256":sha(out/"predictions.csv"),"leakage_audit_sha256":sha(out/"leakage_audit.json")})
    print(json.dumps({"status":"PASS","eligible_cells":len(feat),"artifacts":len(artifacts),"input_sha256":sha(args.input)},ensure_ascii=False))

if __name__=="__main__": main()
