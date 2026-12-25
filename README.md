# bioir-spec — BioIR 跨物种基因通用表示契约（v0.1 → v0.2 加固）

> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

状态：**契约草案，未经任何生物学实验验证**。本仓只有 schema、零依赖校验器与黄金向量；
没有模型、没有数据、没有实验结论。

来源：`BioIR 跨物种基因通用表示与大模型架构蓝图（v1.0 完整版 + 首版 JSON Schema 草案）.docx`
（基线日期 2026-12-24）。文档原文与其 `grok-workspace.zip` 原型**不入库**，见下。

## 本仓刻意不包含

`grok-workspace.zip` 是一个 Grok 应用构建工作区（318 条目）：`.vercel/output` 构建产物、
`.grok/skills`、`screenshots/`、`artifacts/searched_images/`、`package-lock.json`。
这些是**脚手架噪声，不是契约**，一律不导入。
其中有价值的部分是它顺带写出的一份 TypeScript 原型
（`src/lib/bioir/` 共 11 个模块、约 1,300 行：`seam.ts` / `roundtrip.ts` / `chassis.ts` /
`evaluate.ts` / `corrections.ts` / `selftest.ts` / `sha256.ts` / `validate.ts` / `schemas.ts` /
`fixtures.ts`，外加仅 12 行的 `engines.test.ts`）。本仓**引用其判定语义而不复制代码**，
理由是：那份原型没有对真实 `seam-audit` / `score-universal-ir` 做互校，测试覆盖近乎为零。

## §2 映射表的逐条核验（不是转述）

文档 §2 自称"严格基于实际读取的文件字段"。我用本机克隆逐条核对过：

| 文档声称 | 实测 | 出处 |
|---|---|---|
| `IRBundle` = irVersion / profile / createdAt / rule / sources / nodes / realizations / metadata | **8/8 全中，顺序一致** | `scoreir/model.py` |
| `irVersion="2.0.0"` | 确有 `2.0.0`（另存在 `3.0.0`） | 全仓 JSON/PY |
| `IRNode` = id / type / system / analysis / surface / anchor / sourceRefs / provenance / confidence / tags | **10/10 全中** | `scoreir/model.py` |
| `public_analysis()` 过滤内部 `_` 键 | 存在 | `scoreir/model.py` |
| 未知结构标 `_fallback=True` 不丢信息 | 存在（在 `engine.py`/`quality.py`/`visual_spec.py`，不在 model.py） | 多处 |
| `roundtrip()` / `sha256_text` / `encode` / `_mutated` | 四项均存在 | `scoreir/engine.py` |
| `adapters.py` 冻结 dataclass、**11 种风格**（martial、herald…） | `Adapter(` 出现**正好 11 次**，`@dataclass(frozen=True)`，martial/herald 均在 | `scoreir/adapters.py` |
| `docs/IR-SCHEMA-CONFORMANCE.md`：4 份 draft 2020-12 schema、**19 条黄金向量**、校验 `violates` 原因 | 4 个 schema 文件名逐个对得上；文中向量数确为 19；`violates` 断言在 | 该 docs 文件 |
| seam-audit 默认 `gap_min=4 / jump_max=0.60 / max_restart=0.45` | **正确** | `seam_audit/judge.py` 的 `Params` dataclass 默认值 |

核验时机：`score-universal-ir@0f0879b`（分支 `feat/chao-sheng`）、
`seam-audit@8cf5850`（分支 `feat/leak-gate`）。

**一处我自己的误判，记录在此以防再犯**：核对 seam 阈值时我先 grep 到 `demo_v02.py`
与测试里的 `0.55 / 0.4`，就断言"文档数字错了、是从 TS 原型抄的"。错。那两个值是
**演示覆写与旧测试夹具**，权威默认在 `Params` dataclass，正是 0.60/0.45。
教训与 heng 那条同型：*别拿调用点的字面量当定义处的默认值*。

## v0.1 schema 的 5 个实测漏洞与 v0.2 加固

v0.1 原样存于 `upstream/`（不改历史）。它是**能解析、且两个示例都以 0 错误通过**的合法
schema——问题不在语法，在于它挡不住什么。以下每一条都是**实际注入后被发现放过**：

| # | v0.1 实测放过 | v0.2 加固 |
|---|---|---|
| H1 | 凭空加 `made_up_field` | 根与所有子对象 `additionalProperties: false` |
| H2 | `provenance.sha256 = "z"×64`（只有 `minLength:64`，无格式） | `pattern: ^(?!0{64}$)[0-9a-f]{64}$`，顺带拒全 0 占位 |
| H3 | `createdAt = "yesterday"` | RFC3339 `pattern`——文档自己主张 `SOURCE_DATE_EPOCH` 字节级可复现，此处才配得上 |
| H4 | `release_scope=approved_drug` 且 `confidence=0.05`，无 `evidence` | 越出 `research_only` 必须带 `evidence{level,sources}`；`approved_drug` 额外要求 `level∈{approved,post_market}` 且 `confidence≥0.8` |
| H5 | `target_function.level=whole_organ` 而 `risks: []` | `whole_organ` ⇒ `risks≥2`、`kill_criteria≥2`，且**禁止** `approved_drug`（截至基线日无获批异种实体器官） |

H4/H5 是本仓最实质的改动：**声称级别与证据脱钩**在 v0.1 是完全允许的，
而这恰与该文档开篇"严格区分已验证事实……拒绝夸大"的立场相矛盾。

`v0.1` 也确实拦住了基本的东西（`kill_criteria: []`、`confidence: "0.95"` 字符串、
`action: "hal"` 拼错）——所以问题从来不是"没校验"，是**校验了不重要的一面**。

## 门禁活性（变异测试）

`conformance/vectors.json` 共 **16 条**（2 正 14 负），负例必须断言**具体规则标签**，
仅"被拒"不算通过。`python tools/bioir_check.py selftest` → `SUMMARY 16/16`。

逐条拆掉加固点后 selftest 必须挂，实测：

```
H1 additionalProperties 放开        承重  -> h1-unknown-field 失效
H2 sha256 去 pattern 只留 minLength  承重  -> h2-sha-nonhex, h2-sha-allzero 失效
H3 createdAt 去 pattern              承重  -> h3-createdat-freeform 失效
H4 删 evidence 强制条款              承重  -> h4-approved-without-evidence 等 3 条失效
H4 删 confidence>=0.8 耦合           承重  -> h4-approved-tiny-confidence 失效
H5 关 whole_organ 语义耦合           承重  -> h5-organ-single-kill, h5-organ-claims-approved 失效
S1 关 id 唯一性                      承重  -> s1-duplicate-kill-id 失效
```

（H5 的"空 risks"另有结构层 `if/then` 兜底，属双重覆盖，拆语义层仍被拦——这是好事。）

## 外部事实核验

两条承重事实由**文档自己引用的同一来源**独立确认：

- **OsrHSA**：国家医保局 2026 目录公示材料（`nhsa.gov.cn` YPSW202600261）载
  通用名"重组人白蛋白注射液（水稻）"、商品名奥福民、**国药准字 S20250039**、
  中国大陆首次上市 **2025-07**、适应症"肝硬化低白蛋白血症（≤30 g/L）"、
  武汉禾元生物、注册分类生物制品 1 类。临床依据 `Gut. 2025;74(9):1476-1485`
  随机双盲阳性对照非劣效试验。**文档无误**；其"纯度 >99%"表述还保守了，公示为 99.9999%。
  未核到：`2.75 g/kg 糙米` 这个数字（出处应为 PNAS 那篇，本次未取原文）。
- **eGenesis 69 编辑猪肾**：`PMC12727543` 确认 271 天、因持续蛋白尿摘除，
  69 处 = 3 敲除（GGTA1/CMAH/B4GALNT2）+ 7 人源转基因（CD46/CD55/EPCR/TBM/CD47/HO1/A20）
  + PERV-A/B/C 灭活；FDA 已授权扩至 30 余例。**文档逐项对得上**。

**两处文档已过时**（2026-12 视角），本仓 `evidence` 字段的必要性正来自这里：

1. 该案例的**定位已变**：患者摘除后 82 天成功接受**人源肾移植**，《柳叶刀》2026-09
   将其定性为"猪肾作为临时过渡桥梁"的全球首个活体试验。文档把它写成终点式移植，
   漏掉了"桥梁"这一更稳的声称口径。
2. **编辑数与效果不成正比**：西京医院 6 基因编辑猪肾工作 261 天（2025-11-23 摘除，
   入选《Science》2025 十大突破），与 69 编辑的 271 天几乎同级。
   文档的兼容性矩阵把"编辑越多"默认为越强，这一隐含排序需要打问号。

## v0.3 语用内核（新增，2026-12-24）

v0.2 管的是「字段对不对」；v0.3 管的是「这句话该不该说」。它把本仓从一张表格重建成一门语言：

- `grammar/v0.3/`：v0.3 语用内核——8 个语用范畴（体裁 / 意图 / 时间 / 证据 / 承诺 / 指示 / 受众 / 修复）
  + 3 个功能范畴（否定 / 量词 / 认知状态）+ 7 个体裁
  （lab_notebook / claim / review / regulatory / exchange / model_card / correction）。
- `grammar/v0.3/conformance/vectors.json`：21 条语用向量（7 正 14 负），
  `python grammar/v0.3/tools/utterance_check.py selftest` → 21/21。
- `grammar/v0.3/tools/utterance_check.py`：零依赖校验器 + `translate` 翻译损失报告。
- `docs/GENOPRAGMATICS.md`：设计报告《基因语言设计学》——七条设计公理、五层语法栈、体裁矩阵、
  时间系统、证据系统、承诺与修复。
- `training/`：小规模训练试点（合成数据 → 语用话语 → 朴素贝叶斯），含许可门禁与 run manifest。
  **不是大规模训练**，也不代表生物学结论。

实测：21/21 语用向量；schema 通过 Draft 2020-12 元模式校验；结构层与官方 `jsonschema` 在 21 条向量上判定一致；
3000 次模糊测试零分歧；7/7 体裁示例通过；试点验证集准确率 1.0000
（合成模板高度可分，只是管线冒烟测试，不代表模型能力）。

## 非目标（不声称）

- 不声称任何跨物种功能等价已被实验证实；`confidence` 只是声称者的自评，
  v0.2 只要求它与 `evidence.level` **共存**，不替生物学背书。
- 不做序列层实现：没有 FASTA/GenBank 解析、没有密码子表落地、没有对接 Evo2/Borzoi/UCE。
- 不导入也不信任 TS 原型的数值默认值；`seam` 相关阈值以 `seam-audit` 源码为准。
- 六层架构（L0–L5）中本仓只覆盖**契约外壳**，L1–L4 的表结构尚未定义。

## 用法

```bash
# v0.2 结构契约
python tools/bioir_check.py selftest              # 16/16 黄金向量
python tools/bioir_check.py check <bundle.json>   # 校验实例

# v0.3 语用内核
python grammar/v0.3/tools/utterance_check.py selftest
python grammar/v0.3/tools/utterance_check.py check grammar/v0.3/examples/*.json
python grammar/v0.3/tools/utterance_check.py translate grammar/v0.3/examples/claim.osrhsa.json --to exchange

# 训练试点（合成数据；不是大规模训练）
cd training && python3 make_synthetic.py && python3 build_dataset.py && python3 train_pilot.py
```

## 许可

MIT。
