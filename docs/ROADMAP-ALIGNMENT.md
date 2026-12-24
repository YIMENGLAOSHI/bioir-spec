# 路线图对齐（BioIR 项目战略与研究路线 → 本仓实施状态）

来源：`BioIR项目战略与研究路线.docx`（2026-12-24）。本文只记录**可机械核验**的对齐状态，
不复述文档。逐项标注：已落地 / 部分落地 / 未开始，并写明证据位置。

## U0–U4 五层架构 vs 本仓现状

| 层 | 文档职责 | 状态 | 证据 |
|---|---|---|---|
| U0 基础契约 | Schema/枚举/校验/哈希/兼容 | **部分落地** | `upstream/bioir_bundle_v0.1.schema.json`（原样）→ `schemas/bioir_bundle.v0.2.schema.json`（加固）+ `tools/bioir_check.py` 16 向量 |
| U1 数据交换 | 格式转换、导入导出、信息损失报告 | **部分落地** | `utterance_check.py translate` 有 translation_loss 报告；数据库适配器未开始 |
| U2 身份与证据 | 稳定 ID、证据等级、血缘 | **部分落地** | `subject{namespace,provider_id,taxon_id,assembly}` + evidential 四级量表 + `training/sources.json` default-deny 许可登记 |
| U3 生物学语义 | 同源/功能/表达/调控/表型 | **未开始** | 无（这是论文 1 的主战场，属第 5–6 月） |
| U4 语用与治理 | 主张/承诺/修复/审计 | **已落地（本仓独有部分）** | v0.3 语用内核 21 向量 + 训练试点；本次再补 G 系 3 条规则至 32 向量 |

## 本次增补：把文档三条原则机器化（G 系规则）

| 规则 | 文档出处 | 内容 | 负例 |
|---|---|---|---|
| G1 | §2.1 | 跨物种比较必须显式申报 `comparison_type ∈ {same_construct, ortholog, paralog, allele, ancestral}` 与 `target_taxon_id`；目标物种与 subject 相同则拒绝占用该字段 | g1-missing-comparison-type, g1-same-taxon-target |
| G2 | §2.4 | **同源 ≠ 功能等价**：声称等价必须列 `evidence_kinds`；只有 `sequence_similarity/orthology` 证据时禁止判定等价——需表达、调控、生化、表型或干预层面证据 | g2-equivalence-without-kinds, g2-homology-only-equivalence |
| G3 | §3.3 / §14 / §8.4 | 对象必须三选一标注 `observed/inferred/simulated`；`simulated` 必须带 `method`+`code_version`、不得挂 `externally_validated`、不得 `commit`；`observed` 的取证方式必须是 direct/instrumental | g3-simulated-missing-method 等 4 条 |

全部走 `extensions.x-*` 通道（符合该语法"能产边际借 x- 前缀、语法化后晋升内核"的设计）。
**负例断言具体规则标签**，变异测试确认 G1/G2/G3 单独关闭时对应向量全部失效（承重）。

### 顺带修掉一个上游真 bug

v0.3 校验器的 patternProperties 用了 `re.fullmatch`，而 JSON Schema 规范是**搜索语义**。
后果：`"^x-"` 只匹配字面 `"x-"`，**extensions 的所有扩展在此之前从未真正通过校验**——
能产边际是死语法。已改 `re.search` 并加注释；21 条旧向量全部不受影响。

## 12 个月路线的当前刻度

- 第 1–2 月（理论与规范）：**本体上已完成 70%**——术语/假说/证据状态的骨架已进
  G 系规则与向量；缺口是 `docs/scientific-hypotheses.md`（§7 条件化实现猜想的
  可证伪判据还没写成文件）。
- 第 3–4 月（真实数据接入）：**许可与安全侧已就绪**——`sources.json` default-deny、
  `license_gate.py` 实测 ALLOW/DENY/ALLOW 行为正确（synthetic/uniprot 放行、
  oma_orthologs 拒绝）；缺真实管线本体。注意 OMA 与 TCGA 都不可再分发，
  真实数据阶段必须"取数即用、不落训练集"或改用可再分发源。
- 第 5–6 月（解释引擎与基线）：**骨架已建**——`experiments/cross-species-transfer/`：
  防泄漏家族级切分 + 分支级外部留出（泄漏守卫含故意泄漏负向对照，4/4）、
  L1/L2/L3 三层零依赖基线、机读结果带 `fixture_only:true` 戳。
  论文 1 的核心命题（条件化背景信息是否胜过序列/同源基线）现在**有了可运行的提问机器**；
  真实数据上是否有答案，仍待第 3–4 月的数据管线。
- 第 7–8 月及以后：未开始，不假装开始。

## 训练试点的诚实边界（MODEL_CARD 已声明，此处确认）

准确率 1.0000 只说明"合成模板高度可分 + 语法映射是通的"，
**不说明学到生物学**。每类 n=10。上真实数据前不得引用该数字。

## 下一步（按文档顺序）

1. 写 `docs/scientific-hypotheses.md`：把 §7 猜想拆成 5 条子猜想，
   每条给出量化判据、对照基线、失败即收缩的承诺（第 1–2 月收尾）。
2. 真实数据管线选型：基因身份/同源关系用 NCBI Gene + UniProt + Ensembl REST
   （均可再分发或取数即用），跳过 OMA 落盘。
3. 论文 1 的分层基线骨架：sequence-similarity 基线 → homology 基线 →
   expression/network → full conditional，按**基因家族分组**切训练/测试（§9 防泄漏）。
