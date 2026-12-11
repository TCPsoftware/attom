# `data/`

> **中文版**。英文版见 [`README.md`](README.md)，两者描述同一批文件。

本目录收纳论文中**每一个统计数字**背后的扁平数据：源条目的四维分解、163 个类对 ATD 的关系判定、ATR 规则覆盖核查、以及全部类对的两两相似度。四个文件均为可直接用程序读取的扁平格式（JSONL / CSV），不含嵌套的中间草稿与模型原始调用日志。

逐字段说明见下文各节的字段表；每个数字与论文哪一处对应，见 `docs/PAPER_MAPPING.md`。每份数据在 `analysis/` 对应文档开头另写明统计口径。

---

## 一、文件清单

| 文件 | 数据行数 | 大小 | 格式与编码 | 支撑论文位置 |
|---|---:|---:|---|---|
| `entries.jsonl` | 356 | 218,572 B | JSONL，UTF-8 无 BOM | §VI-A（语料构成）、Table II |
| `decomposition.jsonl` | 356 | 135,763 B | JSONL，UTF-8 无 BOM | §VI-A（分解与裁决）、§III-B（四维分解方法） |
| `atd_relation.jsonl` | 163 | 614,282 B | JSONL，UTF-8 无 BOM | §VI-C（最小判别子集）、§VI-D（与 ATD 的关系） |
| `atr_coverage.jsonl` | 163 | 88,055 B | JSONL，UTF-8 无 BOM | §VI-D（19.0% 覆盖率与分层控制） |
| `overlap_matrix.csv` | 13,203（另 1 行表头） | 2,881,322 B | CSV，**UTF-8 带 BOM** | §VI-F（类覆盖与类间重叠） |

> CSV 用带 BOM 的 UTF-8，是为了让 Excel / WPS 正确识别非 ASCII 内容；JSONL 用无 BOM 的 UTF-8，是为了让 `json.loads` 按行直接解析。

---

## 二、`entries.jsonl` —— 五源装配后的统一条目表

一行一个源条目，**是整条链路的第一阶段产物**，也是 `s1a_build_entries.py` 的输出。它存在的理由很实际：`decomposition.jsonl` 只记录四维分解结果，不带条目原文的定义，而类语义阶段需要定义。有了本文件，读者不必先取回五源上游即可从头跑通。

**字段（4 个）**

| 字段 | 类型 | 说明 |
|---|---|---|
| `source` | string | `atlas` / `atd` / `avid` / `cwe` / `owasp_asi` |
| `source_id` | string | 该来源内部的原始编号 |
| `name` | string | 条目名称 |
| `definition` | string | 条目定义原文，已做下述规范化 |

**与上游原文的差异（两类，均已在 `scripts/s1a_build_entries.py` 中实现并可验证）**

| 来源 | 处理 |
|---|---|
| ATLAS / ATD / AVID / CWE | 去掉 Markdown 链接语法只留 label（`[Reconnaissance](/tactics/AML.TA0002)` → `Reconnaissance`）；连续空格压缩为一个 |
| OWASP ASI | 该源无逐条定义，定义句从官方页正文摘取；摘句会留下 en dash、缺句点的 `e.g`、标点前空格等痕迹，已一并修正 |

OWASP ASI 的 10 条在仓库 `taxonomy/classes.jsonl` 中的单成员类定义还带一个前缀 `(OWASP ASI official page sentence; this entry has no per-entry definition)`，标明该定义是摘句而非正式定义。该前缀由类语义阶段添加，不在本文件里。

**复现**

```bash
# 由五源原始数据重新装配，并与本文件逐条比对
python scripts/s1a_build_entries.py --sources <五源目录> --check data/entries.jsonl
```

实测：356/356 逐字一致，无差异。

356 条全部有非空定义。`decomposition.jsonl` 与本文件按 `source` + `source_id` 一一对应。

---

## 三、`decomposition.jsonl` —— 356 个源条目的四维分解

一行一个源条目（ATLAS 208 条、ATD 81 条、AVID 40 条、CWE 17 条、OWASP ASI 10 条，合计 356）。这是聚类的输入，也是 §VI-A 全部计数的底层数据。

**字段（14 个）**

| 字段 | 类型 | 说明 |
|---|---|---|
| `source` | string | 来源标识：`atlas` / `atd` / `avid` / `cwe` / `owasp_asi` |
| `source_id` | string | 该来源内部的原始编号 |
| `name` | string | 条目名称（原文） |
| `surface` | string | 攻击面维度判定值 |
| `mechanism` | string | 机制维度判定值 |
| `effect` | string | 效果维度判定值 |
| `obspoints` | array\<string\> | 观测点判定值集合 |
| `confidence` | number | 该条目分解的平均置信度 |
| `rationale` | string | 裁决理由。多数条目为空串；有理由的条目为人工裁决时的注记，**原样保留** |
| `adjudicated_by` | string | `llm_consensus`（五模型多数票直接接受）或 `human`（人工裁决） |
| `sample_id` | string | 条目标识，形如 `atlas::AML.T0004` |
| `n_valid_votes` | number | 有效票数（全部为 5） |
| `agreement` | string | `unanimous` / `majority` / `no_majority` |
| `text_quality` | string | 源文本质量：`ok` / `context_only` / `title_only` |

**可直接核对的计数**

- `adjudicated_by == "human"`：32（9.0%）；`llm_consensus`：324。对应 §VI-A「324 accepted, 32 hand-adjudicated (9.0%)」。
- `n_valid_votes`：全部为 5，对应 §VI-A「five-model verdict」。
- `text_quality`：`ok` 345 / `context_only` 10 / `title_only` 1。

**关于 `agreement` 的 `unanimous` 口径（重要）**

本列 `unanimous` 计数为 **28**，而论文 §VI-A 报告「97 entries (27.2%) unanimous」。差异源于口径不同，两者均为实测真值：

- 论文的 97 是「表面 × 机制 × 效果三个标量维度**全票一致**」的条目数（97/356 = 27.2%）。
- 本列 28 是「三个标量维度**且**观测点集合也全票一致」的条目数（28/356 = 7.9%），即四维严格一致。
- 观测点集合单独全票一致的条目为 88 条。

`unanimous ⊂ majority` 的套嵌关系成立：28 + 296 + 32 = 356。使用该列做统计时请注明采用哪一口径，不要与论文的 97 混用。

---

## 四、`atd_relation.jsonl` —— 163 个类对 ATD 的关系判定

一行一个类（`ATI-C0001`–`ATI-C0163`）。除 ATD 关系判定外，本文件同时承载最小判别子集搜索（§VI-C）与差分指数所需的全部字段。

**字段（15 个）**

| 字段 | 类型 | 说明 |
|---|---|---|
| `candidate_id` | string | 类别标识，`ATI-C####` |
| `definition` | string | 该类判据的英文定义 |
| `source_ids` | array\<string\> | 该类全部成员源条目的原始编号 |
| `phi` | object | 类中心，四维取值（`surface` / `mechanism` / `effect` / `obspoints`） |
| `delta_features` | array | 各成员相对类中心的差分特征 |
| `minimal_candidates` | array\<object\> | 能唯一判别该类的**最小维度组合**及其取值；支撑 §VI-C |
| `atd_relation` | string | `ATD-equivalent` / `ATD-refined` / `ATD-extended` / `ATD-reorganized` |
| `atd_note` | string | ATD 关系的**中文**判定说明（原始标注产物，未翻译） |
| `atr_relation` | string | `ATR-covered` / `ATR-gap` |
| `atr_note` | string | ATR 覆盖情况的**中文**说明（原始标注产物，未翻译） |
| `size` | number | 类的成员数 |
| `atd_technique_ids` | array\<string\> | 该类涉及的 ATD 技术编号 |
| `atd_coverage_note` | string | ATD 覆盖度的**中文**长说明（未翻译） |
| `atd_evidence` | array\<object\> | 逐成员的覆盖证据：`member_ids` / `atd_technique_ids` / `relation_note`（中文，未翻译） |
| `atd_relation_votes` | object | 五模型对该类 ATD 关系的投票分布，如 `{"ATD-reorganized": 4, "ATD-equivalent": 1}` |

**ATD 关系判定：本文件为终值版本**

163 类的 `atd_relation` 均已判定、无空值。分布为等价 50 / 细化 12 / 扩展 42 / 重组 59，与论文 §VI-D 报告的一致。

`atd_relation_votes` 中最高票数 ≤ 2 的 6 类（`ATI-C0045`、`ATI-C0062`、`ATI-C0075`、`ATI-C0082`、`ATI-C0089`、`ATI-C0117`）即那 6 个无多数票、经人工裁决的类，其最终取值以 `atd_relation` 列为准。

---

## 五、`atr_coverage.jsonl` —— 163 个类的 ATR 规则覆盖核查

一行一个类，与 `atd_relation.jsonl` 的 `candidate_id` 一一对应。**§VI-D 的分层覆盖率完全建立在本文件上**：`atd_relation` 决定分层、`atr_relation` 决定是否覆盖，两者缺一不可。163 行一条不少、一条不变。

**字段（15 个）**

| 字段 | 类型 | 说明 |
|---|---|---|
| `cluster_id` | string | 类别标识，`ATI-C####` |
| `definition` | string | 类定义（本文件该列实际均为空值，定义见 `atd_relation.jsonl`） |
| `size` | number | 类的成员数 |
| `phi_obspoints` | array\<string\> | 类中心观测点集合 |
| `atd_relation` | string | 与 `atd_relation.jsonl` 同名列完全一致（163/163 已核对），用于分层 |
| `atd_relation_pending` | boolean | 该类的 ATD 关系是否仍待定（终值全为 `false`） |
| `atr_relation` | string | `ATR-covered`（31）/ `ATR-gap`（132） |
| `atr_note` | string | 覆盖结论的**中文**说明（未翻译） |
| `atr_rule_count` | number | 命中的 ATR 规则条数（全部 163 类合计 1,205 条） |
| `atr_rule_ids` | array\<string\> | 命中的 ATR 规则编号 |
| `atr_matched_atlas` | array\<string\> | 建立「ATR 规则 ↔ ATLAS 技术」关联所用的 ATLAS 编号 |
| `atr_visible_obspoints` | array\<string\> | ATR 规则的检测字段所能看到的观测点 |
| `atr_blind_obspoints` | array\<string\> | ATR 规则看不见的观测点 |
| `criterion_atlas_link` | boolean | 判据一：是否存在 ATLAS 关联的 ATR 规则（31 类为 `true`） |
| `criterion_obspoint_visible` | boolean | 判据二：ATR 的检测字段能否看到该类的观测点（147 类为 `true`） |

`atr_relation == "ATR-covered"` 需两个判据同时成立，故计数等于 `criterion_atlas_link == true` 的 31 类，小于 `criterion_obspoint_visible == true` 的 147 类。分层覆盖率（等价 4/50、细化 1/12、扩展 2/42、重组 24/59）即按 `atd_relation` 分组统计 `atr_relation` 得到。

---

## 六、`overlap_matrix.csv` —— 13,203 个无序类对的两两相似度

163 个类的全部无序对（163 × 162 / 2 = 13,203），每对一行，共 13,203 个数据行加 1 行表头。

**列（12 列）**

| 列 | 说明 |
|---|---|
| `cid_a` / `cid_b` | 类对的两个类别标识 |
| `jaccard` | 两个类判据元素集合的 Jaccard 系数 |
| `contain_ratio` | 交集相对较小一方的包含比 |
| `relation` | 关系档位：`cross` 7,125 / `disjoint` 5,078 / `subset` 947 / `equal` 53 |
| `inter_n` | 交集元素数 |
| `union_n` | 并集元素数 |
| `size_a` / `size_b` | 两类的元素数 |
| `inter_set` | 交集元素，`观测点:元素类型` 形式，分号分隔 |
| `set_a` / `set_b` | 两个类的完整元素集合，同上格式 |

元素以 `观测点:元素类型` 表示（如 `prompt:semantic`、`tool_call:exact_string`），与 OAS 中的判别元素一一对应。§VI-F 的 Jaccard 中位数、阈值敏感性、以及互斥性触发率均由本文件直接算出。

---

## 七、字段取舍说明

四个文件按一套统一的字段集发布：

- 不随文件发布的字段是那些只描述判定如何产生的字段，例如逐模型的投票明细与裁决版本号。它们记录的是过程而非结论，结论本身已完整落在各文件的最终取值列中。
- 有一类字段在 163 行中取同一常量，不携带区分信息，故不随文件发布。
- 文件内出现的 `localhost`（如 `DNS-rebinding to a localhost MCP server`、`DNS rebinding 到 localhost 未认证 MCP server`）是**被攻击目标的描述文本**，属于攻击语义的一部分，不是连接配置，删掉会破坏数据语义，故保留。共 7 处：`decomposition.jsonl` 1 处、`atd_relation.jsonl` 6 处。
- `rationale` 中的中文人工裁决注记按原文保留。

---

## 八、目录内其他内容

- `annotations/`（计划中）：人工标注与裁决记录的原始中文版本与格式转换版本，两者的关系与区别见该目录 README。尚未随本批数据发布。人工标注的结果已结构化进上文各文件：`decomposition.jsonl` 的 `adjudicated_by` 与 `rationale`、`atd_relation.jsonl` 的 `atd_evidence`、以及 `oas/` 中的中文要素描述。
