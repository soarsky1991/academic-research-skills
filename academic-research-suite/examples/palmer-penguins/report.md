# Palmer Penguins 离线可复现小样例

> 状态：`READY_FOR_HUMAN_REVIEW`（分析结果已用同一离线脚本复算；交付格式验收由独立记录承担）

本样例使用 CC0 公开 Palmer Penguins 数据的固定五行 Adelie 子集。`analyze_subset.py` 仅依赖 Python 标准库；它对无缺失的五行记录计算得到平均喙长 38.98 mm、平均体重 3580.0 g（`PENGUINS_SUBSET_RESULT`）。

这些数值只描述该提交的五行输入，不能用于任何种群、物种差异、预测或因果结论。图表若生成，必须保留 `n=5`、输入哈希和这一限制。

该 Markdown 内容按砚舟 A4 冻结 profile v1 的边界准备；若交付为正式文档，其字体、版式与渲染仅能依据独立交付记录验收，本内容稿不作替代声明。
