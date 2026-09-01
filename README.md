# 学术研究证据链 Skill 套件

**把 21 项科研能力收敛为 2 个清晰入口：一个完成论文科研全流程，一个完成有边界的公开专利研究。**

[V2 中文说明](v2.0.0/README.md) · [V2 English](v2.0.0/README_EN.md) · [21→2 能力映射](v2.0.0/contracts/v1.1.0-to-v2.0.0-capability-map.json) · [安全政策](SECURITY.md)

## V2 推荐入口

- **17合1论文科研全流程神器：从选题到投稿**
  `research-evidence-workbench`：连接选题、检索、证据台账、方法与数据、科研图、论文、引文核查、审稿回复和成果交付。
- **4合1公开专利研究神器：从检索到风险对比**
  `public-patent-evidence-workbench`：连接公开专利同族、已公开权利要求拆解、现有技术对比和人工选题门；仅限 `NON_LEGAL_RESEARCH`。

V1.1.0 的 21 个独立 Skill 继续作为兼容模块保留，不删除、不改名、不覆盖。渠道是否已发布、审核或公开可下载，以对应平台和 [GitHub Releases](https://github.com/soarsky1991/academic-research-skills/releases) 的实际回读为准；本地 PASS 不等于平台上线。

[V1 能力目录](docs/SKILL-CATALOG.md) · [四案例](casebook/CASEBOOK.md)

## 3 分钟验证

```bash
python3 -B conformance/scripts/validate_suite.py .
python3 -B casebook/scripts/run_casebook.py --root casebook
python3 -B casebook/stress/run_stress.py --fixtures casebook/stress/fixtures
```

命令必须在真实环境退出 0 才能记录 PASS；依赖或运行时不可用统一记录为 `NOT_VERIFIED`。

## 一条完整研究链

```text
研究问题 → 协议 → 检索筛选 → 深读 → 证据台账 → 文献综合
       → 方法设计 → 可复现分析 → 科学图 → 写作与引用审计 → 交付
```

- `academic-research-suite`：17 个学术研究 Skill。
- `public-patent-suite`：4 个仅处理公开专利记录与已公开权利要求的 Skill。
- `conformance`：合同、验证器和反虚构/隐私门禁，不是 Skill。
- `casebook`：四个公开、可检查的案例与 32 个安全压力场景。

## 四个公开案例

| 案例 | 主要证明 | 边界 |
|---|---|---|
| RAG / DPR / FiD | 公开论文证据链、文献矩阵、技术路线图、砚舟报告 | 不跨论文口径硬排名 |
| Palmer Penguins | CC0 数据、确定性分析、四图四格式、FQ01–FQ12 | 不升级为因果结论 |
| 锂电池寿命预测 | 批次隔离、泄漏审计、模型比较与误差图 | 不声称复现原论文完整 delta-Q 管线 |
| PageRank 公开专利 | 家族、公开权利要求原子、特征矩阵、风险表 | `NON_LEGAL_RESEARCH`，选题门未批准 |

## 图表质量

可移植核心输出 SVG、PDF、TIFF 和 PNG，并用独立 QA 检查尺寸、字体、DPI、文字、裁切、图例、可访问性与来源哈希。它不声称等同 Origin；原生 `.opj/.opju` 只有在授权的 Origin 运行时实际生成并重开后才能标记 PASS。

## 免费与商业增强

Community 套件完整开源，安全、证据和隐私门禁不会被放进付费墙。

计划中的 Pro 能力是项目级托管交付审计：每次一个项目，最多 30 个来源、12 张图和 30 页报告，候选价格 CNY 19.90。企业身份、微信商户绑定、X402、数据删除和真实支付尚未验证，因此当前保持 `BLOCKED_GATE`，不是已开通服务。

## 专利与隐私边界

允许：公开学术来源、公开专利记录与已公开权利要求、用户明确授权且已脱敏材料。

拒绝：企业机密、私人专利案件、未公开专利正文、未公开权利要求、账号数据、凭据和发布队列。公开专利输出不构成 FTO、可授权性、有效性、侵权或法律意见。

## 安装

将需要的 Skill 目录复制到 Agent 的 Skill 目录，或使用未来经签名验证的 GitHub Release / SkillHub 包。不要安装整个旧单体，也不要覆盖已有用户 Skill。详细步骤见各包安装文档。

## 许可

核心套件采用 [Apache License 2.0](LICENSE)。公开数据、可选库和来源标识的归属见各包 `THIRD_PARTY_NOTICES.md`。仓库不捆绑论文全文、专利全文、字体、依赖或凭据。
