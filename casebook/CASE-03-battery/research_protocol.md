# 预注册协议

- 单位：电芯；作者处理规则排除16个ID，预期124个。
- 特征截止：cycle 2–100；禁止使用100循环后字段。
- 外层：b1/b2/b3 leave-one-batch-out；内层：仅训练批次 GroupKFold。
- 模型：训练批次中位数、Elastic Net、Random Forest。
- 指标：MAE、RMSE、R²、MdAPE；按 batch 分层 paired bootstrap 2000次，seed=20260828。
- 判据：模型相对基线的 pooled MAE 差值95% CI低于0且各 held-out batch无明显反向失效，才支持稳定预测效用。
