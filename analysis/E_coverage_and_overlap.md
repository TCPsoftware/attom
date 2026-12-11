# Coverage and class overlap: the full similarity distribution

**Paper section.** §VI-F *Coverage and Class Overlap* (this document carries the Jaccard distribution, the containment detail, the threshold analysis and the identical-signature groups that the paper compresses to one paragraph).

**Data used.**
- `data/overlap_matrix.csv` — all 13,203 unordered class pairs with `jaccard`, `contain_ratio`, `relation`, the intersection and union sizes, and both element sets.
- The aggregates (histogram, threshold sensitivity, containment counts, identical-signature groups, per-class trigger counts) were an intermediate table in the working pipeline; they are all recomputable from `overlap_matrix.csv`, which ships in full, and `scripts/s6_overlap_stats.py` performs that recomputation.
- `oas/ATI-C####.json` — source of each class's element set.

**Statistical conventions.**
- A class's *signature* is the set of distinct (observation point, element type) pairs appearing in its OAS. Element multiplicity within a pair is discarded; a class with three elements at `trace:behavior_sequence` contributes one pair.
- Jaccard = |A ∩ B| / |A ∪ B| over the two signatures. Containment = |A ∩ B| / min(|A|, |B|), so a containment of 1.0 means one signature is a subset of the other.
- The number of unordered pairs among 163 classes is 163 × 162 / 2 = 13,203; all of them are computed, none sampled.
- Coverage claims elsewhere in the paper use different denominators; this document is only about signatures.

---

## 1. What the paper says

> Class overlap was measured as the Jaccard similarity of discriminative-element signatures over all 13,203 unordered class pairs. The median is 0.167 and the mean 0.172, with 38.5\% of pairs sharing no signature element at all. At the 0.3 threshold, 2,732 pairs (20.7\%) exceed it, involving 162 of the 163 classes (Fig.~\ref{fig:jaccard}). The containment coefficient shows a related pattern: 1,000 pairs have full containment and 153 classes take part in at least one. These figures agree with the minimal-subset result rather than contradicting it: classes can share individual point/type signatures and still be separable on a smaller dimension subset, because separability is a property of the projection, not of pairwise signature overlap.

## 2. The Jaccard distribution

| Statistic | Value |
|---|---:|
| Pairs | 13,203 |
| Minimum | 0.000 |
| Median | 0.1667 |
| Mean | 0.1720 |
| Maximum | 1.000 |
| Pairs with Jaccard exactly 0 | 5,078 (38.5%) |
| Distinct Jaccard values | 23 |

The 38.5% disjoint share is the number that matters most, and it is a stronger statement than the median: nearly four in ten class pairs have literally nothing in common at the signature level.

### 2.1 Full histogram

The measure is coarse because the signatures are small — 1 to 6 pairs per class — so Jaccard can only take a limited set of values, all of them small rationals.

| Jaccard value | Pairs | Share |
|---|---:|---:|
| 0.0000 | 5,078 | 38.46% |
| 0.0909 | 3 | 0.02% |
| 0.1000 | 25 | 0.19% |
| 0.1111 | 117 | 0.89% |
| 0.1250 | 410 | 3.11% |
| 0.1429 | 874 | 6.62% |
| 0.1667 | 1,323 | 10.02% |
| 0.2000 | 1,206 | 9.13% |
| 0.2222 | 47 | 0.36% |
| 0.2500 | 902 | 6.83% |
| 0.2857 | 486 | 3.68% |
| 0.3333 | 869 | 6.58% |
| 0.3750 | 39 | 0.30% |
| 0.4000 | 633 | 4.79% |
| 0.4286 | 106 | 0.80% |
| 0.5000 | 595 | 4.51% |
| 0.5714 | 17 | 0.13% |
| 0.6000 | 126 | 0.95% |
| 0.6667 | 200 | 1.51% |
| 0.7500 | 84 | 0.64% |
| 0.8000 | 9 | 0.07% |
| 0.8333 | 1 | 0.01% |
| 1.0000 | 53 | 0.40% |
| **Total** | **13,203** | **100%** |

Three features stand out. The distribution is **not smooth**: it concentrates on the small-denominator values (1/6, 1/5, 1/7, 1/3) because that is what small integer sets can produce, and this is an artefact of signature granularity rather than a property of the classes. It has a **second mode at 0.5** (595 pairs) and a small **third mode at 1.0** (53 pairs), the latter being the identical-signature groups of Section 5. And the tail above 0.75 is thin — 63 pairs above the 0.75 threshold, 0.48% of the total.

### 2.2 Jaccard by set size

The measure is sensitive to how large the two signatures are, and paired same-size classes always score higher than mixed-size ones:

| Set sizes | Pairs | Mean Jaccard | Median Jaccard |
|---|---:|---:|---:|
| 1 vs 1 | 6 | 0.000 | 0.000 |
| 1 vs 2 | 120 | 0.104 | 0.000 |
| 1 vs 3 | 240 | 0.088 | 0.000 |
| 1 vs 4 | 168 | 0.095 | 0.000 |
| 1 vs 5 | 80 | 0.105 | 0.200 |
| 1 vs 6 | 28 | 0.065 | 0.000 |
| 2 vs 2 | 435 | 0.172 | 0.000 |
| 2 vs 3 | 1,800 | 0.156 | 0.000 |
| 2 vs 4 | 1,260 | 0.151 | 0.200 |
| 2 vs 5 | 600 | 0.163 | 0.167 |
| 2 vs 6 | 210 | 0.159 | 0.143 |
| 3 vs 3 | 1,770 | 0.157 | 0.200 |
| 3 vs 4 | 2,520 | 0.173 | 0.167 |
| 3 vs 5 | 1,200 | 0.180 | 0.143 |
| 3 vs 6 | 420 | 0.189 | 0.125 |
| 4 vs 4 | 861 | 0.201 | 0.143 |
| 4 vs 5 | 840 | 0.221 | 0.286 |
| 4 vs 6 | 294 | 0.240 | 0.250 |
| 5 vs 5 | 190 | 0.260 | 0.250 |
| 5 vs 6 | 140 | 0.272 | 0.222 |
| 6 vs 6 | 21 | 0.315 | 0.333 |

Two readings are available and they point the same way. Either larger signatures mean richer classes that necessarily share more of the common vocabulary, or the measure saturates as sets grow and would keep rising. The data cannot distinguish these, but they have the same implication: a single global Jaccard threshold treats small and large classes unequally, and a 0.3 threshold applied uniformly will flag proportionally more large classes. That is visible in Section 4, where the most-flagged classes include several of the largest.

## 3. Containment

| Statistic | Value |
|---|---:|
| Minimum | 0.000 |
| Median | 0.3333 |
| Mean | 0.3231 |
| Maximum | 1.000 |
| Pairs with full containment (containment = 1.0) | 1,000 |
| Classes taking part in at least one full-containment pair | 153 |

Full containment means one class's entire signature is a subset of the other's — the smaller class's evidence is wholly contained in the larger's. 1,000 of 13,203 pairs (7.6%) meet this, and 153 of 163 classes are involved in at least one, so containment is close to universal and gives almost no discrimination on its own.

### 3.1 Relation composition

Every pair falls into one of four set relations:

| Relation | Pairs | Share | Meaning |
|---|---:|---:|---|
| `cross` | 7,125 | 53.96% | Neither set contains the other; they overlap partially |
| `disjoint` | 5,078 | 38.46% | No shared element |
| `subset` | 947 | 7.17% | One set strictly contained in the other |
| `equal` | 53 | 0.40% | Identical sets |
| **Total** | **13,203** | **100%** | |

The `equal` population (53 pairs) and the `subset` population (947) together make 1,000, matching the full-containment count: containment 1.0 is exactly the union of strict subset and equality.

## 4. Threshold sensitivity

The 0.3 threshold is a design choice, and the paper's headline figure depends on it:

| Threshold | Pairs above it | Share of 13,203 | Classes involved |
|---|---:|---:|---:|
| 0.20 | 4,167 | 31.56% | 163 |
| **0.30** | **2,732** | **20.69%** | **162** |
| 0.40 | 1,191 | 9.02% | 155 |
| 0.50 | 490 | 3.71% | 132 |
| 0.60 | 347 | 2.63% | 119 |
| 0.75 | 63 | 0.48% | 68 |

At 0.20 every class is flagged; at 0.40, eight classes are clean; at 0.75 the flagged population has halved twice over. The choice of 0.3 is the protocol's: it triggers adjudication rather than rejection, so a permissive threshold costs review effort but cannot remove a class. A threshold of 0.5 would flag 132 of 163 classes, which is still nearly everything — the useful conclusion is that **no threshold in the 0.2–0.6 range produces a small flagged minority**. The signatures are dense enough that overlap is the normal case, not the exception.

### 4.1 The one clean class

At 0.3, 162 classes are involved in at least one flagged pair. The single exception is `ATI-C0162`, the only class in the 163 that also has no entry in the per-class trigger counts. Its three-pair signature — {`tool_call:data_flow`, `tool_call:exact_string`, `tool_response:exact_string`} — consists entirely of low-frequency combinations, so its Jaccard against every other class stays at or below the threshold.

### 4.2 Most and least flagged classes

| Class | Pairs above 0.3 |
|---|---:|
| `ATI-C0156` | 74 |
| `ATI-C0109` | 72 |
| `ATI-C0129` | 72 |
| `ATI-C0014` | 71 |
| `ATI-C0096` | 71 |
| `ATI-C0024` | 70 |
| `ATI-C0147` | 69 |
| `ATI-C0070` | 68 |
| `ATI-C0059` | 66 |
| `ATI-C0066` | 66 |
| `ATI-C0034` | 63 |
| `ATI-C0101` | 63 |
| `ATI-C0009` | 62 |
| `ATI-C0025` | 62 |
| `ATI-C0060` | 62 |

| Class | Pairs above 0.3 |
|---|---:|
| `ATI-C0026` | 1 |
| `ATI-C0091` | 1 |
| `ATI-C0112` | 1 |
| `ATI-C0142` | 1 |
| `ATI-C0073` | 2 |
| `ATI-C0143` | 2 |
| `ATI-C0080` | 3 |
| `ATI-C0132` | 3 |

A class can be flagged against at most 162 others; the maximum observed is 74, so even the most overlapping class is above the threshold against fewer than half the taxonomy. The spread from 1 to 74 is a factor of 74. The low end is occupied by classes whose signatures use rare point/type combinations. `ATI-C0080` and `ATI-C0132` are both built entirely on `payment_mandate` — the same three pairs — so between them they form identical-signature group 18 and have nothing to overlap with outside it. `ATI-C0026` is built entirely on `inter_agent_message`, a point used by 10 classes. `ATI-C0112` uses only `memory_write` pairs; `ATI-C0091` combines `memory_write:semantic` with `prompt:behavior_sequence`; `ATI-C0142` combines `data_flow:data_flow` with two `skill_code` pairs. Every one of them is a signature assembled from at least one low-frequency point. The high end is the opposite: `ATI-C0156`'s five pairs (`data_flow:data_flow`, `tool_call:behavior_sequence`, `tool_response:semantic`, `trace:behavior_sequence`, `trace:semantic`) are all among the corpus's frequent combinations, so it overlaps most of the taxonomy.

## 5. The 22 identical-signature groups

53 pairs share an identical element set, and those pairs form 22 groups covering 56 classes. Each group is a set of classes whose signatures are byte-identical — that is, the same set of (point, type) pairs, with no regard to how many elements sit at each pair or what they say.

| Group | Classes | Shared signature |
|---:|---:|---|
| 1 | 6 | `data_flow:data_flow`; `trace:behavior_sequence` |
| 2 | 4 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `trace:behavior_sequence` |
| 3 | 3 | `prompt:semantic`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| 4 | 3 | `trace:behavior_sequence`; `trace:semantic` |
| 5 | 3 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `data_flow:semantic` |
| 6 | 3 | `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| 7 | 3 | `data_flow:behavior_sequence`; `data_flow:data_flow` |
| 8 | 3 | `data_flow:data_flow`; `skill_code:code_ast`; `trace:behavior_sequence` |
| 9 | 2 | `prompt:semantic`; `trace:behavior_sequence` |
| 10 | 2 | `data_flow:data_flow`; `data_flow:semantic`; `trace:behavior_sequence` |
| 11 | 2 | `tool_call:behavior_sequence`; `tool_call:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| 12 | 2 | `tool_call:data_flow`; `tool_call:semantic`; `tool_response:semantic` |
| 13 | 2 | `data_flow:data_flow`; `tool_call:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| 14 | 2 | `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:semantic` |
| 15 | 2 | `prompt:semantic`; `tool_response:behavior_sequence`; `tool_response:semantic` |
| 16 | 2 | `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| 17 | 2 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| 18 | 2 | `payment_mandate:behavior_sequence`; `payment_mandate:data_flow`; `payment_mandate:semantic` |
| 19 | 2 | `data_flow:data_flow`; `prompt:semantic`; `trace:behavior_sequence` |
| 20 | 2 | `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| 21 | 2 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:semantic` |
| 22 | 2 | `prompt:semantic`; `tool_call:behavior_sequence`; `tool_description:semantic` |

Group membership:

| Group | Classes |
|---:|---|
| 1 | `ATI-C0009`, `ATI-C0025`, `ATI-C0060`, `ATI-C0067`, `ATI-C0105`, `ATI-C0144` |
| 2 | `ATI-C0045`, `ATI-C0083`, `ATI-C0088`, `ATI-C0090` |
| 3 | `ATI-C0002`, `ATI-C0013`, `ATI-C0018` |
| 4 | `ATI-C0012`, `ATI-C0039`, `ATI-C0135` |
| 5 | `ATI-C0021`, `ATI-C0123`, `ATI-C0146` |
| 6 | `ATI-C0037`, `ATI-C0046`, `ATI-C0115` |
| 7 | `ATI-C0044`, `ATI-C0108`, `ATI-C0139` |
| 8 | `ATI-C0118`, `ATI-C0136`, `ATI-C0140` |
| 9 | `ATI-C0003`, `ATI-C0107` |
| 10 | `ATI-C0004`, `ATI-C0133` |
| 11 | `ATI-C0007`, `ATI-C0077` |
| 12 | `ATI-C0010`, `ATI-C0019` |
| 13 | `ATI-C0015`, `ATI-C0027` |
| 14 | `ATI-C0028`, `ATI-C0051` |
| 15 | `ATI-C0032`, `ATI-C0097` |
| 16 | `ATI-C0038`, `ATI-C0063` |
| 17 | `ATI-C0059`, `ATI-C0066` |
| 18 | `ATI-C0080`, `ATI-C0132` |
| 19 | `ATI-C0109`, `ATI-C0129` |
| 20 | `ATI-C0114`, `ATI-C0134` |
| 21 | `ATI-C0148`, `ATI-C0152` |
| 22 | `ATI-C0153`, `ATI-C0158` |

Group 1 is the instructive case: six classes with a two-pair signature (`data_flow:data_flow` + `trace:behavior_sequence`) — the two most common pairs in the corpus. Any two of these six have Jaccard 1.0 and containment 1.0. They are separable in the minimal-subset sense (Section 6) because their full four-dimensional keys differ, but nothing in the signature distinguishes them.

## 6. Reconciling this with the minimal-subset result

The two results look contradictory and are not:

| Claim | Measure | Unit |
|---|---|---|
| Every class is separable on at most three dimensions | Disjointness of full value projections | Class vs class, over 4 dimensions |
| 38.5% of class pairs share no signature element; 20.7% exceed 0.3 Jaccard | Overlap of point/type pair sets | Class vs class, over the signature only |

A class's signature is a *coarsening* of its evidence: it discards which values the elements match and how many elements sit at each pair. Two classes can differ in every discriminative element and still have the same signature, if their elements happen to sit at the same points with the same types. The extreme case is exactly the 22 identical groups: Jaccard 1.0, separable in one or two dimensions.

This is why the paper says separability is a property of the projection, not of pairwise signature overlap. The signature-level measure answers a different question — *would a detector looking at these two classes be looking at the same places in the same way* — and by that measure the taxonomy is highly redundant. Both are true and they describe the same 163 classes.

It also means the 20.7% flagged share is not a defect count. The admission protocol flags overlap for adjudication rather than rejection, and the outcome, documented in `analysis/C_relationship_to_atd_atr.md`, is that all 163 classes were admitted with the flagged overlaps recorded.

## 7. Coverage

The paper's coverage claim is a separate computation from the overlap analysis, and it rests on declared membership:

| Quantity | Value |
|---|---:|
| Source entries | 356 |
| Entries assigned to a class | 356 |
| Entries in more than one class | 0 |
| Classes whose size equals its declared membership | 163 of 163 |
| Entries with no agent-side observable surface (CWE code-level weaknesses) | 13 |
| Entries for which observability is meaningful | 343 |
| Of those, covered by a class | 343 |

The partition is exact: size sums to 356 and declared membership sums to 356, with no multi-owner entry. The 13 excluded entries are code-level weakness descriptions that do not name an agent-side surface; they remain in the taxonomy as class members, and are excluded only from the observability denominator, which is why the figure can be 343/343 in one place and 356/356 in another without inconsistency.

## 8. How to reproduce

Deterministic; no model access.

1. For each OAS file, build the signature set `{(e.observability_point, e.type) for e in elements}`.
2. For all 13,203 unordered pairs, compute Jaccard and containment from the two sets.
3. Tally the histogram, and count pairs above each threshold → Sections 2 and 4.
4. Group classes by identical signature → Section 5.
5. Coverage: sum `size` over classes and compare with the entry count in `data/decomposition.jsonl`.

Fig. 3 is the histogram of Section 2.1 with its cumulative distribution overlaid; both axes are reproducible from the same pair list.

## 9. What this analysis does not establish

It does not establish that the taxonomy is over-split. The signature is a lossy view, and two classes with identical signatures may be entirely distinct attacks; the 22 identical groups are not 22 cases of duplication, as the minimal-subset result shows. Nor does it establish that the 0.3 threshold is right — Section 4 shows the flagged count is highly threshold-sensitive and that no threshold in the useful range produces a clean taxonomy. What the analysis does establish is that point/type signature overlap is the normal state of this taxonomy rather than an anomaly, and that a rule engine built from these OAS would frequently be examining the same points in the same way for different classes — which is itself an argument for the layer the paper proposes, since the discriminative work is being done by the element content, not by the point/type placement.
