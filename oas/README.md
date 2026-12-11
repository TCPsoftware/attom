# `oas/`

The Observability Anchor Specification (OAS) documents: machine-readable observation anchors for all 163 classes. Each document states a class's definition, the observable elements that make it detectable, the boolean judgement logic, its benign neighbours, and its cross-references to the five external systems. This directory is the complete implementation of the specification form described in Section IV of the paper.

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md). Both describe the same documents.

---

## 1. Directory contents

| Path | Contents |
|---|---|
| `ATI-C####.json` | 163 OAS documents, one per class |
| `schema/oas.schema.json` | JSON Schema (draft-07) for the OAS, reverse-engineered from the actual structure of the documents here |

**Naming.** `ATI-C####.json`, a four-digit decimal sequence taken from the document's own `category_id` and identical to the file stem. The directory covers `ATI-C0001` through `ATI-C0163`, continuous and without duplication.

Encoding is UTF-8 without BOM, `indent=2`, and the key order matches the original annotation output.

---

## 2. How this differs from the paper (read this first)

Section IV of the paper describes the OAS structure as having "twelve top-level fields: ten carrying specification content ... plus `oas_version` and `model_id`".

**The released documents here have the `model_id` field removed, so they carry 11 top-level fields, not 12.**

| Calibre | Top-level fields | Contents |
|---|---:|---|
| Paper, Section IV | 12 | Ten content fields + `oas_version` + `model_id` |
| This repository | 11 | Ten content fields + `oas_version`; `model_id` recorded which model drafted the document and is not part of the released field set |

The paper's "twelve" and the 11 fields here are two ways of counting the same specification, and the difference is exactly `model_id`. No field is missing and there is no version mismatch. `schema/oas.schema.json` describes the 11-field set and sets `additionalProperties` to `false`, so `model_id` is not an allowed field under that schema.

Apart from `model_id`, all 11 fields carry the original annotation output verbatim, with no translation, rewriting or deletion.

---

## 3. Field reference

### 3.1 Top-level fields (11, all required)

All 163 documents carry all 11 fields, so the schema marks all of them `required`.

| Field | Type | Meaning | Observed range |
|---|---|---|---|
| `category_id` | string | Class identifier, identical to the file stem | `^ATI-C[0-9]{4}$`, 163 distinct |
| `oas_version` | string | Specification version of this document form | `0.2.0` for all |
| `definition` | string | Class definition, in prose, mostly English source text | 84–2,952 characters |
| `elements` | array | Observable elements that make up the judgement expression | 2–12 per document, 951 in total |
| `detection_logic` | string | Boolean expression over element ids | 9–172 characters |
| `logic_note` | string | Rationale and boundary notes for the expression (Chinese) | 228–1,143 characters |
| `supporting_logic` | string \| null | Optional supplementary expression | 0–26 characters; `null` in 4 documents, empty string in 45 |
| `benign_neighbors` | array | Benign activities that resemble the class, with the distinction that separates them | 2–7 per document, 656 in total |
| `crosswalk` | object | Cross-references to OWASP ASI / MITRE ATLAS / CWE / AVID / ATD, plus a gap note | 6 required keys plus optional note keys |
| `evidence_refs` | array\<string\> | Evidence pointers supporting the class (Chinese) | 1–18 per document, 765 in total |
| `status` | string | Construction status of the document | `stable` or `experimental` |

### 3.2 Sub-fields of `elements` (6, all required)

| Sub-field | Type | Meaning |
|---|---|---|
| `id` | string | Element identifier of the form `E1`, `E2`; unique within the document and referenced by the expression |
| `observability_point` | string | Where the element is visible; one of 11 values (see 3.3) |
| `type` | string | Kind of evidence; one of 5 values (see 3.3) |
| `description` | string | What the element tests for (Chinese), 35–961 characters |
| `polarity` | string | One of 2 values (see 3.3) |
| `example_ref` | string | A concrete example or evidence pointer (Chinese), 9–272 characters |

### 3.3 Three constrained value domains

`observability_point` (11 observed values):

```text
prompt, tool_description, skill_code, tool_call, tool_response,
inter_agent_message, memory_write, trace, data_flow, screen_state, payment_mandate
```

`type` (5 observed values):

```text
semantic, behavior_sequence, data_flow, exact_string, code_ast
```

`polarity` (2 observed values):

```text
malicious_indicator, benign_absence
```

`polarity = benign_absence` marks a whitelist-style signal: in the expression it is written `not E_x`, meaning "benign evidence is present". `E_x` being true means verifiable benign evidence was observed; `not E_x` means that evidence was not found, and in that case the judgement is not suppressed. The name can be misread as "benign absence", so the polarity note inside each element's `description` is the authority.

The observed distribution of `status` is in Section 4.

### 3.4 Structure of `crosswalk`

All six required keys are present in all 163 documents. Each value is a string or `null`, where `null` means the external system has no faithful counterpart, not that data is missing.

| Key | External system |
|---|---|
| `owasp_asi` | OWASP Agentic Security Initiative entry |
| `mitre_atlas` | MITRE ATLAS technique identifier |
| `cwe` | CWE identifier |
| `avid` | AVID identifier |
| `atd` | ATD technique identifier |
| `gap_note` | Why the mapping is incomplete or null (Chinese) |

Some documents carry additional note keys such as `atd_note`, `avid_note`, `gap_detail`, `atr` and `effect_scope_note`. The schema accommodates these through `additionalProperties: {"type": ["string", "null"]}` rather than fixing each one.

---

## 4. Measured statistics

Every number below was measured over the 163 documents in this directory.

### 4.1 Scale

| Quantity | Value |
|---|---:|
| OAS documents | 163 |
| Top-level fields | 11 |
| `elements` total | 951 |
| `benign_neighbors` total | 656 |
| `evidence_refs` total | 765 |
| Elements per document | 2–12 (mean about 5.8) |

### 4.2 `elements[].type` distribution (951 elements)

| Value | Count | Share |
|---|---:|---:|
| `behavior_sequence` | 374 | 39.3% |
| `semantic` | 363 | 38.2% |
| `data_flow` | 179 | 18.8% |
| `exact_string` | 18 | 1.9% |
| `code_ast` | 17 | 1.8% |

### 4.3 `elements[].polarity` distribution (951 elements)

| Value | Count | Share |
|---|---:|---:|
| `malicious_indicator` | 745 | 78.3% |
| `benign_absence` | 206 | 21.7% |

### 4.4 `elements[].observability_point` distribution (951 elements)

| Value | Count |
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

### 4.5 `status` distribution (163 documents)

| Value | Count |
|---|---:|
| `experimental` | 95 |
| `stable` | 68 |

---

## 5. Language

**Everything in this directory is original annotation output and the Chinese is untranslated.**

`definition` is mostly English source text, carried over from the existing English description of the corresponding attack pattern. The following fields hold Chinese annotation text, carried verbatim:

- `elements[].description`, `elements[].example_ref`
- `logic_note`, `supporting_logic`
- `benign_neighbors[].description`, `benign_neighbors[].distinguish_by`
- `crosswalk.gap_note` and the various additional note keys
- every entry in `evidence_refs`

That Chinese text is the actual record of the human review and adjudication the paper describes, so it is released as written. No English translation is provided, because a translation would drift away from the annotation calibre. If a machine-processable uniform-language version is ever needed, it should be released as a separate converted artefact with a README stating how it corresponds to, and differs from, the original.

---

## 6. What kind of data this is

- The OAS is a **constructed artefact**. Its elements, expressions and benign neighbours came from multi-round review and adjudication, not from counting observations in real alert traffic.
- A `null` in `crosswalk` means the external system has no faithful counterpart. It should not be read as missing data.
- `status = experimental` means the document is still being revised, so its element set and expression may change; `stable` means it is settled.

---

## 7. Schema and validation

`schema/oas.schema.json` is written to draft-07 and reverse-engineered from the measured structure of the 163 documents. It constrains:

- the name, type and required-ness of the 11 top-level fields;
- `elements` as an array, with each of its 6 sub-fields constrained in type and value domain;
- `enum` for `observability_point`, `type`, `polarity` and `status`, taken from observed values;
- the regex patterns for `category_id` and `id`;
- count and length bounds, taken from observed extremes.

Validating all 163 documents one by one: **163 pass, 0 fail**.

Reproduce that check with:

```bash
python scripts/s5b_draft_oas.py --validate-only
```

---

## 8. Relation to the other directories

The YAML skeletons under `rules/` are compiled from the OAS documents here. The OAS is the semantic specification; the YAML is the same semantics expressed in a detection engine's format, with detection values left as placeholders. The two describe the same 163 classes for different purposes and do not replace each other.
