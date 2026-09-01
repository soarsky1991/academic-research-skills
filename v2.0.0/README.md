# Academic Research Skills V2

V2 将 21 个兼容能力模块收敛为两个自足、可移植的推荐入口。V1.1.0
继续保留，不删除、不覆盖，也不要求用户先安装旧模块。

## 推荐入口

### 17合1论文科研全流程神器：从选题到投稿

`research-evidence-workbench`

把研究问题澄清、公开来源检索、深读与证据台账、方法和数据分析、
科学图、论文写作、引文核查、审稿回复及成果交付连接成一条可审计
工作流。它不替代作者、导师或伦理审批，也不保证发表。

### 4合1公开专利研究神器：从检索到风险对比

`public-patent-evidence-workbench`

处理公开专利记录、同族关系、已公开权利要求拆解、现有技术特征对比
和人类选题门。它仅提供 `NON_LEGAL_RESEARCH`，不输出 FTO、侵权、
有效性、可授权性或法律保证。

## 可检查内容

- 21 项旧能力到两个入口的唯一映射；
- RAG、Palmer Penguins、公开电池寿命数据和 PageRank 公开专利案例；
- 来源、定位、访问日期、证据等级和验证状态；
- 科研图与正式报告的独立质量检查；
- 32 个安全场景和 12 个商业边界场景。

## 安装与验证

分别解压所需 Skill ZIP，将单个 Skill 目录放入兼容 Agent 的 Skill
目录。每个包都在根目录包含 `SKILL.md`、`agents/openai.yaml`、
`LICENSE` 和 `NOTICE`。

SkillHub 团队上传包不内嵌 PNG/JPG；封面和图标由平台表单单独上传，
并在包内渠道元数据中保存对应 SHA-256。RED 与 GitHub Release 包保留
登记过的视觉资产，渠道间核心语义哈希保持一致。

在 Release 资产目录中运行：

```bash
sha256sum -c SHA256SUMS
```

只有实际执行并退出 0 的检查才能标记 PASS。Origin 原生工程、未安装
的可选运行时、平台发布和收费能力继续保持各自的 `NOT_VERIFIED` 或
门禁状态。

## 当前边界

本文件描述的是本地 Release 候选，不表示 GitHub Release、SkillHub、
RED Skill 或 SkillPay 已发布、审核通过、启用或收费。专利写作门仍为
`WAITING_FOR_HUMAN`；Pro 模式仍为
`BLOCKED_GATE_WAITING_GROWTH_AND_RUNTIME`。
