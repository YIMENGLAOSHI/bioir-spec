# bioir-training / 0.1 — 基因语言训练试点

一句话：把**合成**基因记录变成 v0.3 语用话语，再用一个小模型学习「话语 → 体裁」的映射。
这是一个**管线与语法试点**，不是大规模训练，也不是生物学结论。

## 为什么不是"大规模"

本机没有 GPU（2 核 / 4 GB 内存），网络也不适合拉取全量基因库；更重要的是，真实基因数据有许可边界：
`OMA` 是 research-use only，`TCGA` 是受控访问，不能进公开训练集。所以本轮只做**可复现的小规模试点**，
把管线、许可门禁、语法层和模型卡片跑通；真实数据与大规模训练需要另外的算力与逐源授权。

## 管线

```
sources.json（许可门禁，default deny）
        │
        ▼
make_synthetic.py ──▶ data/synthetic_genes.jsonl（240 条，明确标注 synthetic）
        │
        ▼
synthesize.py ──▶ v0.3 语用话语（record → utterance）
        │            8 个语用范畴：体裁/意图/时间/证据/承诺/指示/受众/修复
        ▼
build_dataset.py ──▶ train 190 / val 50（按 purpose 分组，gene_id 不泄漏）
        │
        ▼
train_pilot.py ──▶ 朴素贝叶斯（纯 Python）→ model.json + results/metrics.json
        │
        ▼
run_manifest.json（行数、sha256、seed、许可、语法版本）
```

关键点：**不是把原始字段直接塞进模型**。先让记录"说话"——谁、在什么时候、为了什么、凭什么、对谁、说了什么——
再训练。这样模型学的是语法映射，不是字段拼接。

## 命令

```bash
cd training
python3 make_synthetic.py
python3 build_dataset.py
python3 train_pilot.py
python3 -m unittest discover -s tests -v
```

零第三方依赖，只用标准库。

## 实测（2026-12-24）

| 项 | 值 |
|---|---|
| 合成记录 | 240（4 taxon × 5 purpose，各 48） |
| 许可门禁 | kept 240 / denied 0 / invalid 0 |
| 切分 | train 190 / val 50（按 purpose 分组，gene_id 不泄漏） |
| 模型 | 多项朴素贝叶斯，Laplace 平滑，纯 Python |
| 任务 | 从话语内容预测 `register`（5 类） |
| 验证集准确率 | **1.0000**（每类 P/R/F1 均为 1.000，n=10） |
| 测试 | 5/5 通过 |

**必须正确解读这个 1.0000**：合成模板是高度可分的（每个体裁的措辞、证据来源、受众都不同），
所以这是一个**管线冒烟测试**，不是"模型学会了生物学"。真实数据上准确率会低得多，也可能根本不可学。
模型卡片里写明了这一点。

## 许可门禁

| 源 | 许可 | 是否允许进训练集 | 说明 |
|---|---|---|---|
| `ncbi_gene` | public domain | 是 | 需注明 NCBI |
| `uniprot` | CC BY 4.0 | 是 | 需注明 UniProt / CC BY |
| `ensembl` | EMBL-EBI terms | 是（不可再分发） | 只做特征提取，不复制原数据 |
| `oma_orthologs` | research use only | **否** | 不得再分发，也不得作为可对外发布的训练集 |
| `tcga` | controlled access | **否** | 患者级数据不得进入公开训练集 |
| `synthetic` | CC0 | 是 | 本试点唯一使用的源 |

未登记的源一律拒绝（default deny）。这不是法律意见，只是工程上的保守边界。

## 扩展到真实数据 / 大规模

1. **算力**：GPU 训练、流式读取、分片与检查点；本机不具备。
2. **数据**：逐源过 `license_gate.py`；只抽取允许的字段，不复制受限原数据；保留来源、版本、哈希。
3. **语法**：用 `grammar/v0.3` 的 schema 校验每一条话语；不合格的不进训练集。
4. **评测**：真实数据上按 taxon / purpose 分层评测，报告 per-class 指标与失败案例，不外推。
5. **证据等级**：训练结果最多到 `executed` / `machine_checked`；没有外部验证就不能声称 `externally_validated`。

## 文件

```
training/
├── README.md
├── MODEL_CARD.md
├── sources.json                 许可登记（default deny）
├── license_gate.py              许可门禁
├── make_synthetic.py            合成记录
├── synthesize.py                记录 → v0.3 话语
├── build_dataset.py             门禁 → 话语 → 切分 → manifest
├── train_pilot.py               朴素贝叶斯试点
├── run_manifest.json            行数 / sha256 / seed / 许可
├── model.json                   训练产物
├── results/metrics.json         指标
├── data/                        synthetic_genes / train / val
└── tests/test_pipeline.py       5 项测试
```

## 边界

- 合成数据，不代表真实生物学；不声称任何基因功能或跨物种结论。
- 只覆盖 5 个体裁；`regulatory` / `correction` 未进入试点。
- 没有外部验证；证据等级最高 `executed` / `machine_checked`。
- 不是大规模训练；不要把 1.0000 当作模型能力。
- 本目录不构成法律意见；真实数据请逐源核对许可。

## 许可

MIT（代码）；合成数据 CC0。
