# bioir-grammar v0.3 — 基因话语的语用内核（可运行样例）

这不是 `bioir-spec` v0.2 的替代品，而是把它**从一张表格重建成一门语言**的语法样例。

一句话：v0.2 回答"这个对象有哪些字段"；v0.3 回答"**谁、在什么时候、为了什么、凭什么、对谁、说了什么，以及这句话能不能被纠正**"。

## 为什么需要这一层

`bioir-spec` v0.2 有 10 个必填根字段、6 个枚举字段、16 条黄金向量，结构层与官方 Draft 2020-12 完全一致。但它仍然是一张表格：

| 语言应该能做的事 | v0.2 能不能做 |
|---|---|
| 说"截至某日" | 只有 `createdAt`，没有 `as_of`/有效期 |
| 说"我只是提议" | 没有 `illocution`，所有 bundle 都是断言 |
| 说"这是实验记录，不是结论" | 没有 `register`，所有用途共用一个格式 |
| 说"我读了论文，不是我自己测的" | `evidence.level` 是 7 值枚举，没有来源/独立性/支持范围 |
| 说"我错了，撤回" | 没有 `repair`/`retract`/`supersedes` |
| 说"我不知道" | 没有 `epistemic_state`，只有 0–1 的 confidence |
| 说"基因 X 不导致 Y" | 没有 `polarity`/`quantifier` |
| 说"这个基因" | `gene_symbol` 是自由文本，不是稳定指称 |

v0.2 的 H1–H5 是**语法化的起点**（证据性开始变成强制范畴），但还不是语言。语言需要**强制性语法范畴**，而不是可选字段。

## 八个语用范畴

| 范畴 | 字段 | 取值 | 为什么是语法，而不是字段 |
|---|---|---|---|
| 体裁 | `register` | lab_notebook / claim / review / regulatory / exchange / model_card / correction | 用途决定义务：同一事实在不同体裁下必须换一种说法 |
| 意图 | `illocution` | assert / propose / query / warn / commit / retract | 没有意图标记的语言只能记录，不能协商 |
| 时间 | `tense` | as_of / observation_time / event_time / valid_from / valid_to | 任何断言都必须带时间坐标；"现在"不能被默认 |
| 证据性 | `evidential` | source × access × level(五级) × independence × supports × synthetic | 说话人必须交代"你怎么知道的"，且证据只支持到哪一层 |
| 承诺 | `commitment` | strength / basis / stake | 不是自评置信度，而是说错时要承担什么 |
| 指示 | `deixis` | speaker / project / community / place | 语言离不开说话人 |
| 受众 | `audience` | human / machine | 给人看和给机器看，语法不同 |
| 可修复性 | `repair` | supersedes / reason / status | 话语不是判决，是可以被挑战、背书、撤销、替代的 |

另加三个功能范畴：`polarity`（肯定/否定）、`quantifier`（存在/全称/泛指）、`epistemic_state`（已知/未知/有争议/不适用）。一门不能说"不知道"、不能说"不"、不能说"全部"的语言，会逼人编造。

## 七个体裁（体裁矩阵）

| 体裁 | 必须有 | 不允许 | 典型用途 |
|---|---|---|---|
| `lab_notebook` | `observation_time`；证据来源 ∈ {direct, instrumental} | `illocution` 非 assert；转述证据 | 实验记录、仪器读数 |
| `claim` | `commitment`；`valid_from`；`supports=claim` | `generated` 级证据 | 对外声称 |
| `review` | `verdict` + `criteria` + `commitment` | 非 assert/warn | 评审、裁判 |
| `regulatory` | 强证据（≥ numerically_reproduced）；`valid_from`；`audience` 含 human；承诺 ≥ 0.7 | 弱证据、弱承诺 | 申报、注册 |
| `exchange` | `audience` 含 machine；稳定 namespace；开放许可 | 不要求 `commitment`（交换体不承载承诺） | 供应链、数据交换 |
| `model_card` | `training_scope` + `limitations` | `verdict` | 模型卡 |
| `correction` | `retract` + `supersedes` + `reason` | 自我撤销 | 更正、撤回 |

## 用法

```bash
python tools/utterance_check.py selftest                 # 21/21（7 正 14 负）
python tools/utterance_check.py check examples/*.json   # 7/7 通过
python tools/utterance_check.py translate examples/claim.osrhsa.json --to exchange
```

零第三方依赖；只用了标准库。`--version` 可用（v0.2 的 `--selftest` 文档错误已修）。

## 与 v0.2 的实测差异

| 项 | v0.2 | v0.3 |
|---|---|---|
| 黄金向量 | 16（2 正 14 负） | 21（7 正 14 负） |
| 体裁 | 无 | 7 |
| 时间系统 | 只有 `createdAt` | `as_of` + 观察/事件/有效期 |
| 证据 | 7 值枚举 | 来源 × 访问 × 五级 × 独立性 × 支持范围 |
| 撤销 | 无 | `retract` + `supersedes` + `reason` |
| 未知 | 只有 confidence | `epistemic_state` |
| 否定 | 无 | `polarity` + `quantifier` |
| 门禁覆盖 | 14/125 关键字（11.2%） | 21 条向量覆盖 8 个语用范畴 + 7 个体裁 |
| 已修缺陷 | — | pattern fullmatch；日历校验；畸形输入不崩溃 |

## 目录

```
bioir-grammar-v0.3/
├── schemas/bioir_utterance.v0.3.schema.json
├── conformance/vectors.json          # 21 条
├── examples/*.json                   # 7 个体裁各一条
├── tools/utterance_check.py          # 零依赖校验器 + 翻译损失报告
└── README.md
```

## 边界

- 示例里的文献/批次只是**语法夹具**，不声称真实；`synthetic=false` 的示例仅用于演示，不构成证据。
- `translate` 只做**损失报告**，不做自动转换；翻译不是无损的，损失必须显式声明。
- 体裁矩阵是**提案**，不是标准；它只证明"可以这样做"，不证明"必须这样做"。
- 这一层不替代 `bioir-spec` v0.2 的结构校验；它是 v0.2 之上的**语用层**，两者可以共存（v0.2 管"字段对不对"，v0.3 管"这句话该不该说"）。

## 许可

MIT。
