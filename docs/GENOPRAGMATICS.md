# 基因语言设计学

**把 bioir-spec 从「表格」重建成「语言」**

> 语法不是法则，而是协调技术。一门基因语言的目标，不是镜像生物学，而是让实验室、监管、供应商与模型，
> 在具体的语境、时间段和意图下，把同一件事说清楚，并且在说错时能互相纠正。

版本 v1.0 · 2026-12-24 ｜ 对象 `YIMENGLAOSHI/bioir-spec` 及周边 10 个仓库 ｜ 配套 `grammar/v0.3`（21 向量 / 7 体裁示例）

## 目录

- 摘要
- 一、诊断：v0.2 是一张表格，不是一门语言
- 二、周边：一个语言联盟（Sprachbund）
- 三、学科：基因语用学（Genopragmatics）
- 四、五层语法栈 U0–U4
- 五、语用内核（v0.3 设计）
- 六、体裁矩阵：不同用途，不同格式
- 七、时间系统：把「截至基线日」从 schema 里赶出去
- 八、证据系统：从 7 值枚举到二维语法
- 九、承诺而非置信
- 十、修复：让语言可以被纠正
- 十一、语言规划与治理
- 十二、语言健康度指标
- 十三、路线图
- 十四、结论
- 附录 A：配套物与复现
- 附录 B：十个仓库逐仓对照
- 附录 C：术语表

---

# **摘要**

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p><strong>一句话</strong></p>
<p>bioir-spec v0.2 是一张合格的表格，但不是一门语言。本报告提出「基因语用学」，用七条设计公理、五层语法栈、七个体裁和一个可运行的 v0.3 语用内核，把它重建成一门能在具体语境、时间段和意图下把事实说清楚、并且能被纠正的语言。</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

## **问题**

生物信息学里从不缺 schema。缺的是：**不同的人在同一段时间里，对同一件事，能不能说出对方听得懂、并且可以追责的话**。bioir-spec v0.2 已经把「字段对不对」管住了：10 个必填根字段、6 个枚举字段、`additionalProperties` 全关、16 条黄金向量，结构层与官方 Draft 2020-12 完全一致。但它仍然只能回答「这个对象有哪些字段」，不能回答「谁、在什么时候、为了什么、凭什么、对谁、说了什么，以及这句话能不能被纠正」。

换句话说：**它是一张表格，不是一门语言。** 表格靠填空，语言靠强制性语法范畴。一种语言之所以能协调行动，不是因为它字段齐全，而是因为它迫使说话人交代时间、意图、证据与承诺。

## **方法**

本报告做三件事。第一，把 YIMENGLAOSHI 账号下的 10 个仓库当作一个**语言联盟（Sprachbund）**，提取它们共同的「区域特征」：二重表达、证据分级、身份规则、状态生命周期、快照规范化、硬边界、盲登记、债务台账。第二，借用语言学的语用学、类型学、社会语言学与语言规划，建立「基因语用学（Genopragmatics）」。第三，把上述设计落成一个可运行的 v0.3 语用内核：1 份 schema、21 条黄金向量、1 个零依赖校验器、7 个体裁示例。

## **结果**

v0.3 的实测：21/21 语用向量通过（7 正 14 负）；schema 通过 Draft 2020-12 元模式校验；结构层与官方 `jsonschema` 在 21 条向量上判定完全一致；3000 次模糊测试零分歧、零崩溃；7 个体裁示例 7/7 通过；`translate` 能显式报告体裁间翻译损失。与 v0.2 相比，新增了体裁、意图、时间、承诺、修复、否定、量词与认知状态八个语用范畴。

## **结论**

**不是造巴别塔，是造一门能协商的语言。** 衡量一门基因语言的标准，不是它是否镜像了生物学，而是它能否让多方在同一意图下收敛到同一行动，并在说错时互相纠正。

# **一、诊断：v0.2 是一张表格，不是一门语言**

## **1.1 它已经做对了什么**

先把功劳说清楚。v0.2 的结构层是合格的，而且是**可验证地合格**：

- 10 个必填根字段、6 个枚举字段、根与所有子对象 `additionalProperties: false`，未知字段一律拒绝；

- 16 条黄金向量（2 正 14 负），负例必须断言具体规则标签，「仅被拒」不算通过；

- 自研校验器与官方 Draft 2020-12 在 16 条向量上判定完全一致；

- H1–H5 五个加固点，每一条都对应一次实测注入被 v0.1 放过；

- 变异测试：逐条拆掉加固点，selftest 必须挂。

这不是「没校验」，而是「校验了重要的一面」。v0.1 也拦住了基本的东西，问题从来不是有没有校验，而是**校验了不重要的一面**。

## **1.2 它还不能做什么**

但语言需要的不是字段，是**强制性语法范畴**。把 v0.2 放到「一门语言应该能做的事」面前，缺口很清楚：

| **语言应该能做的事**             | **v0.2 能不能做**                                        | **缺的是哪个范畴** |
|----------------------------------|----------------------------------------------------------|--------------------|
| 说「截至某日」                   | 只有 `createdAt`，没有 `as_of`、没有有效期           | 时态               |
| 说「我只是提议」                 | 没有 `illocution`，所有 bundle 都是断言                | 意图               |
| 说「这是实验记录，不是结论」     | 没有 `register`，所有用途共用一个格式                  | 体裁               |
| 说「我读了论文，不是我自己测的」 | `evidence.level` 是 7 值枚举，没有来源/独立性/支持范围 | 证据性             |
| 说「我错了，撤回」               | 没有 `repair`/`retract`/`supersedes`               | 可修复性           |
| 说「我不知道」                   | 只有 0–1 的 `confidence`，没有认知状态                 | 认知状态           |
| 说「基因 X 不导致 Y」            | 没有 `polarity`/`quantifier`                         | 否定与量词         |
| 说「这个基因」                   | `gene_symbol` 是自由文本，不是稳定指称                 | 词法               |

这八行不是「字段不够多」，而是「语法范畴缺失」。字段是可选的，范畴是**不填就不能说**。v0.2 的 H4/H5 之所以重要，正是因为它们第一次让「证据」变成了强制范畴——这是**语法化**的开端。

## **1.3 三个实证缺口**

缺口不是抽象的。用上一轮的实测数据说话：

### **（1）H5 把一个带日期的事实写成了永恒规则**

v0.2 规定：`target_function.level = whole_organ` 时不得声称 `approved_drug`，理由是「截至基线日无获批异种实体器官」。这是一个**2026 年 12 月的事实**，却被写成了 schema 的永恒约束。一旦真有获批，schema 立刻变错，而且没有 `as_of` 可以救——因为 v0.2 根本没有「截至某日」这个语法位置。这是典型的**时态错误**：把一时一地的判断，冒充成无时间的主谓词。

### **（2）证据等级与声称级别仍然脱钩**

H4 只对 `approved_drug` 一档要求证据等级与置信度匹配；对 `clinical_trial` / `preclinical_candidate` 只要求「有证据」，不要求「够格」。实测：`release_scope = clinical_trial` 配 `evidence.level = hypothesis` **通过**；`preclinical_candidate` 配 `hypothesis` 也通过。而 `evidence.level` 的枚举里明明有 `trial`，却没有 `clinical_trial ↔ trial` 的映射。「声称级别与证据脱钩」只被修了一半。

### **（3）不能说「我错了」**

没有 `retract`，没有 `supersedes`，没有 `repair`。一条错误的声称只能被另一条新声称覆盖，而不能被明确撤销。不能修复的语言，会把错误固化成事实——在 LLM 时代，这是幻觉的制度性来源。

## **1.4 结论：v0.2 是语法化的起点，不是终点**

H1–H5 是一次真正的语法化：证据性从「可选字段」变成了「强制范畴」。但它只完成了**证据性**这一个范畴。要成为语言，还需要时态、意图、体裁、承诺、修复、否定与词法。这正是本报告要补的部分。

# **二、周边：一个语言联盟（Sprachbund）**

## **2.1 十个仓库，十种「方言」**

把账号下的仓库放在一起看，会发现它们不是十个孤立项目，而是一个**语言联盟**：每个仓有自己的方言，但共享一批「区域特征」。这些特征就是本设计的现成语法材料。

| **仓库**                  | **它说哪种「方言」**                       | **可借用的语法件**                                                                              | **对本设计的用处** |
|---------------------------|--------------------------------------------|-------------------------------------------------------------------------------------------------|--------------------|
| score-universal-ir        | 乐谱 IR：surface / analysis 二重表达       | 11 种 adapter（形态范式）；roundtrip / sha256 / SOURCE_DATE_EPOCH（正字法）；4 schema + 19 向量 | 词法与句法的范式   |
| seam-audit                | 接缝判定：哪里是一句话的边界               | `Params` 默认 4 / 0.60 / 0.45                                                                 | 话语边界与修复启动 |
| evidence-schema           | 证据方言：五级量表 + 7/7 格式映射          | 五级量表；快照；保真度矩阵；硬边界                                                              | 证据性 + 翻译协议  |
| heng                      | 研究语言：研究单元 → 双内核证明 → 反例攻击 | research-unit/v0；盲登记；「仍不是完整语言」的自我约束                                          | 语言纪律与自我约束 |
| claim-proof-graph         | 主张—证明血缘                              | claim / proof 节点；status；SUPPORTS / REFUTES 边；strength                                     | 言语行为与证据边   |
| genome-evolution-platform | 基因词库：身份规则 + 事件账本              | namespace + provider_id；orthology assertion；license 矩阵                                      | 词库层 U1          |
| research-os               | 科研流程语法：S0–S9、四门五态              | 预注册；append-only 台账；猜想登记册                                                            | 流程语用           |
| axiom-debt-dashboard      | 公理债务：占位公理可清偿                   | 四分类；清偿状态；真实证明率                                                                    | 词法债务与语法化   |
| degeneracy-phase-study    | 简并与相变：冗余即鲁棒                     | 多不变量交叉扫参                                                                                | 冗余与稳定的张力   |
| bioir-spec                | 基因声明：v0.1 → v0.2                      | 16 向量；H1–H5；变异测试                                                                        | 本报告的诊断对象   |

这张表最重要的一行不是某一行，而是最后一列：**每个仓库都贡献了一小块语法，但没有一个仓库把它们拼起来。** 生态已经有一套隐性语法，只是分散在各仓。

## **2.2 八个「区域特征」**

把这十种方言放在一起，能提炼出八个共享特征。它们就是基因语言的「区域特征」：

| **区域特征** | **含义**                                                                                         | **出现在哪些仓库**                   |
|--------------|--------------------------------------------------------------------------------------------------|--------------------------------------|
| 二重表达     | 字面锚（surface）与结构语义（analysis）分离，无损往返                                            | score-universal-ir                   |
| 证据分级     | 五级量表：generated → executed → machine_checked → numerically_reproduced → externally_validated | evidence-schema / heng               |
| 身份规则     | 基因实例 ID = 物种 + 组装 + namespace + provider ID；symbol 不是全球唯一                         | genome-evolution-platform            |
| 状态生命周期 | CLAIM / PROVED / PARTIAL / REFUTED / STALE / UNKNOWN                                             | claim-proof-graph                    |
| 快照与规范化 | SHA-256 + SOURCE_DATE_EPOCH + 字节级可复现                                                       | score-universal-ir / evidence-schema |
| 硬边界       | 映射覆盖 ≠ 采用；低保真对齐不得自动升级                                                          | evidence-schema                      |
| 盲登记       | 预注册 + 哈希链 + 事后揭示，防止事后改口                                                         | heng / research-os                   |
| 债务台账     | 每条占位公理都是一笔债，清偿才算定理                                                             | axiom-debt-dashboard                 |

这八个特征合起来，就是「语言」和「表格」的差别：表格只有字段，语言还有**正字法、词法、句法、语义、语用、语篇**。

## **2.3 结论：bioir-spec 是克里奥尔语**

克里奥尔语的特征是：**词汇够用，语法不够**。bioir-spec 从 score-universal-ir 借了 `irVersion`、`profile`、`sources` 这些词，从 evidence-schema 借了 `evidence` 这个概念，但没有借它们的语法——没有 `IRNode` 的 surface/analysis 二重表达，没有五级量表，没有 `status` 生命周期，没有 `roundtrip` 的无损往返，没有硬边界的翻译声明。结果是：**能填表，不能协商。**

# **三、学科：基因语用学（Genopragmatics）**

## **3.1 定义**

基因语用学研究**智能体如何通过基因表达式协调行动**。它的核心主张是：语言是协调技术，不是生物本体的镜子。一门基因语言的好坏，不取决于它是否「正确地」反映了生物学，而取决于它能否让不同的智能体在同一意图下收敛到同一行动，并在冲突时修复。

这不是相对主义。它仍然要求**可追责**：你可以不真，但你必须说清楚你凭什么、对谁负责、以及说错怎么办。它反对的是「用 schema 冒充真理」。

## **3.2 七条设计公理（约定，不是自然规律）**

以下七条是**设计约定**，不是自然规律。它们的正确性由协调效率检验，可被协调失败推翻。

| **公理**  | **内容**                                                          | **违反后会怎样**                             |
|-----------|-------------------------------------------------------------------|----------------------------------------------|
| G1 约定律 | 语法的正确性 = 协调效率，不是真值。语法是协调均衡，不是自然法则。 | 把 schema 当真理，拒绝一切变体，语言僵死     |
| G2 语用律 | 先问「这句话要干什么」，再问「这句话是真的吗」。用途决定格式。    | 所有用途共用一个格式，说话人被迫说不想说的话 |
| G3 体裁律 | 不造巴别塔。一个内核 + 多个体裁 + 显式翻译。                      | 一种万用格式，最后谁都不够用                 |
| G4 时态律 | 任何断言都必须带时间坐标；「现在」必须被标出。                    | 把一时一地的事实写成永恒规则                 |
| G5 证据律 | 说话人必须交代「你怎么知道的」，且证据只支持到它能支持的范围。    | 声称级别与证据脱钩，夸大不受约束             |
| G6 修复律 | 语言必须能被纠正、撤销、挑战。                                    | 错误固化成事实，幻觉制度化                   |
| G7 冗余律 | 健康语言保留可控冗余（多种说法），但必须约定其中一种为标准。      | 零歧义导致零能产，语言无法吸收新意图         |

G7 需要解释一句。零歧义不是目标：自然语言靠同义冗余获得鲁棒性，靠约定获得可预测性。一门只有唯一写法的语言，遇到新意图就只能改版本；一门有太多写法的语言，又无法协调。健康的做法是：**内核严格，边际开放，高频扩展可晋升。** 这正是 v0.3 的 `extensions`（`x-` 前缀）与「语法化晋升」的设计。

## **3.3 与既有学科的关系**

| **学科**               | **它管什么**                       | **本学科借什么**             | **不借什么**         |
|------------------------|------------------------------------|------------------------------|----------------------|
| 生物本体论（GO / OBO） | 词库与真值：什么是基因、什么是功能 | 词库的严格身份规则           | 把本体当协调的全部   |
| 知识图谱 / 情报学      | 检索、推理、实体链接               | 实体与边的表示               | 把图当话语           |
| 语言学：语用学         | 意图、指示、会话含义               | 言语行为、指示、会话修复     | 不做句法形式化       |
| 语言学：类型学         | 不同语言的范畴差异                 | 证据性、时态、量词的类型比较 | 不追求普遍语法       |
| 语言学：社会语言学     | 语言变异、标准语、语言规划         | Haugen 的三规划              | 不把标准语当权力中立 |
| 科学计量 / 证据分级    | 证据的词法                         | 五级量表                     | 把证据当结论         |

一句话：**本体论管「词」，语用学管「话」。** bioir-spec v0.2 试图用一张表同时管词与话，结果两边都不够。

## **3.4 自我约束**

本学科只以协调效率为检验，不以「符合生物学」为检验；它的所有公理都可被协调失败推翻。这与 heng 的「本语言对自己生效的约束」同型：一门语言首先约束自己，才有资格约束别人。本报告不声称 v0.3 是标准，只声称它是一个**可运行的、可被反驳的样例**。

# **四、五层语法栈 U0–U4**

把「语言」拆成五层，每层只回答一个问题。这样既能定位 v0.2 的缺口，也能分配周边仓库的现成件。

| **层**           | **回答什么问题**                             | **核心范畴**                                                                  | **来源仓库**                                  | **v0.2 现状**                      |
|------------------|----------------------------------------------|-------------------------------------------------------------------------------|-----------------------------------------------|------------------------------------|
| U0 正字法 / 身份 | 这个词指的是不是同一个东西？                 | 稳定 ID、namespace + provider_id、hash、规范化                                | genome-evolution-platform、score-universal-ir | 只有自由文本 `gene_symbol`，缺   |
| U1 词法          | 有哪些词？词与词是什么关系？                 | 基因实例、taxon、assembly、orthology assertion                                | genome-evolution-platform                     | 没有词库，缺                       |
| U2 句法          | 词怎么组合成话？                             | composition、agreement（allOf/if-then）、case                                 | score-universal-ir、bioir-spec v0.2           | 有，且结构层合格                   |
| U3 语义          | 这句话说的是什么？                           | denotation、polarity、quantifier、supports                                    | claim-proof-graph                             | 没有否定与量词，缺                 |
| U4 语用          | 这句话要对谁、在什么时候、为了什么、凭什么？ | register、illocution、tense、evidential、commitment、deixis、audience、repair | evidence-schema、heng、research-os            | 只有 evidence/confidence，严重不足 |

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p><strong>关键架构决定：词库与话语分离</strong></p>
<p>基因记录（gene record）是<strong>词条</strong>：无时态、身份绑定、稳定。基因话语（gene utterance）是<strong>言语行为</strong>：有时态、意图、证据、受众。v0.2 把两者混在一个对象里，所以既不能当词库，也不能当话语。v0.3 的做法是：词库层交给 genome-evolution-platform，话语层由 bioir 承担，两者用 namespace + provider_id 对接。</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

# **五、语用内核（v0.3 设计）**

v0.3 的核心不是加字段，而是加**强制性范畴**。每一条都回答「不填会怎样」。

| **范畴** | **字段**       | **取值**                                                                        | **为什么是语法，而不是字段**                           |
|----------|----------------|---------------------------------------------------------------------------------|--------------------------------------------------------|
| 体裁     | `register`   | lab_notebook / claim / review / regulatory / exchange / model_card / correction | 用途决定义务；同一事实在不同体裁下必须换一种说法       |
| 意图     | `illocution` | assert / propose / query / warn / commit / retract                              | 没有意图标记的语言只能记录，不能协商                   |
| 时间     | `tense`      | as_of / observation_time / event_time / valid_from / valid_to                   | 任何断言都必须带时间坐标                               |
| 证据性   | `evidential` | source × access × level(五级) × independence × supports × synthetic             | 说话人必须交代「你怎么知道的」，以及证据只支持到哪一层 |
| 承诺     | `commitment` | strength / basis / stake                                                        | 不是自评置信度，而是说错时要承担什么                   |
| 指示     | `deixis`     | speaker / project / community / place                                           | 语言离不开说话人                                       |
| 受众     | `audience`   | human / machine                                                                 | 给人看和给机器看，语法不同                             |
| 可修复性 | `repair`     | supersedes / reason / status                                                    | 话语不是判决，是可以被挑战、背书、撤销、替代的         |

另加三个功能范畴，因为一门不能说「不知道」、不能说「不」、不能说「全部」的语言，会逼人编造：

| **范畴**            | **取值**                                     | **作用**                                         |
|---------------------|----------------------------------------------|--------------------------------------------------|
| `polarity`        | affirm / negate                              | 没有否定，就无法说「错」                         |
| `quantifier`      | existential / universal / generic            | 没有量词，就会把单例说成普遍                     |
| `epistemic_state` | known / unknown / contested / not_applicable | 没有认知状态，就会用 0.95 的 confidence 掩盖无知 |

## **5.1 能产边际：让语言能吸收新意图**

v0.2 把 `additionalProperties` 全关，这是**正字法上的洁癖**：它保证了机器校验，但也让语言无法借词、无法造词，遇到新意图只能改版本。自然语言不是这样：它靠借用、缩略、复合、语义漂移来吸收新经验。

v0.3 的做法是**两层**：内核严格（`additionalProperties: false`），边际开放（`extensions` 只允许 `x-` 前缀）。高频扩展可以走「语法化晋升」：先作为 `x-` 扩展流通，被多个仓采用后，在下一版升入内核。这样既保住机器可校验，又保住语言的能产性。

# **六、体裁矩阵：不同用途，不同格式**

这是本设计最实用的一层。**同一件事，在不同用途下必须换一种说法。** 下面是七个体裁的义务表。

| **体裁**         | **必须有**                                                                            | **不允许**                                | **典型用途**       |
|------------------|---------------------------------------------------------------------------------------|-------------------------------------------|--------------------|
| `lab_notebook` | `observation_time`；证据来源 ∈ {direct, instrumental}                               | `illocution` 非 assert；转述证据        | 实验记录、仪器读数 |
| `claim`        | `commitment`；`valid_from`；`supports=claim`                                    | `generated` 级证据                      | 对外声称           |
| `review`       | `verdict` + `criteria` + `commitment`                                           | 非 assert / warn                          | 评审、裁判         |
| `regulatory`   | 强证据（≥ numerically_reproduced）；`valid_from`；`audience` 含 human；承诺 ≥ 0.7 | 弱证据、弱承诺                            | 申报、注册         |
| `exchange`     | `audience` 含 machine；稳定 namespace；开放许可                                     | 不要求 `commitment`（交换体不承载承诺） | 供应链、数据交换   |
| `model_card`   | `training_scope` + `limitations`                                                  | `verdict`                               | 模型卡             |
| `correction`   | `retract` + `supersedes` + `reason`                                             | 自我撤销                                  | 更正、撤回         |

注意：这不是「七张表」，而是**同一套语用内核的七种投影**。就像同一个名词在不同格位下变格，同一个事实在不同体裁下改变义务。

## **6.1 同一事实的四种说法**

以「OsrHSA 已获 NMPA 批准」为例。同一件事，四种体裁：

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p>lab_notebook 「2026-12-20 09:00 我在胚乳蛋白体里测到 OsrHSA 表达，纯度 99.9999%」</p>
<p>register=lab_notebook, illocution=assert, source=instrumental,</p>
<p>level=executed, commitment.strength=0.5, stake=internal QC only</p>
<p>claim 「截至 2026-12-24，OsrHSA 已获 NMPA 批准，用于肝硬化低白蛋白血症」</p>
<p>register=claim, illocution=assert, source=reported, level=externally_validated,</p>
<p>commitment.strength=0.8, stake=regulatory citation, valid_from=2025-07-18</p>
<p>regulatory 「NMPA 注册申报：S20250039，2025-07-18 获批」</p>
<p>register=regulatory, level=externally_validated, commitment.strength=0.9,</p>
<p>audience 含 human, valid_from=2025-07-18</p>
<p>exchange 「OsrHSA 10g/50mL，批次 2026-12，sha256=…，许可 CC_BY」</p>
<p>register=exchange, audience= machine, subject.namespace=ncbi_gene,</p>
<p>license=CC_BY, 不承载 commitment 与证据等级</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

四句话说的是同一件事，但**它们能被用来做的事完全不同**：实验记录只能支持内部判断；声称可以被引用、被追责；申报只能给监管看；交换只保证「这批货是这批货」。

## **6.2 翻译不是无损的**

把 `claim` 翻成 `exchange`，会丢掉 `commitment` 和 `evidential.level`——交换体不承载承诺与证据等级。把 `claim` 翻成 `lab_notebook`，会丢掉 `commitment.basis=external`，还必须补上亲历证据。**这不是缺陷，这是翻译的本质。** 重要的是把损失显式声明，而不是假装等价。

这正是 evidence-schema 的「保真度矩阵 + 硬边界」的推广：映射覆盖不等于采用，翻译通过不等于无损。v0.3 的 `translate` 命令只做损失报告，不做自动转换——因为自动转换会制造「等价」的假象。

# **七、时间系统：把「截至基线日」从 schema 里赶出去**

## **7.1 四个时间，不是两个**

v0.2 只有 `createdAt`，它把「事件发生」「证据观察」「说话」「记录」混为一谈。一门能协商的语言至少需要四个时间：

| **时间**                      | **含义**       | **典型问题**             | **约束**              |
|-------------------------------|----------------|--------------------------|-----------------------|
| `event_time`                | 事件发生的时刻 | 这件事是什么时候发生的？ | ≤ observation_time    |
| `observation_time`          | 看到证据的时刻 | 你是什么时候知道的？     | ≤ as_of               |
| `as_of`                     | 说话的时刻     | 这句话是什么时候说的？   | 必须存在              |
| `valid_from` / `valid_to` | 这句话的有效期 | 这句话什么时候失效？     | valid_from ≤ valid_to |

外加一个记录时间 `created_at`（≤ `as_of`）。这套分层就是 Reichenbach 的 S/E/R（说话时间 / 事件时间 / 参照时间）在工程上的落地：**说话时刻不是事件时刻，事件时刻不是记录时刻。**

## **7.2 H5 的时态错误**

回到 H5：「whole_organ 不得声称 approved_drug，截至基线日无获批异种实体器官」。这是一个**2026-12 的事实**，却被写成了 schema 的永恒约束。一旦获批，schema 立刻变错，而且没有 `as_of` 可以救。这不是「规则太严」，而是**把时态写丢了**。

正确的做法是把它降级为一条**带时间坐标的 claim**：`as_of = 2026-12-24`、`valid_to = null`（直到新证据出现）、`polarity = negate`、`evidential.level = externally_validated`。schema 只检查形状，不检查世界；世界由 claim 负责，并且可以被 repair。

## **7.3 日历校验：修掉 v0.2 的 pattern 缺陷**

v0.2 的 `createdAt` 用正则声称「RFC3339」，但实测：`2026-13-45T99:99:99Z` 通过、`+99:99` 通过、末尾换行通过，而合法的小写 `t`/`z` 被拒。v0.3 在语义层加了日历校验：`datetime.fromisoformat` 解析失败即拒；pattern 改用 `fullmatch`，不再让末尾换行溜过 `\$`。**形状正则不能冒充日历校验**，这是 v0.2 最具体的精度教训。

# **八、证据系统：从 7 值枚举到二维语法**

v0.2 的 `evidence.level` 是一个 7 值枚举：hypothesis / in_silico / in_vitro / animal_model / trial / approved / post_market。它把「来源」「强度」「支持范围」压成一个标量，所以 `clinical_trial` 配 `hypothesis` 也能通过。v0.3 把它拆成四个维度：

| **维度**         | **取值**                                                                               | **回答的问题**                                                 |
|------------------|----------------------------------------------------------------------------------------|----------------------------------------------------------------|
| `source`       | direct / instrumental / inferential / reported / quotative                             | 你是亲自看到、仪器测到、推断、听人转述，还是引用？             |
| `access`       | observed / measured / computed / read / assumed                                        | 你是观察、测量、计算、读到，还是假设？                         |
| `level`        | generated / executed / machine_checked / numerically_reproduced / externally_validated | 复用 evidence-schema 的五级量表：这条证据最高能到哪一级？      |
| `independence` | independent / same_lab / same_author / shared_data                                     | 证据独立于谁？同实验室、同作者、共享数据，都是不同的独立性债务 |
| `supports`     | claim / component / background                                                         | 这条证据支持的是整句话、一个部件，还是背景？                   |

三条硬规则：

- `synthetic = true` 时不得声称 `externally_validated`：合成/夹具证据不能冒充外部验证。

- `polarity = negate` 且 `illocution = assert` 时，证据等级至少 `machine_checked`：说「不」比说「是」需要更强的证据。

- `epistemic_state = unknown` 时，承诺强度不得超过 0.2：不知道就少下注。

## **8.1 与 evidence-schema 的关系：复用，不重造**

五级量表直接复用 evidence-schema 的 `generated / executed / machine_checked / numerically_reproduced / externally_validated`，不另造一套。v0.3 新增的是 evidence-schema 没有的两个维度：`source/access`（你怎么知道的）与 `independence`（证据独立于谁）。两者是互补关系：evidence-schema 管「证据有多硬」，v0.3 管「证据从哪来、支持到哪」。

## **8.2 与 claim-proof-graph 的关系：边就是证据**

claim-proof-graph 有 `SUPPORTS / DERIVES_FROM / DEPENDS_ON / REFUTES` 四种边和 `hard / soft / conjecture` 三种强度。v0.3 的 `supports` 与 `independence` 可以直接映射：`supports=claim` ≈ `SUPPORTS`，`independence` ≈ 边的独立性，`level` ≈ `strength`。这给了两仓互操作的具体接口。

# **九、承诺而非置信**

v0.2 有一个 0–1 的 `confidence`。它是一个**自评浮点**：没有尺度、没有后果、没有追责。在协调语言里，这不够。一句声称应该带一个**承诺**：

| **字段**     | **含义**                                   | **例子**                                      |
|--------------|--------------------------------------------|-----------------------------------------------|
| `strength` | 承诺强度 0–1                               | 0.8（对外声称）、0.5（内部判断）、0.9（申报） |
| `basis`    | 依据类型：judgment / calibrated / external | 判断 / 校准 / 外部证据                        |
| `stake`    | 说错时要承担什么                           | 监管引用、内部 QC、评审意见                   |

这不是道德，是**可追责性**。承诺把「声称」变成一个可被检验的赌注：你可以错，但你必须提前说清楚你愿意为这个错承担什么。`confidence` 可以保留为兼容字段，但 `claim` 必须带 `commitment`——这是 v0.3 与 v0.2 最重要的语用差异之一。

# **十、修复：让语言可以被纠正**

没有修复的语言，会把错误固化成事实。v0.3 给每句话一个状态机：

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p>open ──challenge──▶ challenged ──endorse──▶ endorsed</p>
<p>│ │</p>
<p>│ └──retract──▶ retracted</p>
<p>└──supersede──▶ superseded</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

修复动作有四种：**challenge**（谁、为什么质疑）、**endorse**（谁背书）、**retract**（撤销，必须指向被替代的话语）、**supersede**（用新话语替代旧话语）。关键规则：

- `retract` 必须指向别人，不能撤销自己；

- `supersedes` 必须带 `reason`；

- 有 `supersedes` 时，`status` 必须是 `retracted` 或 `superseded`；

- 校验错误不是判决，是**修复启动**（repair initiation）——它告诉说话人「这句话还差什么才能说」。

这与 claim-proof-graph 的 `REFUTES` 边、heng 的盲登记、research-os 的 append-only 台账是同一件事的三种实现：**让说过的话可以被追溯、被挑战、被撤销，但不能被偷偷抹掉。**

# **十一、语言规划与治理**

一门语言不是写完 schema 就完了。借用 Haugen 的语言规划三件套：

| **规划**                      | **做什么**               | **在 bioir 生态里的落地**                                     |
|-------------------------------|--------------------------|---------------------------------------------------------------|
| 语料规划 corpus planning      | 词库、schema、示例、语料 | U0/U1 词库；v0.3 schema 与 21 条向量；7 个体裁示例            |
| 地位规划 status planning      | 哪种体裁对哪种用途有权威 | regulatory 对审批、exchange 对供应链、lab_notebook 对内部记录 |
| 习得规划 acquisition planning | 文档、linter、IDE、培训  | README、`translate` 损失报告、CI 中的 selftest              |

还有一个容易被忽略的指标：**「映射覆盖不等于采用」**（evidence-schema 的原话）。7/7 业务仓都有条目，不代表任何业务仓已按规范出具回执。一门没有人的语言是死语言；schema 的 KPI 不是字段数，而是被多少仓实际使用。

治理上要回答四个问题：谁有权改词法？版本纪律是什么？弃用流程是什么？硬边界在哪？这四个问题不回答，语言就会在「谁都可以加字段」和「谁都不敢改字段」之间来回摆。

# **十二、语言健康度指标**

既然语法的标准是协调效率，就需要可测的指标。以下是七个：

| **指标**     | **定义**                                 | **怎么测**             | **目标**     |
|--------------|------------------------------------------|------------------------|--------------|
| 歧义度 A     | 同一表达式被 ≥2 个社区解出不同行动的比率 | 抽样 + 双人独立解读    | ↓            |
| 修复率 R     | 需要澄清/返工的话语占比                  | 对话/评审记录          | \< 5%        |
| 翻译损失 L   | 1 − 可携带字段 / 源字段（按体裁对）      | `translate` 损失报告 | 必须显式声明 |
| 学习时间 T   | 新人达到独立产出合规话语的中位时间       | onboarding 记录        | ↓            |
| 协调失败率 F | 因语言歧义导致的错误决策/事故占比        | 事故复盘               | ↓            |
| 约定稳定度 S | 12 个月内字段改名/删除的比例             | git 历史               | ↓            |
| 门禁覆盖率 C | 被门禁钉住的语法范畴数 / 总范畴数        | 变异测试               | ↑            |

用这套指标回看 v0.2：门禁覆盖率 C = 14/125 ≈ 11.2%（125 个可拆关键字实例中 14 个被钉住，其中 3 个还是靠误伤正例「碰巧」覆盖，真正由负例钉住的只有 11 个）；语义层有 5 个耦合缺口；CLI 有 2 个崩溃点；只能校验 v0.2，不能校验 `upstream/` 里的 v0.1。这些数字不是「好坏」，而是「语言健康度」的基线。

v0.3 的目标是把 C 从 11.2% 提到覆盖 8 个语用范畴 + 7 个体裁；把 R 压到 5% 以下；把 L 从「不声明」变成「必须声明」。

# **十三、路线图**

| **版本**       | **做什么**                                                                                      | **验收标准**                                        |
|----------------|-------------------------------------------------------------------------------------------------|-----------------------------------------------------|
| v0.3（本交付） | 语用内核 + 七体裁 + 时态 + 修复 + 21 向量                                                       | 21/21 向量；元模式校验；3000 次模糊零分歧；7/7 示例 |
| v0.4           | 接入 genome-evolution-platform 词库；复用 evidence-schema 五级量表；翻译协议 + 损失声明；语料库 | 跨仓话语可解析；翻译损失可机判                      |
| v0.5           | 语言健康度指标 + 治理 + linter/IDE                                                              | 指标可自动采集；治理流程成文                        |
| v0.6           | 跨仓话语图，与 claim-proof-graph 对齐                                                           | 主张—证据—修复闭环可追                              |

每一步的验收标准都必须是**可机判的**，否则又会退回「写了很多文档，但没有一句话能被校验」。

# **十四、结论**

**不是造巴别塔，是造一门能协商的语言。** 巴别塔的目标是「一种语言、无损翻译、一个本体」；它失败的原因不是技术不够，而是用途不同、共同体不同、时间会变、翻译必然有损。

本报告的替代方案是：**一个内核 + 七个体裁 + 显式翻译 + 损失声明**。内核保证机器可校验，体裁保证用途适配，翻译保证跨共同体交换，损失声明保证不假装等价。

衡量一门基因语言的标准，不是它是否镜像了生物学，而是：**一个实验室、一个监管、一个供应商、一个模型，能不能在同一时间、同一意图下说同一件事，并在说错时互相纠正。**

bioir-spec v0.2 是第一次语法化；v0.3 是第一句完整的话。语言不是镜像，是桥；桥的价值，在于有人走。

# **附录 A：配套物与复现**

配套目录 `bioir-grammar-v0.3/`：

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p>schemas/bioir_utterance.v0.3.schema.json 语用内核 + 七体裁</p>
<p>conformance/vectors.json 21 条（7 正 14 负）</p>
<p>examples/*.json 7 个体裁各一条</p>
<p>tools/utterance_check.py 零依赖校验器 + 翻译损失报告</p>
<p>README.md 用法与边界</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

复现命令：

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<thead>
<tr class="header">
<th><p>python tools/utterance_check.py selftest</p>
<p>python tools/utterance_check.py check examples/*.json</p>
<p>python tools/utterance_check.py translate examples/claim.osrhsa.json --to exchange</p></th>
</tr>
</thead>
<tbody>
</tbody>
</table>

实测结果：21/21 语用向量通过；schema 通过 Draft 2020-12 元模式校验；结构层与官方 `jsonschema` 在 21 条向量上判定完全一致；3000 次模糊测试零分歧、零崩溃；7/7 示例通过。

# **附录 B：十个仓库逐仓对照**

| **仓库**                  | **一句话**                                               | **本设计借了什么**         |
|---------------------------|----------------------------------------------------------|----------------------------|
| bioir-spec                | v0.1 → v0.2：16 向量、H1–H5、变异测试                    | 诊断对象；结构层的合格基线 |
| score-universal-ir        | 乐谱 IR：surface/analysis、11 adapter、roundtrip、sha256 | 词法范式、正字法、句法     |
| seam-audit                | 接缝判定：4 / 0.60 / 0.45                                | 话语边界、修复启动         |
| evidence-schema           | 五级量表、7/7 映射、硬边界                               | 证据性、翻译协议、语言规划 |
| heng                      | 研究编译器：双内核、反例攻击、盲登记                     | 语言纪律、自我约束         |
| claim-proof-graph         | 主张—证明血缘：SUPPORTS / REFUTES                        | 言语行为、证据边           |
| genome-evolution-platform | 基因身份规则、事件账本、许可矩阵                         | U0/U1 词库                 |
| research-os               | S0–S9、四门五态、append-only 台账                        | 流程语用                   |
| axiom-debt-dashboard      | 公理债务：占位可清偿                                     | 词法债务、语法化           |
| degeneracy-phase-study    | 简并与相变：冗余即鲁棒                                   | G7 冗余律                  |

# **附录 C：术语表**

| **术语**                   | **含义**                                               |
|----------------------------|--------------------------------------------------------|
| 体裁 register              | 用途决定义务：同一事实在不同体裁下必须换一种说法       |
| 言语行为 illocution        | 这句话要干什么：断言、提议、询问、警告、承诺、撤销     |
| 时态 tense                 | 事件、观察、说话、有效期四个时间坐标                   |
| 证据性 evidentiality       | 说话人必须交代「你怎么知道的」，以及证据只支持到哪一层 |
| 指示 deixis                | 谁在说、在哪个项目里说、对哪个共同体说                 |
| 承诺 commitment            | 说错时要承担什么；不是自评置信度                       |
| 修复 repair                | 话语可以被挑战、背书、撤销、替代                       |
| 语言联盟 Sprachbund        | 不同语言因长期接触而共享一批区域特征                   |
| 语法化 grammaticalization  | 一个可选表达逐渐变成强制语法范畴                       |
| 硬边界 hard boundary       | 映射覆盖 ≠ 采用；低保真对齐不得自动升级                |
| 语言规划 language planning | 语料规划、地位规划、习得规划                           |
