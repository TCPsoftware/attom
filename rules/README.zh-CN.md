# `rules/`

> **中文版**。英文版见 [`README.md`](README.md)，两者描述同一批文件。

由 OAS 编译出的 ATR 兼容**规则骨架（rule skeleton）**：163 份 YAML，一类一份，与 `oas/` 下的 163 份 OAS 文档严格一一对应。

- `ATI-########.yaml` ×163：文件名即该类在发布编号体系中的编码 ID（surface / mechanism / observation-point 三段码）。
- 每份文件的 `oas_source` 字段给出与之对应的起草标签 `ATI-C####`，可直接定位到 `oas/ATI-C####.json`；163 份文件的 `oas_source` 互不重复，与 `oas/` 的 163 个文件构成完整双射，无遗漏、无多余。
- 字段含义见本文件下方的字段清单；复现步骤见 `docs/REPRODUCE.md`；编译方法见论文第 VI-E 节。

---

## 一、核心声明：这些是 rule skeleton，不是可运行规则

**每一份文件中 `detection.conditions[].value`（即检测值）全部是 `TODO_REGEX_Ex` 形式的占位符**，实测 807 个条件无一例外；`compile_status` 字段在 163 份文件中全部为 `skeleton`。

论文 §VI-E 对此的表述是逐字的：

> All 163 OAS documents compile to an ATR-compatible rule skeleton, a 100.0\% rate, with no class failing on expression syntax, structural omission, or element type. We stress the scope: the output is a skeleton whose detection values are placeholders, since producing runnable rules is a generation task rather than a taxonomy task.

因此本目录的阅读口径是：

- **编译验证的是结构兼容性，不是检测有效性。** 163/163 说明的是每个 OAS 都能在不丢失判别要素的前提下转入 ATR 的规则结构（要素→条件、极性→`not`、观测点→检测字段、布尔式→表达式），**不说明任何一类在真实环境中被检出**。
- 占位符不是数据缺陷，而是 skeleton 的本质：补齐检测值是下游的生成任务（正则/embedding/LLM 判定器），不属于分类法产出的范围。
- 因此文件中出现 `TODO_REGEX_E1` 之类字串，**不得**视为未清洗的残留，也**不得**在引用本目录时按"可运行规则"表述。

---

## 二、编译状态实测分布

`compile_status`（字段）与文件头注释块中的"编译状态"行取值一致，163 份全部相同：

| 取值 | 份数 | 占比 |
|---|---:|---:|
| `skeleton` | 163 | 100.0% |

其余一致性字段（163 份全部同值）：`rule_version` 1、`status` `draft`、`oas_version` `0.2.0`、`schema_version` `0.1`、`maturity` `test`、`severity` `high`、`confidence` 50、`response.actions` `["alert"]`、`response.auto_response_threshold` `high`。`detection_tier` 有两种取值：`pattern+embedding` 129 份、`pattern` 34 份。

---

## 三、`compile_reasons` 的典型原因分类（实测统计）

`compile_reasons` 为分号分隔的中文短语串，逐条列出该骨架无法机械补齐检测值的原因；文件头注释块的"待人工补充原因"子项与之逐条一致（同序同值，163 份无一处差异）。按短语归并，163 份文件共出现 5 类原因、497 条：

| 原因（原文） | 出现份数 | 含义 |
|---|---:|---|
| 观测点无 ATR 对应字段 | 130 | 该类的证据出现在 ATR 检测字段词表覆盖不到的观测点上，字段层面无法表达 |
| 语义判定需 embedding/LLM tier | 129 | 判别条件依赖语义理解，正则无法表达，需更高检测层级 |
| 行为序列需跨轮次状态机 | 127 | 判别条件依赖多轮之间的顺序或状态迁移，非单条消息可判 |
| 数据流分析需污点追踪 | 99 | 判别条件依赖污点传播关系，需数据流分析支持 |
| 代码 AST 需解析器 | 12 | 判别条件落在技能/工具代码结构上，需 AST 解析 |

单个文件携带的原因条数分布：1 条 8 份、2 条 27 份、3 条 80 份、4 条 45 份、5 条 3 份；原因短语的排列组合共 20 种不同顺序。第一项（`观测点无 ATR 对应字段`）与论文 §VI-E 的结论一致——该节实测十一个观测点中没有任何一个在编译目标里有专属检测字段，四个降级到通用 `content` 字段、两个无字段可用。

---

## 四、`condition_expr` 与 ATR 原生布尔格式的关系

ATR 原生格式的 `condition` 只支持 `any` / `all` 两种量词，无法直接表达"若干要素与、若干要素或、另需排除良性抑制项"的混合逻辑。本编译器对此做了**一处扩展**，并在每份文件中自带说明：

- `condition: "expr"`：163 份文件全部为该值，指示下游按表达式求值，而非按 `any`/`all` 量词迭代。
- `condition_expr`：以条件 id（`C1`、`C2`…）为变量的布尔表达式，163 份各不相同者 96 种，长度 8–195 字符；其中 150 份含 `not` 项（对应良性抑制要素），13 份不含。
- `condition_note`：163 份全部为同一句说明——`condition: expr 为本编译器扩展；ATR 原生仅支持 any/all，需按 condition_expr 的布尔表达式求值`。
- 注释块中另保留 `# OAS detection_logic 原始表达式：` 一行，给出 OAS 侧的原始逻辑式（变量为 `E1`…`E12`），与 `condition_expr` 的条件 id 逐项对应，便于回溯。

**含义**：`expr` 是编译器扩展值，任何只接受 `any`/`all` 的 ATR 消费端在读入本目录前必须自行加上表达式求值分支，否则会把 `condition` 当作未知量词。这是一处已知的格式不兼容，不是数据错误，因此保留原值并附注说明，未改写为 `any`/`all`。

---

## 五、字段清单

顶层共 16 个键，163 份文件键名与键序完全一致（按出现顺序）：

| 字段 | 类型 | 说明 |
|---|---|---|
| `title` | string | 类名摘要（英文，取自类定义前 120 字符；142 份恰为 120 字符、121 份在词中间断开，其余 21 份因定义本身不足 120 字符而在句末标点处结束，属截断而非语法问题） |
| `id` | string | 规则 ID，`E4-ATI-########`，后缀与文件名一致 |
| `rule_version` | int | 规则版本，全部为 1 |
| `status` | string | 规则生命周期状态，全部为 `draft` |
| `oas_source` | string | 对应 OAS 的起草标签 `ATI-C####`，163 个互不重复 |
| `oas_version` | string | OAS 版本，全部为 `0.2.0` |
| `schema_version` | string | 规则 schema 版本，全部为 `0.1` |
| `detection_tier` | string | 该规则所需检测能力档位：`pattern` / `pattern+embedding` |
| `maturity` | string | 成熟度，全部为 `test` |
| `severity` | string | 严重度，全部为 `high` |
| `references` | mapping | 跨体系对照编号：`atd`（ATD 技术号）、`cwe`（CWE 号）、`owasp_agentic`（ASI 编号）、`mitre_atlas`（ATLAS 技术号），键按类各自存在；其中 1 份无任何 crosswalk 关联，写作 `note: "无 crosswalk 关联"` |
| `detection` | mapping | 检测逻辑主体，见下 |
| `response` | mapping | `actions`（全部 `alert`）与 `auto_response_threshold`（全部 `high`） |
| `confidence` | int | 置信度，全部为 50 |
| `compile_status` | string | 编译状态，全部为 `skeleton` |
| `compile_reasons` | string | 骨架待补原因，分号分隔，见第三节 |

`detection` 子结构：

| 字段 | 类型 | 说明 |
|---|---|---|
| `conditions[]` | array | 逐要素展开的检测条件，163 份共 807 条，单份 2–12 条（均值 4.95） |
| `conditions[].id` | string | 条件 id，`C1`…`Cn`，被 `condition_expr` 引用 |
| `conditions[].element` | string | 对应 OAS 判别要素编号 `E1`…`E12`，实测 12 个取值；162 份在单份内不重复，1 份（`ATI-03040006.yaml`，10 个条件）中 `E6` 出现两次 |
| `conditions[].field` | string | 检测字段：`content`（512 条）、`tool_args`（127）、`user_input`（100）、`tool_response`（53）、`tool_description`（15） |
| `conditions[].operator` | string | 匹配算子，全部为 `regex` |
| `conditions[].value` | string | 检测值，**全部为 `TODO_REGEX_E1`–`TODO_REGEX_E12` 占位符**（值与 `element` 严格对应） |
| `conditions[].intent` | string | 极性标注，204 条条件带此键，取值均为 `benign_suppressor（原表达式取 not）`；其余 603 条无此键（即恶意要素）。与 OAS 侧 `elements[].polarity` 交叉核对，204 条中 203 条对应 `benign_absence`、1 条对应 `malicious_indicator`（该要素在原始逻辑式中同时以 `not E6` 与 `E6` 两种极性出现，编译为两条条件，故只有取 `not` 的那条带此标注）；另 2 条 `benign_absence` 要素未带该标注，其原始逻辑式本就直接以正极参与合取，未对其取 `not` |
| `conditions[].compile_note` | string | 编译侧说明，形如 `需人工补：obs=trace type=semantic static=False`；799 条有值，8 条缺省 |
| `conditions[].description` | string | 该要素的可观测判据（中文原文），807 条全部非空 |
| `condition_expr` | string | 布尔表达式，见第四节，163 份全部存在 |
| `condition` | string | 固定为 `"expr"`，见第四节 |
| `condition_note` | string | 对 `expr` 扩展的说明，163 份同文 |
| `false_positives` | array | 良性误报排除说明（中文原文），163 份共 635 条，单份 2–5 条 |

`compile_note` 中的 `obs=` 取值即 OAS 观测点，实测 11 个，按条件条数排序：`trace` 269、`data_flow` 141、`tool_call` 124、`prompt` 97、`tool_response` 52、`memory_write` 32、`skill_code` 26、`inter_agent_message` 24、`tool_description` 15、`payment_mandate` 12、`screen_state` 7（807 条条件中 799 条带此注记，余 8 条缺省）。`type=` 为要素类型，实测 5 个取值：`semantic` 334、`behavior_sequence` 286、`data_flow` 157、`code_ast` 17、`exact_string` 5。

---

## 六、中文内容与保留原则

`conditions[].description`（807 条）、`false_positives`（635 条）、`compile_reasons`（163 条）以及文件头注释块，均为原始标注产物，**按原文保留，不翻译、不改写语义**。三个理由：

1. 它们是人工审查与裁决过程的实际载体，转写会引入二次解释；
2. 论文所述的人工判据正是以这些中文表述为据；
3. 中文与英文字段（`title`、`references` 中的标准编号）在同一文件中并存，是有意保留的两种表示，不是未完成的本地化。

`references` 中的 ATD / CWE / OWASP ASI / MITRE ATLAS 编号为上游标准编号，原样保留，供跨体系对照检索。

---

## 七、已知局限与阅读提示

1. **占位符不可用**：见第一节，`value` 全部为占位符，任何自动化流程读入后必须自行补齐检测值才能运行。
2. **`condition: "expr"` 非原生值**：见第四节，需自定义求值，不支持 `any`/`all` 的读取器会解析失败。
3. **`title` 截断**：标题取自类定义前 120 字符，142 份恰为 120 字符（其中 121 份在词中间断开，19 份止于空格，2 份止于标点），其余 21 份因定义本身不足 120 字符而在句末句点处自然结束，无一例出现语法问题。类名全文与完整定义见 `taxonomy/classes.jsonl` 的 `class_name` / `class_description`。
4. **8 条条件无 `compile_note`**：该 8 条的观测点与要素类型需回查对应 OAS 文件。
5. **检测层级分布不均**：`detection_tier` 为 `pattern+embedding` 的 129 份、`pattern` 的 34 份；这一分布由各类的证据落点决定（`compile_note` 中 `obs=trace` 出现 269 次最多，`type=semantic` 334 次最多），不是编译质量差异。

---

## 八、一致性核对方式

本目录可自行核对以下四条（全部为确定性检查，不需要模型或网络）：

1. 文件数 163，且 `oas_source` 集合与 `oas/` 下文件名集合构成一一对应；
2. 每份文件均可被 YAML 解析，顶层 16 键齐备；
3. 每份文件头注释块含 `编译自 OAS ATI-C####（ATI-########）`、`编译状态：skeleton`、`待人工补充原因：` 三项，且原因子项与 `compile_reasons` 逐条一致；
4. 全部 `conditions[].value` 均匹配 `^TODO_REGEX_E\d{1,2}$`，且与同条 `element` 一致。

`scripts/s5_compilation_stats.py` 执行第 1、2、4 项检查，并输出第二、三、五节的统计量。
