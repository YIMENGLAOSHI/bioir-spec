# Model Card — bioir-training/0.1 pilot

## 模型

| 项 | 内容 |
|---|---|
| 类型 | 多项朴素贝叶斯（纯 Python，Laplace 平滑） |
| 任务 | 从语用话语内容预测 `register`（lab_notebook / claim / exchange / review / model_card） |
| 特征 | `predicate.text` 词袋 + `subject.symbol/family` + `evidential.level/source` + `audience` |
| 训练规模 | 190 条话语（合成） |
| 验证规模 | 50 条话语（合成，按 gene_id 分组，无泄漏） |
| 随机种子 | 20261224 |
| 依赖 | 无第三方依赖 |

## 数据

- **合成数据**，240 条记录，4 个 taxon × 5 个 purpose，各 48 条。
- 由 `training/make_synthetic.py` 生成；`is_synthetic: true`，许可 CC0。
- 不代表真实基因，不包含真实序列、真实表达或真实临床数据。
- 记录先经 `synthesize.py` 变成 v0.3 语用话语，再进训练集；每一条都通过 `grammar/v0.3` 校验。

## 指标

| 指标 | 值 |
|---|---|
| 验证集准确率 | 1.0000 |
| 每类 Precision / Recall / F1 | 1.000 / 1.000 / 1.000（每类 n=10） |

**如何解读**：合成模板高度可分（每个体裁的措辞、证据来源、受众都不同），1.0000 只说明管线与语法映射是通的，
**不说明模型学到了生物学**，也不说明真实数据上可用。真实数据上准确率会显著下降。

## 局限

- 合成数据；没有真实基因数据。
- 只覆盖 5 个体裁；`regulatory` / `correction` 未进入试点。
- 词袋特征；不理解语义、时序或同源关系。
- 没有外部验证；证据等级最高 `executed` / `machine_checked`。
- 没有做校准、不确定性或 subgroup 评测。
- 训练/验证切分按 purpose 分组，但同一模板的措辞仍可能泄漏；真实数据需要按 taxon / 来源分层。

## 预期用途

- 语法与管线冒烟测试：验证「记录 → 语用话语 → 体裁分类」可复现。
- 不用于：基因功能预测、临床决策、跨物种结论、任何生物学声称。

## 复现

```bash
cd training
python3 make_synthetic.py
python3 build_dataset.py
python3 train_pilot.py
python3 -m unittest discover -s tests -v
```

`run_manifest.json` 记录行数、sha256、seed、许可与语法版本；`results/metrics.json` 记录指标与哈希。

## 证据等级

`generated` / `executed`（按 evidence-schema 五级量表）。未达 `machine_checked` 的独立外部验证，更未达 `externally_validated`。
本模型卡不构成生物学结论。
