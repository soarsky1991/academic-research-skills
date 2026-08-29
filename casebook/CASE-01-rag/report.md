# 检索增强研究的公开证据链：从检索表征到出处评测

> 案例状态：公开研究候选工件。证据边界为论文着陆页元数据与摘要级释义；不保存全文、不复现实验，也不做性能排序。

## 研究语境

本案例用 12 篇公开一手论文建立一条可回读的研究链。BERT 与 T5 仅被登记为参数化模型语境（`C01-BERT-CONTEXT`、`C01-T5-CONTEXT`），它们不被误写为检索方法。RAG 的公开摘要将参数化记忆与检索到的非参数记忆并置（`C01-RAG-MEMORY`），为问题边界提供了最小的“模型内部知识与外部证据”区分。

## 约束与证据边界

所有结论必须回到 `evidence_ledger/v2` 的来源、定位和验证状态。DPR、REALM、RAG、ColBERT、FiD、KILT、Contriever、RETRO 与 Atlas 具有已回读的公开摘要级记录；ANCE 与 T5 只保留已记录的公开标识符，不能据此外推机制。数字化性能、参数规模、训练数据或实践优劣不进入本报告。

## 公开案例：方法分工而非排名

检索表征侧，DPR 将开放域问答中的检索描述为问题和段落的稠密表示（`C01-DPR-RETRIEVER`）；ColBERT 以标题与摘要级的“late interaction”记录补充一个不同的检索交互位置（`C01-COLBERT-LATE`）；Contriever 将无监督稠密检索与对比学习关联（`C01-CONTRIEVER-CONTRASTIVE`）。

外部证据接入侧，REALM 的摘要以潜在知识检索器扩展语言模型预训练（`C01-REALM-RETRIEVAL`），RETRO 记录从文档块检索并对自回归模型进行条件化（`C01-RETRO-EXTERNAL`），Atlas 的公开摘要则将检索增强模型放到少样本知识密集任务的研究范围内（`C01-ATLAS-FEWSHOT`）。

生成与可追溯侧，FiD 的可支持主张仅为“检索多个段落并以序列到序列模型组合证据”（`C01-FID-AGGREGATION`）；本案例明确拒绝“解码阶段机制”这一超出摘要合同的说法。KILT 的摘要将共享知识快照与出处评测并列（`C01-KILT-PROVENANCE`），因此这里的出处被视为评测口径，而不是系统自动可信的保证。

## 工程解释

这条链支持把研究设计拆成四个可审计问题：检索对象怎样表示、何时连接外部文本、生成器怎样接收已检索证据、以及输出如何保留可回读出处。它不支持把某一篇论文的局部设置直接推广为通用架构结论。任何实现选型都还需要目标语料、评测任务、版本和运行成本的独立证据。

## 验证路线

先检查 `source_packet.json` 与 `sources.jsonl` 的公开定位和访问日期，再逐条审阅 `evidence_ledger.jsonl`、`evidence_semantics_gate.jsonl` 与 `literature_matrix.csv`。可视化仅应表达来源角色和证据深度，不能暗示性能高低。砚舟 A4 DOCX/PDF 是此 Markdown 内容的冻结版式候选件，具体渲染检查记录留在案例回执中。
