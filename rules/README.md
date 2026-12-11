# `rules/`

ATR-compatible **rule skeletons** compiled from the OAS: 163 YAML files, one per class, in strict one-to-one correspondence with the 163 OAS documents under `oas/`.

- `ATI-########.yaml` ×163. The filename is the class's identifier under the released ID scheme: two digits for surface, two for mechanism, four for the observation-point code.
- Each file's `oas_source` field gives the drafting label `ATI-C####` it came from, which locates `oas/ATI-C####.json` directly. The 163 `oas_source` values are all distinct and form a complete bijection with the 163 files in `oas/`: nothing missing, nothing extra.
- Field meanings are in the field reference below; reproduction steps are in `docs/REPRODUCE.md`; the compilation method is discussed in Section VI-E of the paper.

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md). Both describe the same files.

---

## 1. The central claim: these are skeletons, not runnable rules

**In every file, `detection.conditions[].value` (the detection value) is a placeholder of the form `TODO_REGEX_Ex`**: 807 conditions, no exception. `compile_status` is `skeleton` in all 163 files.

Section VI-E of the paper states the scope verbatim:

> All 163 OAS documents compile to an ATR-compatible rule skeleton, a 100.0\% rate, with no class failing on expression syntax, structural omission, or element type. We stress the scope: the output is a skeleton whose detection values are placeholders, since producing runnable rules is a generation task rather than a taxonomy task.

So read this directory with three things in mind:

- **Compilation verifies structural compatibility, not detection effectiveness.** The 163/163 means each OAS transfers into ATR's rule structure without losing its discriminative content (elements become conditions, polarity becomes `not`, observation points become detection fields, boolean logic becomes an expression). It says **nothing** about any class being detected in a real environment.
- Placeholders are not a data defect but the essence of a skeleton. Filling in detection values is a downstream generation task (regex, embedding, LLM judge) and lies outside what a taxonomy produces.
- A string like `TODO_REGEX_E1` appearing in these files **must not** be read as uncleaned residue, and this directory **must not** be described as containing "runnable rules".

---

## 2. Measured distribution of compile status

`compile_status` matches the "编译状态" line in each file's header comment; all 163 are identical:

| Value | Files | Share |
|---|---:|---:|
| `skeleton` | 163 | 100.0% |

Other constant fields across all 163 files: `rule_version` 1, `status` `draft`, `oas_version` `0.2.0`, `schema_version` `0.1`, `maturity` `test`, `severity` `high`, `confidence` 50, `response.actions` `["alert"]`, `response.auto_response_threshold` `high`. `detection_tier` takes two values: `pattern+embedding` in 129 files and `pattern` in 34.

---

## 3. Why each skeleton still needs a human (measured)

`compile_reasons` is a semicolon-separated string of Chinese phrases, one per reason the skeleton's detection values could not be filled in mechanically. It matches the "待人工补充原因" items in each file's header comment, item for item, in the same order, with no difference across the 163 files. Grouping the phrases gives 5 reason types over 497 occurrences:

| Reason (as written) | Files | Meaning |
|---|---:|---|
| 观测点无 ATR 对应字段 (no ATR field for the observation point) | 130 | The class's evidence sits at an observation point the ATR detection-field vocabulary does not cover, so it cannot be expressed at field level |
| 语义判定需 embedding/LLM tier (semantic judgement needs a higher tier) | 129 | The condition depends on meaning, which a regex cannot express |
| 行为序列需跨轮次状态机 (behaviour sequence needs a cross-turn state machine) | 127 | The condition depends on ordering or state transitions across turns, not on one message |
| 数据流分析需污点追踪 (data-flow analysis needs taint tracking) | 99 | The condition depends on taint propagation and needs data-flow analysis |
| 代码 AST 需解析器 (code AST needs a parser) | 12 | The condition lands on skill or tool code structure and needs AST parsing |

Reasons per file: 1 in 8 files, 2 in 27, 3 in 80, 4 in 45, 5 in 3; the phrases appear in 20 distinct orderings. The first reason agrees with §VI-E: none of the eleven observation points has a dedicated detection field in the compilation target, four degrade to the generic `content` field, and two have no usable field.

---

## 4. `condition_expr` and the ATR native boolean format

ATR's native `condition` supports only the quantifiers `any` and `all`, which cannot express "some elements conjunctive, others disjunctive, plus benign suppressors to exclude". The compiler makes **one extension**, documented inside each file:

- `condition: "expr"` — all 163 files. It tells a consumer to evaluate an expression rather than iterate over an `any`/`all` quantifier.
- `condition_expr` — a boolean expression over condition ids (`C1`, `C2`, …). 96 distinct expressions across the 163 files, length 8–195 characters; 150 files contain a `not` term (a benign suppressor), 13 do not.
- `condition_note` — identical in all 163 files: `condition: expr 为本编译器扩展；ATR 原生仅支持 any/all，需按 condition_expr 的布尔表达式求值`.
- The header comment also keeps a line `# OAS detection_logic 原始表达式：` giving the OAS-side expression (variables `E1`…`E12`), corresponding item for item with the condition ids in `condition_expr`, so the mapping can be traced.

**What this means.** `expr` is a compiler extension value. Any ATR consumer that accepts only `any`/`all` must add an expression-evaluation branch before reading this directory, or it will treat `condition` as an unknown quantifier. This is a known format incompatibility, not a data error, which is why the original value is preserved with a note rather than rewritten to `any`/`all`.

---

## 5. Field reference

There are 16 top-level keys, in identical order across all 163 files:

| Field | Type | Meaning |
|---|---|---|
| `title` | string | Class-name summary (English, the first 120 characters of the class definition; 142 files are exactly 120 characters and 121 of those break mid-word, while the remaining 21 end at sentence punctuation because the definition itself is shorter than 120 characters. Truncation, not a syntax problem) |
| `id` | string | Rule id, `E4-ATI-########`, suffix identical to the filename |
| `rule_version` | int | Rule version, 1 throughout |
| `status` | string | Lifecycle status, `draft` throughout |
| `oas_source` | string | Drafting label of the source OAS, `ATI-C####`; 163 distinct values |
| `oas_version` | string | OAS version, `0.2.0` throughout |
| `schema_version` | string | Rule schema version, `0.1` throughout |
| `detection_tier` | string | Detection capability this rule needs: `pattern` / `pattern+embedding` |
| `maturity` | string | Maturity, `test` throughout |
| `severity` | string | Severity, `high` throughout |
| `references` | mapping | Cross-references: `atd`, `cwe`, `owasp_agentic`, `mitre_atlas`, present per class as applicable; one file has no crosswalk link at all and writes `note: "无 crosswalk 关联"` |
| `detection` | mapping | The detection logic body, below |
| `response` | mapping | `actions` (all `alert`) and `auto_response_threshold` (all `high`) |
| `confidence` | int | Confidence, 50 throughout |
| `compile_status` | string | Compile status, `skeleton` throughout |
| `compile_reasons` | string | Why the skeleton needs a human, semicolon-separated; see Section 3 |

The `detection` sub-structure:

| Field | Type | Meaning |
|---|---|---|
| `conditions[]` | array | One detection condition per element; 807 across the 163 files, 2–12 per file (mean 4.95) |
| `conditions[].id` | string | Condition id, `C1`…`Cn`, referenced by `condition_expr` |
| `conditions[].element` | string | The OAS element it came from, `E1`…`E12`; 12 distinct values. Unique within a file in 162 files; in one file (`ATI-03040006.yaml`, 10 conditions) `E6` appears twice |
| `conditions[].field` | string | Detection field: `content` (512 conditions), `tool_args` (127), `user_input` (100), `tool_response` (53), `tool_description` (15) |
| `conditions[].operator` | string | Match operator, `regex` throughout |
| `conditions[].value` | string | Detection value, **always a `TODO_REGEX_E1`–`TODO_REGEX_E12` placeholder**, matching the `element` |
| `conditions[].intent` | string | Polarity note. 204 conditions carry it, always `benign_suppressor（原表达式取 not）`; the other 603 do not (they are malicious indicators). Cross-checked against `elements[].polarity` in the OAS: 203 of the 204 map to `benign_absence` and 1 to `malicious_indicator` (that element appears in the original expression both as `not E6` and as `E6`, compiling to two conditions, so only the negated one carries the note); 2 further `benign_absence` elements do not carry it, because their original expression already used them positively in a conjunction without negation |
| `conditions[].compile_note` | string | Compiler-side note of the form `需人工补：obs=trace type=semantic static=False`; 799 have a value, 8 are absent |
| `conditions[].description` | string | The observable criterion for this element (Chinese), non-empty in all 807 |
| `condition_expr` | string | Boolean expression, see Section 4; present in all 163 files |
| `condition` | string | Fixed at `"expr"`, see Section 4 |
| `condition_note` | string | Note on the `expr` extension, identical in all 163 |
| `false_positives` | array | Benign-false-positive exclusions (Chinese), 635 across the 163 files, 2–5 per file |

The `obs=` value inside `compile_note` is the OAS observation point; 11 distinct values, ordered by condition count: `trace` 269, `data_flow` 141, `tool_call` 124, `prompt` 97, `tool_response` 52, `memory_write` 32, `skill_code` 26, `inter_agent_message` 24, `tool_description` 15, `payment_mandate` 12, `screen_state` 7 (799 of 807 conditions carry this note; 8 do not). `type=` is the element type; 5 distinct values: `semantic` 334, `behavior_sequence` 286, `data_flow` 157, `code_ast` 17, `exact_string` 5.

---

## 6. Chinese content and why it is kept

`conditions[].description` (807), `false_positives` (635), `compile_reasons` (163) and the header comment blocks are all original annotation output, **carried as written: not translated, not reworded**. Three reasons:

1. They are the actual record of the human review and adjudication process; rewriting them would introduce a second layer of interpretation.
2. The human criteria the paper describes rest on exactly these Chinese statements.
3. Chinese and English fields (`title`, and the standard identifiers inside `references`) coexist in the same file on purpose. That is two intended representations, not unfinished localisation.

The ATD, CWE, OWASP ASI and MITRE ATLAS identifiers in `references` are upstream standard identifiers, kept verbatim so they can be searched across systems.

---

## 7. Known limitations and how to read these files

1. **Placeholders are not usable.** See Section 1: every `value` is a placeholder, so any automated pipeline must supply detection values before it can run.
2. **`condition: "expr"` is not a native value.** See Section 4: it needs a custom evaluator, and a reader that supports only `any`/`all` will fail to parse it.
3. **`title` is truncated.** The title is the first 120 characters of the class definition. 142 files are exactly 120 characters (121 break mid-word, 19 end at a space, 2 at punctuation); the remaining 21 end naturally at sentence punctuation because the definition is shorter. No case shows a syntax problem. Full class names and definitions are in `class_name` / `class_description` in `taxonomy/classes.jsonl`.
4. **8 conditions have no `compile_note`.** Their observation point and element type have to be read from the corresponding OAS file.
5. **Detection tier is uneven.** `detection_tier` is `pattern+embedding` in 129 files and `pattern` in 34. The split follows where each class's evidence lands (`obs=trace` is the most frequent at 269, `type=semantic` at 334), not compile quality.

---

## 8. Consistency checks you can run

Four deterministic checks, none of which needs a model or a network:

1. There are 163 files, and the set of `oas_source` values corresponds one to one with the filenames under `oas/`.
2. Every file parses as YAML and carries all 16 top-level keys.
3. Every header comment block contains `编译自 OAS ATI-C####（ATI-########）`, `编译状态：skeleton` and `待人工补充原因：`, and the reason items match `compile_reasons` item for item.
4. Every `conditions[].value` matches `^TODO_REGEX_E\d{1,2}$` and agrees with the `element` of the same condition.

`scripts/s5_compilation_stats.py` performs checks 1, 2 and 4 and reports the counts in Sections 2, 3 and 5.
