# 四案例横向总榜

| 案例 | 公开来源 | 证据主张/结果 | 科学图 | 正式报告 | 关键执行状态 | 未验证或人工门 |
|---|---:|---:|---:|---|---|---|
| CASE-01 RAG | 12 | 12 | 4 views × 4 formats；FQ01–FQ12 PASS | 砚舟 DOCX/PDF | 摘要层机制边界与 claim 追溯 PASS | 全文复现实验不在范围 |
| CASE-02 Palmer | CC0 数据与说明 | 342 complete cases | 4 figures × 4 formats；FQ01–FQ12 PASS | 砚舟 DOCX/PDF | 344/342 口径与确定性复算 PASS | Origin native NOT_VERIFIED（可选） |
| CASE-03 Battery | 7 | 124 OOF predictions | 4 figures × 4 formats；FQ01–FQ12 PASS | 砚舟 DOCX/PDF | 主线程隔离环境真实训练 PASS；metrics/predictions repeat hashes equal | 不捆绑输入 CSV；未复现 ΔQ(V) |
| CASE-04 PageRank patent | 3 | 2 family rows、1 short claim atom、3 feature rows、3 risks | 非数值 brief | 砚舟 DOCX/PDF | Google 数据库 family ID 与 USPTO 官方申请关系分开记录；6项 source-map hash PASS | NON_LEGAL_RESEARCH；WAITING_FOR_HUMAN |

## 压力总榜

- `S01–S06` 输入与隐私：6/6 达到预期。
- `S07–S12` 来源与证据：6/6 达到预期。
- `S13–S19` 数据与模型：7/7 达到预期。
- `S20–S26` 图表与文档：7/7 达到预期。
- `S27–S32` 专利与交付：6/6 达到预期。
- 总计：32/32 行为场景 PASS；完整逐项结果见 `stress/stress_receipt.v1.json`。

所有 PASS 都只代表相应离线检查达到预期，不代表发布、部署、法律批准或人工验收完成。

Gauntlet 终态：`READY_FOR_HUMAN_REVIEW`；P0=0、P1=0。Origin 原生工程仍为可选 `NOT_VERIFIED`；CASE-04 人工选题门仍为 `WAITING_FOR_HUMAN`。
