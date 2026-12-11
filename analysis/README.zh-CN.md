# `analysis/` — 索引

> **中文版**。英文版见 [`README.md`](README.md)，两者描述同一批文档。

对分类法的详细分析，按各自支撑的论文小节组织。论文报告每一节的核心发现；这些文档承载论文容纳不下的表格、逐类记录与注意事项。

每份文档开头都写明它对应论文哪一节、读取仓库中哪些数据文件、采用什么统计口径。每份还单独设一节复述论文本身的原话，使读者能看清正在被展开的是哪些论断，而不必同时摊开两份文本。

| # | 文件 | 论文小节 | 内容 |
|---|---|---|---|
| A | [`H_effect_ablation.md`](H_effect_ablation.md) | §VI-A *Setup and Data* | 150 类消融（基于 324 条条目）在 effect 进入成员条件后如何变成 174 类、19 个被拆分的组及其 effect 分布、以及为何 150 与 174 都无法在数值上归结为 163 |
| B | [`A_taxonomy_structure.md`](A_taxonomy_structure.md) | §VI-B *Taxonomy Structure* | 完整的类规模分布、来源构成、951 个判别要素与 554 个「观测点/类型」组合、55 种组合中用到 39 种、要素极性、以及逐类的要素数与组合数 |
| C | [`B_minimal_dimension_subsets.md`](B_minimal_dimension_subsets.md) | §VI-C *Minimal Discriminating Dimension Subsets* | 全部 15 个非空维度子集及其可行性计数、最小规模的 29 / 80 / 54 分布、最小解的多重性、以及为何 163/163 的可行性数字不构成一项结果 |
| D | [`C_relationship_to_atd_atr.md`](C_relationship_to_atd_atr.md) | §VI-D *Relationship to ATD and ATR* | ATD 关系分层与投票质量、ATR 覆盖的总体与分层情况、按类规模的覆盖、完整的 81 技术扇出、覆盖判据的阈值敏感性、以及人工裁决的那几个关系 |
| E | [`D_compilation.md`](D_compilation.md) | §VI-E *Compilation* | 十三个检测字段及其规则计数、十一个观测点到字段的三档映射、要素类型与极性分布、逐类检测层级、以及为何没有类能静态编译的归因 |
| F | [`E_coverage_and_overlap.md`](E_coverage_and_overlap.md) | §VI-F *Coverage and Class Overlap* | 13,203 个类对上的完整 Jaccard 直方图、包含度细节、0.2 到 0.75 的阈值敏感性、22 个同签名组、以及这如何与最小子集结果相容 |
| G | [`F_event_to_category.md`](F_event_to_category.md) | §VI-G *Event-to-Category Resolution* | 100 事件研究：严格与降级解析率、失败分类、两个 κ 池、派生类 κ、平局裁定、以及完整的事件级记录 |
| H | [`G_multi_round_construction.md`](G_multi_round_construction.md) | §VI-H *Multi-Round Construction* | 逐轮批准数与问题数、六种轨迹形态、五轮中逐维失败率、29 个始终未通过的类及其原因、以及分开报告的两个计数 |

## 阅读顺序

上表按论文小节顺序列出文档，这也是合理的阅读顺序。字母 A 到 H **只是文件名首字母**，并不对应论文的小节字母，两者恰好错开一位。为避免歧义，下文的交叉引用以及各文档内部的引用一律直接写文件名而不写字母。

有两处交叉引用值得知道：

- **`B_minimal_dimension_subsets.md` 与 `E_coverage_and_overlap.md` 是同一批数据的两种看法。** 前者问「区分这些类需要几个维度」，后者问「各类的证据签名有多相似」。两个结果看起来矛盾，实际并不矛盾：`E_coverage_and_overlap.md` 第 6 节做了调和，`B_minimal_dimension_subsets.md` 第 5 节给出另一面。
- **`A_taxonomy_structure.md` 与 `G_multi_round_construction.md` 共用类规模分布。** 前者把它作为分类法的一项属性报告；后者用它检验大类是否更难撰写。两者取自同一数据源，数字相同。

## 关于「发现」与「构造」的区分

其中有几份文档报告的数字度量的是分类法如何建成，而不是它包含什么。凡属此类的，文档都会明确说明，论文也是如此：

| 数字 | 出处 | 性质 |
|---|---|---|
| 163/163 最小子集可行性 | `B_minimal_dimension_subsets.md` §4 | 聚类步骤的同义反复 |
| 150 / 174 消融计数 | `A_taxonomy_structure.md` §7 | 消融，不是验证 |
| 163/163 OAS 生成一致性 | 未在论文报告 | 构造性产物 |
| 134 / 163 审阅者批准 | `G_multi_round_construction.md` §7 | 审阅者批准率，不是准入率 |
| 86.0% 降级解析 | `F_event_to_category.md` §2 | 事后规则，未经金标准验证 |

真正承重的发现是那些不在上表之列的：关系分布与 DI、分层 ATR 覆盖、最小子集构成、编译目标中的映射缺口、以及维度级与类级一致性之间的 κ 分歧。

## 引用的数据文件

每份分析都写明它读取的数据文件。全部位于 `../data/` 与 `../taxonomy/`，另外还有 `../oas/` 下的 OAS 文档。字段定义见各数据目录的 `README.md`（`../taxonomy/`、`../oas/`、`../rules/`、`../data/`）；论文位置到文件的映射见 [`../docs/PAPER_MAPPING.md`](../docs/PAPER_MAPPING.md)。
