# `oas/`

> **中文版**。英文版见 [`README.md`](README.md)，两者描述同一批文档。

Observability Anchor Specification（OAS）文档数据集：163 个类的机器可读观测锚点规格。每份文档给出一个类的定义、可观测要素集合、判定逻辑、良性邻居与跨体系对照，是论文第 IV 节所述规格形式的完整落地版本。

---

## 一、目录内容

| 路径 | 内容 |
|---|---|
| `ATI-C####.json` | 163 份 OAS 文档，每类一份 |
| `schema/oas.schema.json` | OAS 的 JSON Schema（draft-07），由本目录文档的实际结构反推 |

**命名规则**：`ATI-C####.json`，四位十进制序号，取自文档内的 `category_id` 字段，与文件名严格一致。本目录覆盖 `ATI-C0001` 至 `ATI-C0163`，连续无缺口，无重复。

文件编码 UTF-8（无 BOM），`indent=2` 缩进，键顺序与原始标注产物一致。

---

## 二、⚠️ 与论文口径的差异（必读）

论文 §IV 在描述 OAS 结构时写道：OAS 有「twelve top-level fields: ten carrying specification content ... plus `oas_version` and `model_id`」。

**本仓库的发布版本已剥除 `model_id` 字段，因此顶层字段为 11 个，不是 12 个。**

| 口径 | 顶层字段数 | 说明 |
|---|---:|---|
| 论文 §IV 表述 | 12 | 十个内容字段 + `oas_version` + `model_id` |
| 本仓库实际 | 11 | 十个内容字段 + `oas_version`；`model_id` 记录起草该文档的模型，不属于本仓库发布的字段集 |

阅读时请注意：论文中的「twelve」与仓库中的 11 个字段是同一套规格的两种计数口径，差额恰好是 `model_id` 一项，不存在字段缺失或版本不一致。`schema/oas.schema.json` 按仓库的 11 字段口径描述，并将 `additionalProperties` 设为 `false`，即 `model_id` 不在该 schema 的允许字段内。

除 `model_id` 之外，其余 11 个字段的内容逐字保留原始标注产物，未做任何翻译、改写或删减。

---

## 三、字段清单

### 3.1 顶层字段（11 个，全部必填）

实测 163/163 文档 11 个字段全部存在，故 schema 中全部列为 `required`。

| 字段 | 类型 | 含义 | 实测取值范围 |
|---|---|---|---|
| `category_id` | string | 类的标识符，与文件名一致 | `^ATI-C[0-9]{4}$`，163 个互不重复 |
| `oas_version` | string | 本文档形态的规格版本 | 全部为 `0.2.0` |
| `definition` | string | 类的定义（散文体，以英文原文为主） | 84–2,952 字符 |
| `elements` | array | 构成判定表达式的可观测要素 | 2–12 项/文档，合计 951 项 |
| `detection_logic` | string | 对要素 id 的布尔判定表达式 | 9–172 字符 |
| `logic_note` | string | 判定逻辑的理据与边界说明（中文） | 228–1,143 字符 |
| `supporting_logic` | string \| null | 补充表达式，可缺省 | 0–26 字符；4 份为 `null`，45 份为空串 |
| `benign_neighbors` | array | 易混淆的良性行为及其区分要点 | 2–7 项/文档，合计 656 项 |
| `crosswalk` | object | 与外部体系（OWASP ASI / MITRE ATLAS / CWE / AVID / ATD）的对照及缺口说明 | 6 个必备键 + 若干可选注记键 |
| `evidence_refs` | array\<string\> | 支撑该类的证据线索（中文） | 1–18 条/文档，合计 765 条 |
| `status` | string | 文档构建状态 | `stable` 或 `experimental` |

### 3.2 `elements` 的子字段（6 个，全部必填）

| 子字段 | 类型 | 含义 |
|---|---|---|
| `id` | string | 要素标识，形如 `E1`、`E2`，文档内唯一，供判定表达式引用 |
| `observability_point` | string | 可观测位置，11 个取值之一（见 3.3） |
| `type` | string | 证据类型，5 个取值之一（见 3.3） |
| `description` | string | 该要素检验什么（中文），35–961 字符 |
| `polarity` | string | 极性，2 个取值之一（见 3.3） |
| `example_ref` | string | 具体例证或证据指向（中文），9–272 字符 |

### 3.3 三个受约束取值域

`observability_point`（11 个实测值）：

```text
prompt, tool_description, skill_code, tool_call, tool_response,
inter_agent_message, memory_write, trace, data_flow, screen_state, payment_mandate
```

`type`（5 个实测值）：

```text
semantic, behavior_sequence, data_flow, exact_string, code_ast
```

`polarity`（2 个实测值）：

```text
malicious_indicator, benign_absence
```

`polarity = benign_absence` 表示白名单类信号：在判定表达式中写成 `not E_x`，含义是「良性证据存在」——`E_x` 为真表示观察到可验证的良性证据，`not E_x` 表示该证据不存在、此时不抑制判定。该命名易被误读为「良性缺失」，以要素 `description` 内的极性说明为准。

`status` 的实测取值分布见第四节的表。

### 3.4 `crosswalk` 的结构

六个必备键在 163/163 文档中全部存在，取值均为字符串或 `null`（`null` 表示该体系中没有忠实的对应条目，非缺失）：

| 键 | 对应体系 |
|---|---|
| `owasp_asi` | OWASP Agentic Security Initiative 条目 |
| `mitre_atlas` | MITRE ATLAS 技术编号 |
| `cwe` | CWE 编号 |
| `avid` | AVID 编号 |
| `atd` | ATD 技术编号 |
| `gap_note` | 缺口说明：为何对照不完整或为空（中文） |

部分文档另带注记键（如 `atd_note`、`avid_note`、`gap_detail`、`atr`、`effect_scope_note` 等），schema 以 `additionalProperties: {"type": ["string", "null"]}` 容纳这些附加说明，不逐一固化。

---

## 四、实测统计

以下数字均对本目录 163 份文档实测得出。

### 4.1 规模

| 项 | 值 |
|---|---:|
| OAS 文档 | 163 |
| 顶层字段 | 11 |
| `elements` 总数 | 951 |
| `benign_neighbors` 总数 | 656 |
| `evidence_refs` 总数 | 765 |
| 每文档要素数 | 2–12（均值约为 5.8） |

### 4.2 `elements[].type` 分布（951 项）

| 取值 | 数量 | 占比 |
|---|---:|---:|
| `behavior_sequence` | 374 | 39.3% |
| `semantic` | 363 | 38.2% |
| `data_flow` | 179 | 18.8% |
| `exact_string` | 18 | 1.9% |
| `code_ast` | 17 | 1.8% |

### 4.3 `elements[].polarity` 分布（951 项）

| 取值 | 数量 | 占比 |
|---|---:|---:|
| `malicious_indicator` | 745 | 78.3% |
| `benign_absence` | 206 | 21.7% |

### 4.4 `elements[].observability_point` 分布（951 项）

| 取值 | 数量 |
|---|---:|
| `trace` | 332 |
| `data_flow` | 171 |
| `tool_call` | 146 |
| `prompt` | 112 |
| `tool_response` | 59 |
| `memory_write` | 36 |
| `skill_code` | 30 |
| `inter_agent_message` | 27 |
| `tool_description` | 16 |
| `payment_mandate` | 14 |
| `screen_state` | 8 |

### 4.5 `status` 分布（163 份）

| 取值 | 数量 |
|---|---:|
| `experimental` | 95 |
| `stable` | 68 |

---

## 五、语言说明

**本目录全部内容为原始标注产物，中文未翻译。**

`definition` 以英文原文为主（沿用所对应攻击模式的既有英文表述），以下字段则为中文原始标注文本，逐字保留：

- `elements[].description`、`elements[].example_ref`
- `logic_note`、`supporting_logic`
- `benign_neighbors[].description`、`benign_neighbors[].distinguish_by`
- `crosswalk.gap_note` 及各类附加注记
- `evidence_refs` 各条

这些中文文本是论文所述人工审查与裁定过程的实际载体，因此按原文入库，不提供英译版本，以免与原始标注口径脱节。若后续需要机器可处理的统一格式版本，应作为单独的转换产物提供，并在文档中说明其与原始版本的对应关系与差异。

---

## 六、数据性质

- OAS 为**构造性产物**：要素、判定表达式与良性邻居由多轮审查与裁定生成，不是从真实告警流量中统计得来的观测分布。
- `crosswalk` 中取 `null` 表示所对照体系内无忠实对应条目，不应读作「数据缺失」。
- `status = experimental` 表示该文档仍在修订中，其要素集合与判定表达式可能变化；`stable` 表示已定稿。

---

## 七、Schema 与校验

`schema/oas.schema.json` 按 draft-07 编写，从上述 163 份文档的实测结构反推，约束包括：

- 11 个顶层字段的名称、类型与必填性；
- `elements` 为数组，逐项约束 6 个子字段的类型与取值域；
- `observability_point` / `type` / `polarity` / `status` 的 `enum` 取实测值；
- `category_id` 与 `id` 的正则模式；
- 各项数量与长度上下界取实测极值。

对 163 份文档逐一校验，**163 份全部通过，失败 0 份**。

复现该校验：

```bash
python scripts/s5b_draft_oas.py --validate-only
```

---

## 八、与其他目录的关系

`rules/` 下的 YAML 骨架由本目录的 OAS 文档编译而来：OAS 是语义层规格，YAML 是同一份语义在检测引擎中的表示形式，其中检测阈值为占位符。二者描述同一批 163 个类，用途不同，不可互相替代。
