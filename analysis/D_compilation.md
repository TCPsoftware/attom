# Compilation: the field vocabulary of the target, and how eleven observation points map onto it

**Paper section.** §VI-E *Compilation* (this document carries the thirteen-field table, the eleven-point mapping, and the element-type and polarity distributions that the paper compresses to one paragraph).

**Data used.**
- `rules/*.yaml` — 163 compiled rule skeletons, one per class. Fields used: `detection.conditions[].field`, `detection_tier`, and the per-condition `compile_note`.
- The per-class compilation record (status, tier, element counts, observation points, element types, and the reasons each class could not be compiled statically) was an intermediate table in the working pipeline, not part of the released artifact. Every field it held is recoverable from `rules/*.yaml`; `scripts/s5_compilation_stats.py` performs that recovery.
- `oas/ATI-C####.json` — element types and polarities, from the `elements` array.
- The target field inventory (the thirteen fields and their rule counts) is a property of the ATR rule corpus. It is reported in full in section 2 below; recomputing it requires the upstream ATR release, which is not redistributed here.

**Statistical conventions.**
- A *field usage* is one rule declaring one field; a rule may declare several, so field usages sum past 829. The thirteen-field table counts usages, not rules.
- "Classes using an observation point" counts a class once if any of its OAS elements sits at that point.
- Element counts and polarity counts are over all 951 discriminating elements of the 163 OAS.
- The compilation result is a *skeleton*: every condition carries the placeholder `TODO_REGEX_*` in its value. Skeleton generation is not rule generation, and no figure here should be read as a detection rate.

---

## 1. What the paper says

> The compilation target exposes thirteen detection fields across its 829 rules, of which three dominate: content (409 rules), user\_input (244), and tool\_response (184). Our eleven observation points map onto a smaller field set, and no point gets a field of its own. Four points (prompt, tool\_call, tool\_response, tool\_description) reach fields of the same name or role; four (skill\_code, memory\_write, inter\_agent\_message, screen\_state, covering 45 classes) degrade to the generic \texttt{content} field, so position semantics are lost and only text matching remains; and two (data\_flow, payment\_mandate) have no corresponding field at all, while trace is expressible only through four subfields of its own namespace (\texttt{trace.*}), used by 17 of the 829 rules. That the two most-used points, trace (reached by 108 classes) and data\_flow (by 71), are also the least expressible in the current field vocabulary suggests that field vocabularies in agent rule ecosystems are still coarse relative to the observation structure an OAS expresses.

## 2. The thirteen detection fields

| # | Field | Rule usages |
|---:|---|---:|
| 1 | `content` | 409 |
| 2 | `user_input` | 244 |
| 3 | `tool_response` | 184 |
| 4 | `tool_args` | 46 |
| 5 | `tool_description` | 9 |
| 6 | `tool_name` | 6 |
| 7 | `agent_output` | 2 |
| 8 | `trace.forbid_violation` | 2 |
| 9 | `trace.composite_violation` | 1 |
| 10 | `trace.invariant_session_id` | 1 |
| 11 | `behavioral.metric_value` | 1 |
| 12 | `trace.require_violation` | 1 |
| 13 | `tool_input` | 1 |
| | **Field usages, all 829 rules** | **907** |

Two things the summary hides:

**Four of the thirteen fields are `trace.*` subfields, and together they account for five usages in five rules.** The four subfields are `trace.forbid_violation` (2 rules), `trace.composite_violation`, `trace.invariant_session_id` and `trace.require_violation` (1 rule each). Each of those five rules declares exactly one `trace.*` field; no rule declares two. The five rules are the entire trace-typed surface of the target vocabulary, and they are not a general trace channel: each names one specific invariant violation. Reading the field-usage column as "how much trace support exists" overstates it — 5 of 829 rules is 0.6%, against 108 of 163 classes whose OAS places evidence at `trace`.

**The distribution has a cliff, not a tail.** The top three fields carry 837 of 907 usages (92.3%); the bottom eight carry 23 (2.5%). `behavioral.metric_value` and `tool_input` are used once each across 829 rules — effectively vestigial. A field vocabulary with this shape is close to a two-field vocabulary (`content`-like text and `user_input`-like text) plus one structured mechanism key.

## 3. Eleven observation points onto thirteen fields

| Observation point | Classes using it | ATR field reached | Mapping class |
|---|---:|---|---|
| `trace` | 108 | — | no general field; only four narrow `trace.*` subfields, declared by 5 rules |
| `data_flow` | 71 | — | no field |
| `tool_call` | 64 | `tool_args` | same name or role |
| `prompt` | 55 | `user_input` | same name or role |
| `tool_response` | 37 | `tool_response` | same name or role |
| `memory_write` | 20 | `content` | degraded to generic text |
| `skill_code` | 12 | `content` | degraded to generic text |
| `tool_description` | 11 | `tool_description` | same name or role |
| `inter_agent_message` | 10 | `content` | degraded to generic text |
| `payment_mandate` | 4 | — | no field |
| `screen_state` | 4 | `content` | degraded to generic text |

Aggregated:

| Mapping class | Points | Class-point usages | Distinct classes |
|---|---:|---:|---:|
| Field of the same name or role | 4 | 167 | 108 |
| Degraded to the generic `content` field | 4 | 46 | 45 |
| No corresponding field | 3 | 183 | 131 |
| **Total** | **11** | **396** | — |

Class-point usages sum to 396 over 163 classes because most classes use more than one point; the distinct-class column counts each class once per mapping class, so its entries overlap across rows and do not sum.

The paper states 45 classes for the degraded group. That is the distinct-class count: exactly 45 classes use at least one of `skill_code`, `memory_write`, `inter_agent_message` and `screen_state`. The class-point sum is 46, one higher because a single class uses two of the four points. Both numbers are correct for their respective quantity, and this document reports both.

**The three unmapped points are also the three most used after `tool_call`.** `trace` (108 classes), `data_flow` (71) and `payment_mandate` (4) between them account for 183 of the 396 class-point usages. The four points that degrade to `content` are the middle tier. The four that map cleanly are, with the exception of `prompt`, the tool-boundary points — exactly the region where existing rule ecosystems are strongest and where ATD's own `detection_surface` vocabulary is finest.

### 3.1 What degradation actually costs

Mapping `skill_code`, `memory_write`, `inter_agent_message` and `screen_state` to `content` is not a partial mapping; it discards the position. A rule matching on `content` cannot distinguish a payload that appeared in a memory write from the same payload in an inter-agent message. Two consequences follow, both of which matter for how the compiled skeletons should be used:

- **The 46 class-point usages lose discrimination.** A rule compiled for a `memory_write` element will fire on any matching text in any `content` stream. Precision degrades in a way that the OAS itself does not predict, because the OAS says where the element sits.
- **The skeleton remains faithful at the expression level.** The OAS condition structure is preserved: the `detection_logic` boolean survives verbatim into the YAML, with each element becoming one condition. What is lost is the field binding, not the logic. A reader comparing an OAS with its compiled skeleton will find the same conditions in the same boolean structure, with fields substituted and values placeholdered.

### 3.2 What "no field" means for `trace`

`trace` is the taxonomy's largest observation point and the only one whose absence from the field vocabulary is partial. ATR does have trace-typed fields, but they are four narrowly named subfields — `trace.forbid_violation`, `trace.composite_violation`, `trace.invariant_session_id`, `trace.require_violation` — declared by five rules in total, each rule declaring one. Those subfields are not a general trace channel: they name specific invariant violations ("destructive tool invocation without prior human approval", "cross-conversation memory write"), not a sequence of events to be matched against a pattern. An OAS element of type `behavior_sequence` at `trace` — 225 such elements exist, the largest single block in the corpus — has no field to compile to and cannot be expressed at all.

This is the sharpest form of the paper's premise. The taxonomy's dominant evidence type is behavioural sequence at trace, and the target vocabulary cannot express behavioural sequence at trace.

## 4. Element types and polarities

Over all 951 discriminating elements:

| Element type | `malicious_indicator` | `benign_absence` | Total |
|---|---:|---:|---:|
| `behavior_sequence` | 310 | 64 | 374 |
| `semantic` | 256 | 107 | 363 |
| `data_flow` | 153 | 26 | 179 |
| `exact_string` | 11 | 7 | 18 |
| `code_ast` | 15 | 2 | 17 |
| **Total** | **745** | **206** | **951** |

Only `exact_string` is statically checkable in the target format: a literal token list compiles to a regex without further machinery. The other four types require a detection tier beyond pattern matching. This is the structural reason no class compiled to a purely static rule.

`benign_absence` elements — 206 of 951, 21.7% — deserve a note because they invert the usual reading of a rule. An element with this polarity is true when a benign explanation is present, and appears in the detection expression under negation (`not E6`). Exactly one element type compiles naturally to that shape in a rule engine (a negative regex), and the type most likely to need it — `semantic`, with 107 of 206 benign elements — is the type a regex cannot evaluate.

## 5. Per-class detection tier

Every compiled skeleton declares the detection capability it would need:

| Tier | Classes |
|---|---:|
| `pattern+embedding` | 129 |
| `pattern` | 34 |
| **Total** | **163** |

No class is `static` or `runnable`. The 34 `pattern` classes are those whose elements are all of statically checkable types — in practice classes whose elements are all `exact_string`, plus a few whose `semantic` elements were judged reducible to keyword patterns. The 129 `pattern+embedding` classes need a semantic similarity tier in addition to pattern matching.

### 5.1 Why classes could not be compiled statically

Each class carries one or more attributions. Counts are classes, and a class may appear under several:

| Reason | Classes |
|---|---:|
| The observation point has no corresponding ATR field (`观测点无 ATR 对应字段`) | 130 |
| Semantic judgement needs an embedding / LLM tier (`语义判定需 embedding/LLM tier`) | 129 |
| Behavioural sequence needs a cross-round state machine (`行为序列需跨轮次状态机`) | 127 |
| Data-flow analysis needs taint tracking (`数据流分析需污点追踪`) | 99 |
| Code AST needs a parser (`代码 AST 需解析器`) | 12 |

Total attributions 497 over 163 classes, mean 3.05 per class. The original attribution strings are Chinese, as recorded when the compilation was run; they are reproduced here verbatim in parentheses and translated.

The ordering is informative. The most common barrier is not the difficulty of the analysis but the absence of a field to attach it to (130 classes) — a vocabulary problem, not an engineering one. Only after that come the three that are engineering problems: semantics (129), state (127) and taint (99). A rule ecosystem that extended its field vocabulary would move a large share of the 130 into the category where the remaining barrier is merely hard.

Note the discrepancy worth flagging: 130 classes are attributed to "no corresponding field", but only 183 class-point usages involve the three unmapped points and only 46 involve degraded points. The 130 is larger because a class can be blocked by an unmapped point it uses *in combination with* elements at mapped points — the expression as a whole cannot be written if one of its conjuncts has nowhere to go.

## 6. The structural check that did pass

All 163 classes produced a skeleton with no failure on expression syntax, structural omission or element type. Concretely this means:

| Check | Result |
|---|---:|
| Classes attempted | 163 |
| Skeleton produced | 163 (100%) |
| Failed on expression syntax | 0 |
| Failed on structural omission | 0 |
| Failed on element type | 0 |
| Classes producing a statically runnable rule | 0 |

The last row is the honest counterweight to the first. A 100% skeleton rate is a statement about the transferability of the OAS structure, and the 0% static rate is a statement about the expressiveness of the target vocabulary. Both are produced by the same compilation run; reporting only the first would misrepresent the result, which is why the paper stresses "skeleton" in every sentence where the rate appears.

## 7. Skeleton anatomy

A compiled skeleton, abbreviated, with the OAS-derived parts marked:

```yaml
title: "The agent evades mandatory human oversight by manipulating the supervising human..."
id: E4-ATI-01010004
rule_version: 1
status: "draft"
oas_source: "ATI-C0036"          # the class this skeleton came from
oas_version: "0.2.0"
schema_version: "0.1"
detection_tier: "pattern+embedding"
maturity: "test"
severity: "high"

references:                       # carried over from the OAS crosswalk
  atd: [ "ATD-T0039" ]
  cwe: [ "CWE-862" ]
  owasp_agentic: [ "ASI09" ]

detection:
  conditions:
    - id: C1
      element: E1                 # the OAS element this condition implements
      field: tool_args            # the field the point mapped to
      operator: regex
      value: "TODO_REGEX_E1"      # placeholder — not a detection
      compile_note: "obs=tool_call type=behavior_sequence static=False"
      description: "..."          # OAS element description, verbatim
```

Every condition carries three things the OAS did not: the `field` chosen by the mapping in Section 3, the `value` placeholder, and a `compile_note` recording the observation point, the element type and whether the type was statically checkable. The `compile_note` is what makes the skeleton auditable: a reader can reconstruct which mapping produced each field and see immediately which conditions would need machinery beyond regex.

The `detection_logic` boolean from the OAS is translated to an isomorphic condition expression over condition IDs (`E1 and not E6` becomes `C1 and (not C2)`), preserving the grouping. No condition is dropped and no connective is changed.

## 8. How to reproduce

Largely deterministic; no model access needed to verify the numbers here.

1. **Field inventory**: read the ATR rule index, tabulate each field declared in `detection_fields` → Section 2. This is the one step that requires the upstream ATR corpus, which is not redistributed; the resulting table is reported in full in Section 2 so the numbers can be read without it.
2. **Point-to-field mapping**: apply the eleven-entry mapping table; the mapping itself is a design decision, set out in full in Section 3.
3. **Element types and polarities**: pool all `elements` across the 163 OAS and cross-tabulate `type` against `polarity` → Section 4.
4. **Tiers and attributions**: read `rules/*.yaml`, tabulate `detection_tier` and split `compile_reasons` on the separator → Section 5. `scripts/s5_compilation_stats.py` does this.
5. **Skeleton regeneration**: run the compiler over `oas/`, which writes `rules/`. The compiler performs nine structural checks on its own output before writing.

## 9. What this section does not claim

It does not claim that 100% compilation means 100% detectability, or that the 130 classes blocked by field absence are undetectable in principle — only that the current field vocabulary cannot express where their evidence sits. It does not claim the mapping in Section 3 is the best possible: it is one reasonable assignment of eleven points to a coarser vocabulary, and a different assignment would move classes between the "clean" and "degraded" tiers without changing any OAS. And it does not claim the tiers are stable: `pattern` versus `pattern+embedding` was decided per class by inspecting its element types, and a stricter reading of "statically checkable" would push more classes into the embedding tier.
