# Paper → Repository Mapping

Which file backs which claim in the paper. Every section of the paper that reports a number appears here with the file that number comes from, so a reader can check any figure without hunting.

Paper: *ATTOM: An Agent Threat Taxonomy with Observability Metadata and Detection Anchors*, IEEE CSCWD 2027 submission.

---

## Reading order

If you have one question, start here:

| You want to know | Go to |
|---|---|
| What the four dimensions mean and what values they take | `taxonomy/dimensions_vocabulary.json` |
| What the 163 classes are | `taxonomy/classes.jsonl` |
| How class IDs are constructed | `taxonomy/class_id_map.json` |
| What a single class's observability specification looks like | `oas/ATI-C0125.json` (the class shown in the paper's example table) |
| How entries were decomposed into dimensions | `data/decomposition.jsonl` |
| How classes relate to ATD, and the rule coverage rate | `data/atd_relation.jsonl`, `data/atr_coverage.jsonl` |
| How similar class pairs are to each other | `data/overlap_matrix.csv` |
| A number the paper only summarises | the corresponding `analysis/` document |

---

## Section-by-section

### §I Introduction

| Claim in the paper | Source file | Notes |
|---|---|---|
| 163 classes from 356 entries | `data/decomposition.jsonl` (356 rows), `taxonomy/classes.jsonl` (163 rows) | counts are exact |
| 19.0% rule coverage | `data/atr_coverage.jsonl` | 31 of 163 rows carry `atr_relation: ATR-covered` |
| Each ATD technique spreads over a median of 11 classes, none confined to one | `data/atd_relation.jsonl` | reverse index over `atd_technique_ids` |

### §II Related Work

No repository file. The counts cited for external sources (ATLAS 208 techniques, ATD 81 techniques across nine tactics, ATR 829 rules of which 822 effective) are properties of those upstream artifacts, restated from their published versions as listed in the paper's §VI-A.

### §III Method

| Claim in the paper | Source file | Notes |
|---|---|---|
| Four-dimensional decomposition | `taxonomy/dimensions_vocabulary.json` | vocabulary definitions, with cues and adjudication rules |
| Mechanism-equivalence clustering | `taxonomy/classes.jsonl` | one row per class, carrying `phi` and its members |
| Source composition per class | `taxonomy/classes.jsonl` (`member_sources`, `n_source`) | |
| Class semantics generation constraints | `taxonomy/classes.jsonl` (`class_name`, `class_description`, `variant_summary`) | |
| Which classes needed hand review | `taxonomy/classes.jsonl` (`semantic_conflict`, `review_status`) | |

### §IV The Observability Anchor Specification

| Claim in the paper | Source file | Notes |
|---|---|---|
| OAS field structure | `oas/schema/oas.schema.json`, `oas/README.md` | **The paper describes twelve top-level fields including `model_id`; the released documents drop `model_id` and therefore carry eleven.** See `oas/README.md`. |
| Worked example for class ATI-C0125 | `oas/ATI-C0125.json` | the paper's condensed table is an abridgement of this file |
| Element type distribution (363 / 374 / 179 / 18 / 17) | `oas/*.json`, tallied in `oas/README.md` | |
| Polarity distribution (745 / 206) | `oas/*.json`, tallied in `oas/README.md` | |
| 951 discriminative elements, 2–12 per class | `oas/*.json`, analysed in `analysis/A_taxonomy_structure.md` | |
| `supporting_logic` empty in 49 of 163, otherwise 155 references | `oas/*.json` | |
| Weighting deliberately absent | `oas/schema/oas.schema.json` | no weight field is defined |

### §V Admission Protocol

| Claim in the paper | Source file | Notes |
|---|---|---|
| All 163 classes passed the four criteria | `data/atd_relation.jsonl` (one row per admitted class) | |
| Mutual exclusivity triggered on 162 of 163 | `data/overlap_matrix.csv` | pairs with `jaccard > 0.3` involve 162 classes |
| Stable identifiers of the form `ATI-XXXXXXXX` | `taxonomy/class_id_map.json` | |

The paper reports the observability and empirical-support criteria as null results: neither removed a class. That is a property of the construction, not a failure recorded in the data.

### §VI Evaluation

#### §VI-A Setup and Data

| Claim in the paper | Source file | Notes |
|---|---|---|
| 356 entries; ATLAS 208 (120 parent + 88 child), ATD 81, AVID 40, CWE 17, OWASP ASI 10 | `data/decomposition.jsonl` (`source` column) | |
| 324 entries reached majority on every dimension; 32 (9.0%) adjudicated by hand | `data/decomposition.jsonl` (`adjudicated_by`) | |
| Fleiss' κ 0.745 / 0.674 / 0.817 | not in the released data | computed from raw per-model votes, which are not shipped; see `analysis/H_effect_ablation.md` for the accounting |
| 97 entries (27.2%) unanimous on all dimensions | not directly in the released data | **two calibres**: 97 counts entries where the three scalar dimensions (surface, mechanism, effect) were unanimous; 28 counts entries where the observation-point set was also unanimous, which is the calibre `decomposition.jsonl`'s `agreement` column uses. The paper reports 97. See `data/README.md`. |
| Effect ablation: 150 → 174 on the 324-entry subset | `analysis/H_effect_ablation.md` | derived by re-running clustering under the alternative membership rule; the 324-row subset is reconstructible from `decomposition.jsonl` |

#### §VI-B Taxonomy Structure

| Claim in the paper | Source file | Notes |
|---|---|---|
| 163 classes, mean size 2.18, maximum 13 | `taxonomy/classes.jsonl` | |
| 105 singletons; 58 multi-member classes absorb 251 entries (70.5%) | `taxonomy/classes.jsonl` | |
| 31 classes draw on two or more sources, holding 161 entries | `taxonomy/classes.jsonl` (`n_source`) | |
| Source composition table | `taxonomy/classes.jsonl`, cross-checked against `data/decomposition.jsonl` | |
| 951 elements, 554 observation-point/type pairs, 39 of 55 combinations | `oas/*.json`, full tables in `analysis/A_taxonomy_structure.md` | |

#### §VI-C Minimal Discriminating Dimension Subsets

| Claim in the paper | Source file | Notes |
|---|---|---|
| 66.9% of classes separate on at most two dimensions | `data/atd_relation.jsonl` (`minimal_candidates`) | |
| Full 15-subset enumeration and per-class Δ | `analysis/B_minimal_dimension_subsets.md` | |

#### §VI-D Relationship to ATD and ATR

| Claim in the paper | Source file | Notes |
|---|---|---|
| Differentiation index 0.693; 50 equivalent / 12 refined / 42 extended / 59 reorganized | `data/atd_relation.jsonl` (`atd_relation`) | |
| All 81 ATD techniques referenced; median 11 classes, maximum 26 | `data/atd_relation.jsonl` (`atd_technique_ids`) | |
| ATR covers 31 of 163 classes (19.0%) | `data/atr_coverage.jsonl` | |
| Stratified coverage 8.0 / 8.3 / 4.8 / 40.7% | `data/atr_coverage.jsonl`, grouped by `atd_relation` | the paper draws this as Fig. 2 |
| The 50 ATD-equivalent classes are covered at 4/50 (8.0%) | `data/atr_coverage.jsonl` | |

#### §VI-E Compilation

| Claim in the paper | Source file | Notes |
|---|---|---|
| All 163 classes compile (163/163) | `rules/*.yaml` | `compile_status: skeleton` in every file |
| Thirteen detection fields; content 409, user_input 244, tool_response 184 | not in the released data | properties of the upstream ATR rule index; see `analysis/D_compilation.md` for the full field table |
| Four observation points reach a same-named field, four degrade to `content`, two have none, trace reachable via `trace.*` in 5 rules | `analysis/D_compilation.md` | |

#### §VI-F Coverage and Class Overlap

| Claim in the paper | Source file | Notes |
|---|---|---|
| All 356 entries map; 343/343 observable entries covered | `data/decomposition.jsonl`, `taxonomy/classes.jsonl` | |
| Jaccard median 0.167; 38.5% of pairs share nothing; 2,732 pairs (20.7%) exceed 0.3; 162 classes involved | `data/overlap_matrix.csv` | the paper draws this as Fig. 3 |
| 13,203 unordered class pairs | `data/overlap_matrix.csv` | 163 × 162 / 2 |

#### §VI-G Event-to-Category Resolution

| Claim in the paper | Source file | Notes |
|---|---|---|
| 100 events from eleven public datasets | `analysis/F_event_to_category.md` | the event-level annotation records are summarised rather than shipped; the underlying benchmark events are upstream artifacts |
| 15 of 100 resolved exactly (15.0%), covering 6 classes | `analysis/F_event_to_category.md` | |
| Degraded rule raises the share to 86.0% over 27 classes | `analysis/F_event_to_category.md` | |
| 85 unresolved: 79 missing key, 5 ambiguous, 1 incomplete | `analysis/F_event_to_category.md` | |
| Cohen's κ 0.925 / 0.822 / 0.914, derived-class κ 0.309 | `analysis/F_event_to_category.md` | |

#### §VI-H Multi-Round Construction

| Claim in the paper | Source file | Notes |
|---|---|---|
| Round one approved 16 of 163, returned 147 | `analysis/G_multi_round_construction.md` | |
| Per-round approval rate fell from 49.0% to 21.6%; newly approved fell from 72 to 8 | `analysis/G_multi_round_construction.md` | |
| 134 distinct classes approved by round five; 29 remained unapproved | `analysis/G_multi_round_construction.md` | |

### §VII Limitations

| Claim in the paper | Source file | Notes |
|---|---|---|
| 80-entry spot check passed 79 (98.8%) | `analysis/A_taxonomy_structure.md` | |
| Fleiss' κ ranging 0.67–0.82 | not in the released data | see §VI-A row above |
| 32 of 356 (9.0%) adjudicated by hand | `data/decomposition.jsonl` | |
| Reorganized stratum, 59 classes, 28 of them singletons | `data/atd_relation.jsonl`, `taxonomy/classes.jsonl` | |
| Occupancy: 59 observation-point sets, 191 of 10,620 cells occupied (1.80%) | `analysis/A_taxonomy_structure.md` | derived from `taxonomy/classes.jsonl` |

### §VIII Conclusion

No claims beyond those above. The conclusion restates 163 classes, 343/343 observability coverage, 66.9% separating on at most two dimensions, 163/163 compilation and 19.0% rule coverage — all mapped in §VI.

---

## Files that are deliberately absent

| Not shipped | Why | Where the resulting numbers are |
|---|---|---|
| Raw per-model vote records | Documents how a judgement was reached, not what it is; also carries model identity | summarised in `analysis/` |
| Superseded OAS revisions | Superseded by `oas/` | — |
| Alternative ATD-relation criterion schemes | One scheme is reported; the comparison is a working artifact | `analysis/C_relationship_to_atd_atr.md` describes the two rounds |
| The 829-rule ATR index | Upstream artifact, not ours to redistribute | `analysis/D_compilation.md` reports the field tallies |
| Event-level annotation records | Already structured into `data/` and `taxonomy/`; the raw files additionally carry annotator identity | Human annotations appear as `adjudicated_by: "human"` with `rationale` in `data/decomposition.jsonl`, as `atd_evidence` in `data/atd_relation.jsonl`, and as the Chinese element descriptions in `oas/`. The raw annotation files are not needed to read any number in the paper |

### Intermediate tables named in `analysis/` but not shipped

The `analysis/` documents were written inside the working pipeline and cite several intermediate tables by name. Those tables are not part of the released artifact, but the scripts that produce them are. The column says what it takes to recompute each one.

| Named in `analysis/` | Contains | Recompute from |
|---|---|---|
| `minimal_subsets.jsonl` | Per-class minimal discriminating dimension subset | `scripts/s3_minimal_subsets.py`, over `taxonomy/classes.jsonl` — **from shipped data, no input needed** |
| `compilation_report.csv` | Per-class compile status and reasons | `scripts/s5_compilation_stats.py`, over `rules/` — **from shipped data** |
| `atr_field_inventory.json` | Detection-field tallies across the ATR rules | `scripts/s5_compilation_stats.py` — **needs the upstream ATR release**, which is not redistributed; see `scripts/README.md` |
| `compile_mapping.json` | Observation point to detection field mapping | A design decision, set out in full in `analysis/D_compilation.md` §3 |
| `overlap_stats.json` | Aggregates of the class-overlap matrix | `scripts/s6_overlap_stats.py`, over `data/overlap_matrix.csv` — **from shipped data** |
| `events.jsonl` | The 100 sampled events | `scripts/e3/sample_events.py` — **needs a candidate pool** built from the public benchmarks (`fetch_data.py` clones them at pinned commits). The draws are seeded and the manifest records the pool hash, so a rebuild is auditable |
| `event_resolution.csv` | Per-event resolution outcome under each regime | `scripts/e3/map_outcomes.py` for the exact-key outcomes, `scripts/e3/degraded_mapping.py` for the degraded assignment — **need the event file above**. Both verified to reproduce the paper's counts exactly (15/79/5/1 and 86/27) |
| `agreement.json` | Inter-annotator agreement statistics | `scripts/e3/build_consensus.py` — **needs both annotators' labels**. Verified to reproduce the 109 arbitrated cells exactly |
| `oas_manifest.jsonl` | Per-class review trajectory across the five rounds | `scripts/s6b_review_rounds.py` — **runs the loop with a model**, or accepts a manifest you supply |
| `review_rounds.jsonl` | Per-round reviewer findings, dimension by dimension | `scripts/s6b_review_rounds.py` writes one `round_NN_review.jsonl` per round — **runs the loop with a model** |

Three tiers, worth keeping distinct:

* **From shipped data.** No input, no model. A reader can check these today.
* **Needs an input you must supply.** The event study is the case: the events come from public benchmarks and the annotations carry annotator identity, so neither is shipped. The scripts are here and their criteria are documented; supply the input and they reproduce the paper's numbers, which is how those criteria were verified in the first place.
* **Needs the model stage.** The reviewer and drafter are sampled models, so a fresh run gives different numbers by construction. The scripts exist to show how the stage worked, not to regenerate the shipped result.

Where a number rests on an input a reader cannot obtain, the `analysis/` document reports it in full and says so at the point of use.
