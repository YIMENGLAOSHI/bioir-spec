# experiments/cross-species-transfer — 论文 1 分层基线骨架

状态：**评估骨架已建，真实数据未接入**。合成 fixture（240 条 / 40 家族，种子 20261224）。

## 里面有什么

| 文件 | 职责 |
|---|---|
| `fixtures.py` | 确定性合成数据。三种家族机制：上下文主导（seq_sim 为纯噪声）/ 序列主导 / 混合——让"逐层对照"在管线层可检验 |
| `splits.py` | 防泄漏分组切分：按家族整组划分（`group_split`）+ 分支级外部留出（`branch_external_split`）+ `check_leakage` 守卫 |
| `baselines.py` | 三层零依赖基线：L1 序列 / L2 同源 / L3 全上下文（纯 Python 逻辑回归） |
| `evaluate.py` | 家族级 + 三分支留出全部跑一遍，写 `results/latest.json`，带 **`fixture_only: true` 戳** |
| `tests/test_leakage.py` | 4 项：干净切分、**故意泄漏必须被抓住**（负向对照）、分支留出、确定性 |

```bash
python evaluate.py                  # 机读结果 + Δ(L3−L1) / Δ(L3−L2)
python -m pytest tests/test_leakage.py -q   # 4 passed
```

## 三条诚实边界

1. **fixture 上的 Δ 值是构造出来的**：fixtures.py 故意让约 1/3 家族的标签只取决于上下文特征，
   L3 在这些家族上必然胜出。真实数据上是否复现正是论文 1 的问题，本骨架只提供提问的机器。
2. **fixture 现象要防误读**：L2（同源单特征）的错误迁移率 = 0.000，因为 ortholog 标志与标签
   在 fixture 里相关。这展示的是 err_transfer 指标需要按特征构造解读，不是同源基线的真实性质。
3. **零依赖**：训练与评估只用标准库（random/json/os），无 sklearn/numpy——与仓内
   `bioir_check.py`/`utterance_check.py` 的零依赖纪律一致；CI 的依赖断言步骤同样覆盖本目录。

## 真实数据接入时的替换点（第 3–4 月路线）

- `fixtures.build()` → NCBI Gene / UniProt 适配器（`training/sources.json` 已登记许可；
  OMA 不可再分发，只取数即用不落盘）。
- 特征构造层（`seq_sim/expr_cons/regw_cons`）→ 真实序列比对 / 表达谱 / 调控网络数据。
- 训练逻辑（`fit_logistic`）不动；`splits.py` 与泄漏守卫原样保留。
