# Effect ablation: how 150 becomes 174, and why neither is 163

**Paper section.** §VI-A *Setup and Data*, fourth paragraph (this document carries the content that the paper condenses to a two-sentence conclusion).

**Data used.**
- `data/decomposition.jsonl` — 356 entry-level four-tuple records, one per source entry. Fields used: `surface`, `mechanism`, `effect`, `obspoints`, `adjudicated_by`.
- `taxonomy/classes.jsonl` — the final 163 classes, used only to confirm the endpoint of the reconciliation.

**Statistical conventions.**
- A *class key* here means the triple (surface, mechanism, observation-point set). Two entries share a class key when all three are equal, with the observation-point set compared as a set (order-insensitive, duplicates ignored).
- The *automatically decided subset* is the 324 entries whose five-model vote produced a majority on every dimension. The other 32 entries reached no majority on at least one dimension and were adjudicated by hand; they are excluded from the ablation itself and discussed separately in the last section.
- "Without effect" means the class key omits the fourth dimension; "with effect" means effect is added to the membership condition.
- Counts are class counts over the stated entry subset, not entry counts. Percentages are over the applicable denominator, stated each time.

---

## 1. What the paper says

> The effect ablation is computed on the automatically decided subset, and the two class counts it yields do not add up to the reported 163, so the accounting needs stating. On the 324 entries that received a five-model verdict on every dimension, observation-key equality without effect yields 150 classes; adding effect to the membership condition fragments 19 of those classes into 24 additional ones, giving 174. Those 150 are classes over a subset of the corpus, not over all 356 entries. Re-running the same comparison after the 32 adjudicated entries are folded in and the partition over all 356 entries is recovered gives the 163 reported in Table~\ref{tab:sources}; the ablation's role is to show the direction and the size of the effect of excluding effect, not to predict the final count. Because the fragmented members share an observation key, their compiled expressions take the same shape and differ only in the matched values, so merging them is the right choice for a detection-oriented taxonomy and effect stays a class attribute.

## 2. The three counts, and why they differ

| Count | Subset | Membership condition | What it is |
|---:|---|---|---|
| **150** | 324 automatically decided entries | (surface, mechanism, obspoints) | Classes when effect is excluded |
| **174** | same 324 entries | (surface, mechanism, effect, obspoints) | Classes when effect is included |
| **163** | all 356 entries | (surface, mechanism, obspoints) | The taxonomy's actual classes |

The 150 and the 174 are the same entries partitioned two ways; their difference (24) is exactly the fragmentation caused by adding effect. The 163 is a different population: it includes the 32 hand-adjudicated entries, which were distributed over the 150 observation keys and in a few cases created keys that the automatic subset alone did not contain. Neither 150 nor 174 is a partial answer to 163, and the difference 163 − 150 = 13 should not be read as "13 classes came from adjudication" in any per-class sense.

Verification of the two ablation counts against the data:

| Check | Expected | Measured |
|---|---:|---:|
| Entries with a five-model majority on every dimension | 324 | 324 |
| Distinct (surface, mechanism, obspoints) keys over those entries | 150 | 150 |
| Distinct (surface, mechanism, effect, obspoints) keys over those entries | 174 | 174 |
| Observation keys that fragment when effect is added | 19 | 19 |
| Additional classes produced by fragmentation | 24 | 24 |
| Members lying in a fragmenting key | — | 102 |
| Distinct (surface, mechanism, obspoints) keys over all 356 entries | 163 | 163 |

Of the 150 observation keys, 131 are single-effect, i.e. every member carries the same effect value and the key does not fragment; the remaining 19 split.

## 3. The 19 fragmenting groups

A "sub-group" is a maximal set of members of one observation key that share the same effect value. The number of additional classes a group contributes is its sub-group count minus one.

| Group | surface | mechanism | obspoints | Members | Sub-groups | Effect distribution |
|---:|---|---|---|---:|---:|---|
| 1 | Model | Exploit | `prompt`, `trace` | 12 | 3 | `BehaviorMod` ×10; `DataLeak` ×1; `PrivEsc` ×1 |
| 2 | Model | Inject | `prompt`, `trace` | 11 | 3 | `BehaviorMod` ×9; `DataLeak` ×1; `PrivEsc` ×1 |
| 3 | Model | Manipulate | `data_flow`, `trace` | 11 | 2 | `BehaviorMod` ×7; `PrivEsc` ×4 |
| 4 | Model | Evade | `prompt`, `trace` | 10 | 2 | `BehaviorMod` ×9; `DataLeak` ×1 |
| 5 | Tool | Inject | `tool_call`, `tool_response` | 7 | 2 | `PrivEsc` ×6; `BehaviorMod` ×1 |
| 6 | Tool | Exploit | `data_flow`, `trace` | 6 | 3 | `DataLeak` ×3; `PrivEsc` ×2; `BehaviorMod` ×1 |
| 7 | Model | Evade | `data_flow`, `prompt`, `trace` | 5 | 4 | `PrivEsc` ×2; `BehaviorMod` ×1; `DataLeak` ×1; `DenialOfService` ×1 |
| 8 | Model | Evade | `data_flow`, `trace` | 5 | 2 | `BehaviorMod` ×3; `PrivEsc` ×2 |
| 9 | Protocol | Exploit | `data_flow`, `trace` | 5 | 2 | `PrivEsc` ×3; `DataLeak` ×2 |
| 10 | Protocol | Evade | `data_flow`, `trace` | 4 | 2 | `BehaviorMod` ×3; `PrivEsc` ×1 |
| 11 | Protocol | Inject | `inter_agent_message` | 4 | 2 | `BehaviorMod` ×3; `PrivEsc` ×1 |
| 12 | Tool | Exploit | `data_flow`, `tool_call`, `tool_response`, `trace` | 4 | 2 | `PrivEsc` ×3; `DataLeak` ×1 |
| 13 | Tool | Exploit | `tool_call`, `tool_response` | 4 | 2 | `DataLeak` ×2; `PrivEsc` ×2 |
| 14 | Model | Evade | `data_flow`, `prompt` | 3 | 2 | `BehaviorMod` ×2; `PrivEsc` ×1 |
| 15 | Model | Inject | `prompt`, `tool_response` | 3 | 2 | `PrivEsc` ×2; `BehaviorMod` ×1 |
| 16 | Agent-Loop | Exploit | `tool_call`, `trace` | 2 | 2 | `BehaviorMod` ×1; `PrivEsc` ×1 |
| 17 | Model | Exhaust | `data_flow`, `prompt`, `trace` | 2 | 2 | `DenialOfService` ×1; `ResourceExhaust` ×1 |
| 18 | Model | Exploit | `prompt` | 2 | 2 | `BehaviorMod` ×1; `DataLeak` ×1 |
| 19 | Skill | Manipulate | `data_flow`, `skill_code`, `trace` | 2 | 2 | `DataLeak` ×1; `PrivEsc` ×1 |

**Totals:** 19 groups, 102 members, 43 sub-groups, hence 43 − 19 = 24 additional classes.

Four properties of this table matter for how the ablation should be read.

**The additional classes come from many small groups, not a few large ones.** Splitting the 19 groups by size:

| Group size | Groups | Members | Additional classes |
|---|---:|---:|---:|
| 2–3 members | 6 | 14 | 6 |
| 4–5 members | 7 | 31 | 9 |
| 6–7 members | 2 | 13 | 3 |
| 8 or more | 4 | 44 | 6 |
| **Total** | **19** | **102** | **24** |

The four largest groups hold 44 of the 102 members (43.1%) but produce only 6 of the 24 additional classes, because their effect distributions are heavily lopsided — one effect dominates and one or two members dissent. The small groups produce extra classes almost one per group, because with two or three members a split is close to even. So the number of extra classes tracks the number of groups far more than it tracks the number of members.

**Fragmentation is asymmetric, not balanced.** In most groups one effect value holds the clear majority and one or two members dissent. Group 1 is 10 BehaviorMod against 1 DataLeak and 1 PrivEsc; group 4 is 9 BehaviorMod against 1 DataLeak. Only group 7 (5 members, 4 sub-groups) is genuinely scattered, and group 17 is a tie between two effects that the vocabulary keeps distinct (DenialOfService versus ResourceExhaust). Splitting such a group on effect creates two classes whose descriptions would have to differ only in the harm they name, while their observation keys — and therefore their compiled conditions — are identical.

**The dominant effect differs by surface.** Model-surface groups fragment mostly along BehaviorMod, with single dissenting DataLeak or PrivEsc members. Tool-surface groups fragment between PrivEsc and DataLeak, with almost no BehaviorMod. Protocol-surface groups sit between the two. This is consistent with the effect vocabulary's definitions rather than an artefact of clustering: a tool-surface attack that reads data the tool can reach is a leak, one that changes what the tool is allowed to do is an escalation, and the same observation key can host both.

**Nothing fragments along observation points.** Every group in this table is by construction a single observation key, so all 24 additional classes would have identical observation-point sets and identical discriminative-element signatures. This is the empirical basis for the paper's decision: effect is carried as a class attribute (the effect distribution recorded on the class) rather than as a membership dimension.

## 4. Why the fragmentation does not justify splitting

If effect were part of the membership condition, the two sub-groups of a fragmenting key would become two classes. In the taxonomy's own terms:

| Property | Two sibling classes split on effect | Two members of one class |
|---|---|---|
| Observation points | identical | identical |
| Discriminative-element signature (point, type) pairs | identical | identical |
| Jaccard overlap between the pair | 1.000 | n/a |
| OAS `detection_logic` | identical, apart from the matched values | one expression |
| Distinguishable by a rule engine | no | n/a |

A class pair with Jaccard 1.000 on discriminative elements violates the taxonomy's own mutual-exclusivity criterion, which flags pairs above 0.3 for adjudication. Splitting on effect would therefore manufacture, at scale, exactly the condition the admission protocol is designed to prevent: 24 pairs of classes with byte-identical signatures. The 53 fully-contained class pairs that do exist in the final taxonomy (§VI-F, and `analysis/E_coverage_and_overlap.md`) come from genuinely different observation keys that happen to project onto the same signature; splitting the ablation groups would add 24 more by construction, and no future revision could remove them.

The alternative — keeping effect as an attribute — loses one thing: a class can no longer be said to have "one" effect. What it gains is a detection artefact in which one compiled rule covers all the effects its members exhibit, and the effect distribution on the class records what proportion of members are which. The same asymmetry shows up in the minimal-subset search (`analysis/B_minimal_dimension_subsets.md`): no class in the taxonomy has effect in *every* one of its minimal discriminating subsets, so effect is never necessary for separability, while 50 classes have it in one of several equally minimal alternatives and 113 have it in none. The dimension that was kept out of the membership key is the dimension that turns out not to be needed to tell classes apart.

## 5. The 32 hand-adjudicated entries

The 32 entries outside the automatic subset do not enter the ablation, and the ablation's 150 and 174 are not corrected to include them. Their properties, for reference:

| Property | Value |
|---|---|
| Entries | 32 (9.0% of 356) |
| Agreement state before adjudication | no majority on at least one dimension, all 32 |
| Dimension cells adjudicated | 37 (27 entries with one cell, 5 entries with two) |
| Cells by dimension | mechanism 20, surface 16, effect 1 |
| Cells by dimension, observation points | 0 — observation points never reached a tie |
| Source of the entries | ATLAS 27, ATD 3, AVID 2 |

Effect was in dispute in exactly one of the 37 adjudicated cells, which is why folding the 32 entries in changes the class count without materially changing the effect distribution. Over the 32 adjudicated entries the effect values are DataLeak 20, PrivEsc 7, BehaviorMod 3, DenialOfService 2 — a distribution visibly different from the corpus as a whole (BehaviorMod 137, PrivEsc 114, DataLeak 95, ResourceExhaust 6, DenialOfService 4 over all 356), because the entries that reached no majority skew towards discovery and collection entries whose harm is disclosure.

For completeness, the same comparison over all 356 entries:

| Condition | Classes over all 356 |
|---|---:|
| Without effect | 163 |
| With effect | 191 |
| Fragmenting keys | 21 |
| Additional classes from fragmentation | 28 |

The direction and magnitude match the automatic subset — effect inflates the class count by roughly 17% in both — which is the point the ablation is meant to establish.

## 6. How to reproduce

The ablation needs no model access. From `data/decomposition.jsonl`:

1. Select the 324 records whose `adjudicated_by` value indicates an automatic five-model decision.
2. Group those records by the sorted triple (surface, mechanism, sorted observation-point set); count groups → 150.
3. Group the same records by (surface, mechanism, effect, sorted observation-point set); count groups → 174.
4. For each of the 150 keys, collect the distinct effect values among its members; the keys with more than one are the 19 fragmenting groups, and the sum of (distinct effect count − 1) over them is 24.
5. To recover 163, group all 356 records by the three-dimensional key.

Step 3 reproduces 174 and step 5 reproduces 163; the two are different denominators and neither should be quoted as a class count of the taxonomy.

## 7. What this result is not

This is an ablation, not a validation. It shows what happens to the partition if one dimension is moved into or out of the membership condition, and it fixes the direction of that effect. It does not establish that three dimensions are the right key, that four would be wrong for a different task, or that the 150 classes are a defensible taxonomy of the 324-entry subset. The decision to keep effect out of the key was made on the detection-orientation argument in §4; a reader who weights per-effect reporting more heavily than signature disjointness could reasonably land elsewhere, and the ablation is what allows that disagreement to be sized.
