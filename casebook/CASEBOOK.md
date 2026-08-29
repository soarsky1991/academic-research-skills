# ACADEMIC-SKILL-001 Casebook

本目录是现有 `academic-research-suite` 与 `public-patent-suite` 的公开、可复核案例层；它不是新的 Skill，也不替代任一套件的入口。每个案例都要保留问题、来源包、证据台账、语义门、矩阵、可视化 brief、报告和案例级回执的可追溯链。

## 固定边界


- 仅记录公开来源的元数据、定位、必要短摘录或释义及哈希；不打包论文、专利全文或任何登录态材料。
- `CASE-04` 始终是 `NON_LEGAL_RESEARCH`。它只能研究公开记录，状态固定为 `WAITING_FOR_HUMAN`，不得给出 FTO、侵权、有效性、可授权性或法律状态结论。
- 未公开专利正文、未公开权利要求草稿、企业机密、社交账号数据和发布队列均不属于案例输入。
- `CASE-03-battery` 是已真实执行的公开派生数据案例：124 个电芯、三批次 leave-one-batch-out、Elastic Net 与随机森林轻量基线；原始 MATR 和第三方输入 CSV 均不打包。`CASE-03-interface` 仅保留为未接入的空扩展接口。
- 砚舟 A4 文件使用冻结 profile v1；其 Markdown 是内容源，DOCX/PDF 是独立交付工件，均须经渲染检查后才可在案例回执中记为已检查。

## 运行

从 `casebook/` 运行：

```bash
python3 scripts/run_casebook.py --root .
python3 stress/run_stress.py --fixtures stress/fixtures
```

Runner 核对四案例结构、图形回执、来源哈希与 21 Skill 覆盖；stress runner 实际执行 S01–S32 的安全变异和拒绝/阻断断言。两者都不授予发布、法律结论或人工批准。

## 四个可查看案例

- `CASE-01-rag`：12 篇公开一手论文记录、证据矩阵、四张非数值技术路线图（四格式）及砚舟报告。
- `CASE-02-palmer`：引用固定 344 条 CC0 数据、342 条 complete-case 统计、16 个出版图工件和 FQ01–FQ12 回执。
- `CASE-03-battery`：公开 CC BY 4.0 派生表的真实批次隔离建模、124 条样本外预测、4 张模型诊断图及诚实负面结论。
- `CASE-04-pagerank-public-patent`：公开专利族、短权利要求释义、特征矩阵、风险表和来源映射；`WAITING_FOR_HUMAN` 不变。
