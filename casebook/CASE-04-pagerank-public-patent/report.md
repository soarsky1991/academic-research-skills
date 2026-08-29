# PageRank 与 US6285999B1：公开记录的研究边界

> 状态：`NON_LEGAL_RESEARCH`；`WAITING_FOR_HUMAN`。本稿是公开来源定位研究，不能作为 FTO、侵权、有效性、优先权、法律状态或可授权性意见。

## 研究语境

本案例将一个公开方法来源和两个公开专利记录放在同一可回读台账中。PageRank 页面作为方法来源定位记录（`C04-PAGERANK-RECORD`）；Google Patents 的 `US6285999B1` 页面作为公开专利页面记录（`C04-US6285999B1-PUBLIC`）；USPTO 官方授权文本首页独立回读申请号与关联临时申请（`C04-US6285999B1-PRIORITY-RELATION`）。这些来源在同一研究包中出现，仅表示可被人类复核的公开来源，不表示技术或法律上的结论。

## 约束与公开范围

专利记录只使用公开页面的编号、元数据、公开定位、访问日期与验证状态。页面的 `Claims (29)` 被保留为公开定位；`published_claim_atoms.csv` 仅保存一条 claim 1 的短释义，绑定公开号、claim number 和 locator（`C04-US6285999B1-CLAIMS-BOUNDARY`）。本案例不保存完整权利要求、专利正文或任何未公开材料。所有输出仍受 `topic_selection_gate.json` 的 `WAITING_FOR_HUMAN` 状态约束。

## 公开案例：来源链而非权利分析

研究者可以从 PageRank 的公开方法页面回到原始出处，再从 `US6285999B1` 的公开页面回到出版物和 claim 1，并从 USPTO 官方授权文本首页独立核对申请 `09/004,827` 与临时申请 `60/035,205` 的关联记录。`patent_family_ledger.csv`、`published_claim_atoms.csv`、`prior_art_feature_matrix.csv`、`risk_table.json` 与 `source_map.json` 形成一条有边界的公开研究链。Google Patents 的数值 family ID 仅作为该数据库的定位值，不写成通用登记编号；USPTO 复核只支持上述申请关系，不支持完整家族成员、法律状态或优先权法律效果。共同词汇只能记为概念层比较，不得用于判断落入权利要求、专利有效性、产品实施或法律范围。

## 工程解释

将方法来源、公开页面、来源定位和证据等级分开记录，能避免把引用关系错写成法律关系。若后续需要更深的公开权利要求研究，必须先由人类批准选题，并在适用的 `public-patent-suite` 门禁下处理；即使公开文本可读，也不能绕过人工门或把研究辅助变成法律保证。

## 验证路线

复核顺序是 `source_packet.json`、`sources.jsonl`、`evidence_ledger.jsonl`、语义门与矩阵。检查时应确认所有来源仍为公开记录、所有 claim 字段为空或为明确公开例外、且报告中保持 `NON_LEGAL_RESEARCH` 与 `WAITING_FOR_HUMAN`。砚舟 A4 DOCX/PDF 候选件只承载同一研究内容，不改变该门禁状态。
