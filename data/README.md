# `data/`

This directory holds the flat data behind **every number in the paper**: the four-dimensional decomposition of each source entry, the ATD relation judgement for all 163 classes, the ATR coverage check, and the pairwise similarity of every class pair. All files are flat formats (JSON Lines, CSV) that a program can read directly; intermediate drafts and raw model-call logs are not here.

Field-by-field documentation is in the tables below. For where each number appears in the paper, see `docs/PAPER_MAPPING.md`. Each data file's statistical conventions are also stated at the top of its corresponding document in `analysis/`.

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md). Both describe the same files.

---

## 1. File list

| File | Rows | Size | Format and encoding | Backs |
|---|---:|---:|---|---|
| `entries.jsonl` | 356 | 218,572 B | JSONL, UTF-8 without BOM | §VI-A corpus composition, Table II |
| `decomposition.jsonl` | 356 | 135,763 B | JSONL, UTF-8 without BOM | §VI-A decomposition and adjudication, §III-B method |
| `atd_relation.jsonl` | 163 | 614,282 B | JSONL, UTF-8 without BOM | §VI-C minimal subsets, §VI-D relation to ATD |
| `atr_coverage.jsonl` | 163 | 88,055 B | JSONL, UTF-8 without BOM | §VI-D the 19.0% coverage rate and the stratified control |
| `overlap_matrix.csv` | 13,203 (plus one header row) | 2,881,322 B | CSV, **UTF-8 with BOM** | §VI-F coverage and class overlap |

> The CSV uses UTF-8 with a BOM so that Excel and WPS recognise non-ASCII content correctly. The JSONL files use UTF-8 without a BOM so that `json.loads` can parse them line by line.

---

## 2. `entries.jsonl` — the five sources flattened into one entry table

One row per source entry. This is **the first stage of the whole pipeline** and the output of `scripts/s1a_build_entries.py`.

It exists for a practical reason: `decomposition.jsonl` records the four-dimensional decomposition only, and carries no entry text, while the class-semantics stage needs a definition. With this file in the repository, a reader does not have to fetch the five upstreams before running the pipeline.

**Fields (4)**

| Field | Type | Meaning |
|---|---|---|
| `source` | string | `atlas` / `atd` / `avid` / `cwe` / `owasp_asi` |
| `source_id` | string | The identifier used within that source |
| `name` | string | Entry name |
| `definition` | string | Entry definition text, after the normalisation described below |

**How this differs from the upstream text (two rules, both implemented and verifiable in `scripts/s1a_build_entries.py`)**

| Source | Treatment |
|---|---|
| ATLAS / ATD / AVID / CWE | Markdown link syntax is reduced to its label (`[Reconnaissance](/tactics/AML.TA0002)` becomes `Reconnaissance`); runs of spaces collapse to one |
| OWASP ASI | That source publishes no per-entry definition, so the definition sentence is lifted from the official page. Lifting leaves artefacts: an en dash where a hyphen belongs, `e.g` without its period, a space before clause punctuation. All are repaired |

The ten OWASP ASI entries additionally carry the prefix `(OWASP ASI official page sentence; this entry has no per-entry definition)` in their single-member class definitions in `taxonomy/classes.jsonl`, marking the text as a lifted sentence rather than a definition. That prefix is added by the class-semantics stage, so it is not present in this file.

**Reproducing it**

```bash
# rebuild from the five sources and compare against this file, record by record
python scripts/s1a_build_entries.py --sources <five-source-dir> --check data/entries.jsonl
```

Verified: 356 of 356 records identical.

All 356 records carry a non-empty definition. This file and `decomposition.jsonl` correspond one to one on `source` + `source_id`.

---

## 3. `decomposition.jsonl` — four-dimensional decomposition of the 356 source entries

One row per source entry (ATLAS 208, ATD 81, AVID 40, CWE 17, OWASP ASI 10; 356 in total). This is the input to clustering and the underlying data for every count in §VI-A.

**Fields (14)**

| Field | Type | Meaning |
|---|---|---|
| `source` | string | Source identifier: `atlas` / `atd` / `avid` / `cwe` / `owasp_asi` |
| `source_id` | string | The identifier used within that source |
| `name` | string | Entry name, as published upstream |
| `surface` | string | Judged attack surface |
| `mechanism` | string | Judged mechanism |
| `effect` | string | Judged effect |
| `obspoints` | array\<string\> | Judged set of observation points |
| `confidence` | number | Mean confidence across the decomposition of this entry |
| `rationale` | string | Adjudication note. Empty for most entries; where non-empty it is the human adjudicator's note, **carried verbatim** |
| `adjudicated_by` | string | `llm_consensus` (accepted on a five-model majority) or `human` (hand-adjudicated) |
| `sample_id` | string | Entry identifier of the form `atlas::AML.T0004` |
| `n_valid_votes` | number | Number of valid votes (5 for every entry) |
| `agreement` | string | `unanimous` / `majority` / `no_majority` |
| `text_quality` | string | Quality of the upstream text: `ok` / `context_only` / `title_only` |

**Counts you can check directly**

- `adjudicated_by == "human"`: 32 (9.0%); `llm_consensus`: 324. Matches §VI-A, "324 accepted, 32 hand-adjudicated (9.0%)".
- `n_valid_votes`: 5 for every entry, matching §VI-A's five-model verdict.
- `text_quality`: `ok` 345, `context_only` 10, `title_only` 1.

**On the `unanimous` calibre in the `agreement` column (important)**

This column counts **28** `unanimous` entries, while §VI-A reports *97 entries (27.2%) unanimous*. The two differ because the calibres differ, and both are measured values:

- The paper's 97 counts entries where the three **scalar** dimensions, surface, mechanism and effect, were unanimous (97/356 = 27.2%).
- This column's 28 requires unanimity on those three **and** on the observation-point set, which is the stricter four-dimension reading (28/356 = 7.9%).
- 88 entries are unanimous on the observation-point set taken alone.

The nesting `unanimous ⊂ majority` holds: 28 + 296 + 32 = 356. Say which calibre you are using when you report from this column, and do not mix it with the paper's 97.

---

## 4. `atd_relation.jsonl` — relation of each of the 163 classes to ATD

One row per class (`ATI-C0001` to `ATI-C0163`). Besides the ATD relation judgement, this file carries everything the minimal-subset search (§VI-C) and the differentiation index need.

**Fields (15)**

| Field | Type | Meaning |
|---|---|---|
| `candidate_id` | string | Class identifier, `ATI-C####` |
| `definition` | string | English definition of the class |
| `source_ids` | array\<string\> | Identifiers of every member entry of the class |
| `phi` | object | Class centre: the four dimension values (`surface` / `mechanism` / `effect` / `obspoints`) |
| `delta_features` | array | Per-member features that differ from the class centre |
| `minimal_candidates` | array\<object\> | The **minimal dimension combination** that uniquely distinguishes this class, with its values; backs §VI-C |
| `atd_relation` | string | `ATD-equivalent` / `ATD-refined` / `ATD-extended` / `ATD-reorganized` |
| `atd_note` | string | Judgement note for the ATD relation, in **Chinese** (original annotation, untranslated) |
| `atr_relation` | string | `ATR-covered` / `ATR-gap` |
| `atr_note` | string | Note on ATR coverage, in **Chinese** (original annotation, untranslated) |
| `size` | number | Number of member entries |
| `atd_technique_ids` | array\<string\> | ATD techniques the class is judged against |
| `atd_coverage_note` | string | Longer note on ATD coverage, in **Chinese** (untranslated) |
| `atd_evidence` | array\<object\> | Per-member coverage evidence: `member_ids` / `atd_technique_ids` / `relation_note` (Chinese, untranslated) |
| `atd_relation_votes` | object | Five-model vote distribution for this class's relation, e.g. `{"ATD-reorganized": 4, "ATD-equivalent": 1}` |

**The relation judgement here is the final version**

All 163 classes carry a relation; there are no empty values. The distribution is equivalent 50, refined 12, extended 42, reorganized 59, matching what §VI-D reports.

The six classes whose top vote count in `atd_relation_votes` is 2 or less (`ATI-C0045`, `ATI-C0062`, `ATI-C0075`, `ATI-C0082`, `ATI-C0089`, `ATI-C0117`) are the six that reached no majority and were hand-adjudicated. Their `atd_relation` value is the authoritative one.

---

## 5. `atr_coverage.jsonl` — ATR rule coverage for each of the 163 classes

One row per class, corresponding one to one with `candidate_id` in `atd_relation.jsonl`. **The stratified coverage rates in §VI-D rest entirely on this file**: `atd_relation` fixes the stratum and `atr_relation` fixes whether a rule covers the class, and both are needed. All 163 rows are present and unchanged.

**Fields (15)**

| Field | Type | Meaning |
|---|---|---|
| `cluster_id` | string | Class identifier, `ATI-C####` |
| `definition` | string | Class definition (empty throughout this file; the definitions are in `atd_relation.jsonl`) |
| `size` | number | Number of member entries |
| `phi_obspoints` | array\<string\> | Observation-point set of the class centre |
| `atd_relation` | string | Identical to the column of the same name in `atd_relation.jsonl` (checked 163/163); used for stratification |
| `atd_relation_pending` | boolean | Whether the ATD relation is still undecided (all `false` in the final version) |
| `atr_relation` | string | `ATR-covered` (31) / `ATR-gap` (132) |
| `atr_note` | string | Coverage conclusion, in **Chinese** (untranslated) |
| `atr_rule_count` | number | Number of ATR rules matched (1,205 across all 163 classes) |
| `atr_rule_ids` | array\<string\> | Identifiers of the matched ATR rules |
| `atr_matched_atlas` | array\<string\> | ATLAS identifiers used to link an ATR rule to an ATLAS technique |
| `atr_visible_obspoints` | array\<string\> | Observation points reachable through the detection fields of the ATR rules |
| `atr_blind_obspoints` | array\<string\> | Observation points the ATR rules cannot see |
| `criterion_atlas_link` | boolean | First criterion: is there an ATR rule with an ATLAS link (true for 31 classes) |
| `criterion_obspoint_visible` | boolean | Second criterion: can the ATR detection fields see the class's observation points (true for 147 classes) |

`atr_relation == "ATR-covered"` requires both criteria, so its count equals the 31 classes with `criterion_atlas_link == true`, which is fewer than the 147 with `criterion_obspoint_visible == true`. The stratified rates (equivalent 4/50, refined 1/12, extended 2/42, reorganized 24/59) come from grouping by `atd_relation` and counting `atr_relation`.

---

## 6. `overlap_matrix.csv` — pairwise similarity of the 13,203 unordered class pairs

Every unordered pair of the 163 classes (163 × 162 / 2 = 13,203), one row per pair: 13,203 data rows plus a header row.

**Columns (12)**

| Column | Meaning |
|---|---|
| `cid_a` / `cid_b` | The two class identifiers |
| `jaccard` | Jaccard coefficient between the two classes' element sets |
| `contain_ratio` | Intersection size over the size of the smaller set |
| `relation` | Relation bucket: `cross` 7,125 / `disjoint` 5,078 / `subset` 947 / `equal` 53 |
| `inter_n` | Number of elements in the intersection |
| `union_n` | Number of elements in the union |
| `size_a` / `size_b` | Element count of each class |
| `inter_set` | Intersection elements, written `observation_point:element_type`, semicolon-separated |
| `set_a` / `set_b` | Full element set of each class, same notation |

Elements are written `observation_point:element_type` (for example `prompt:semantic`, `tool_call:exact_string`) and correspond one to one with the discriminative elements in the OAS. The Jaccard median, the threshold sensitivity and the mutual-exclusivity trigger rate in §VI-F are all computed from this file.

---

## 7. What is and is not in these files

The four files are released on a common field set.

- Fields that describe *how* a judgement was reached are not released, such as per-model vote records and adjudication version numbers. They record process rather than conclusion, and the conclusion is fully present in each file's final-value columns.
- One field takes the same constant value across all 163 rows and therefore carries no discriminating information; it is not released.
- The `localhost` strings that appear in these files (for example `DNS-rebinding to a localhost MCP server`) are **descriptions of an attacked target**, part of the attack semantics rather than connection configuration. Removing them would break the data. There are seven: one in `decomposition.jsonl`, six in `atd_relation.jsonl`.
- Chinese adjudication notes inside `rationale` are carried verbatim.

---

## 8. Other contents of this directory

- `annotations/` (planned): the original Chinese annotation and adjudication records alongside a converted version, with a README explaining how the two relate. Not released with this batch. The structured results of human annotation are already in the files above: `adjudicated_by` and `rationale` in `decomposition.jsonl`, `atd_evidence` in `atd_relation.jsonl`, and the Chinese element descriptions in `oas/`.
