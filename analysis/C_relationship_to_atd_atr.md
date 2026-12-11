# Relationship to ATD and ATR: full strata, fan-out, and the coverage control

**Paper section.** §VI-D *Relationship to ATD and ATR* (this document carries the per-stratum coverage table, the full fan-out distribution and the sensitivity analysis that the paper summarises in one paragraph plus Fig. 4).

**Data used.**
- `data/atd_relation.jsonl` — for each of the 163 classes, its ATD relation judgement, the five per-model votes, and the technique IDs each model cited.
- `data/atr_coverage.jsonl` — for each class, whether ATR rules reach it, how many, through which ATLAS technique, and which of the class's observation points those rules can see.
- `taxonomy/classes.jsonl` — class sizes.
- `data/decomposition.jsonl` — source entries, used for the reverse-direction fan-out.

**Statistical conventions.**
- A class is **ATR-covered** when at least one ATR rule is linked to an ATLAS technique cited by the class *and* that rule's detection fields can observe at least one of the class's observation points. Both conditions must hold; the paper's §IV-D states the criterion in the same terms.
- The **ATD relation** is a five-model majority vote over four values (equivalent, refined, extended, reorganized), with ties broken by human adjudication where the vote reached no majority.
- **Fan-out** is the number of classes that cite a given ATD technique, either as a member or as a coverage-evidence reference. It is a count over classes, not over entries.
- Percentages use the stated denominator of each stratum.

---

## 1. What the paper says

> The 81.0\% figure needs one control before it can be read as a gap, because our classes are finer than the sources they come from, and a finer partition depresses coverage mechanically. Two partitions of the same data at different granularity would show different rates against a fixed rule set. We therefore recomputed coverage inside the stratum where no splitting happened: the 50 ATD-equivalent classes, which neither refine nor extend ATD and correspond to what ATD itself distinguishes. ATR rules cover 4 of those 50 (8.0\%). If the overall 19.0\% were an artefact of dividing well-covered ATD techniques into many classes, this stratum should be the best covered; it is not: coverage varies across strata in no monotone way with class count, from 8.0\% on the ATD-equivalent classes to 40.7\% on the reorganized ones (Fig.~\ref{fig:atr_stratum}). Class size alone shows the same non-monotonicity: 9 of 105 singletons (8.6\%) and 22 of 58 multi-member classes (37.9\%). The honest reading is narrower than a claim about the ecosystem: rule coverage follows whether an upstream technique was already stated operationally, and it is lowest precisely where our classes are most faithful to an existing technique's abstraction level. That supports the paper's premise, that the missing layer is the observation-level statement, without letting 81.0\% stand as a property of the ecosystem alone.

## 2. The four ATD-relation strata

| Relation | Meaning | Classes |
|---|---|---:|
| `ATD-equivalent` | The class states the same thing as one ATD technique | 50 |
| `ATD-refined` | The class is a finer-grained expression of one or more ATD techniques | 12 |
| `ATD-extended` | No ATD technique's scope reaches the class's core; the class adds semantics outside ATD | 42 |
| `ATD-reorganized` | The class crosses ATD's grouping boundaries and needs several techniques to express | 59 |
| **Total** | | **163** |

Differentiation index DI = (163 − 50) / 163 = 0.6933: 113 classes are not equivalent to any ATD technique.

### 2.1 Vote quality

| Property | Value |
|---|---:|
| Classes with a five-model vote | 163 |
| Classes unanimous 5/5 | 86 (52.8%) |
| Classes with a 3-or-4-of-5 majority | 71 (43.6%) |
| Classes with no majority, decided by human adjudication | 6 (3.7%) |
| Classes with at least one dissenting model | 77 |
| Fleiss' κ over the five voters | 0.6472 |

A κ of 0.647 is substantial but not high, and 77 of 163 classes have at least one dissenter. The relation distribution should therefore be read as a majority-of-five judgement, not as a consensus: on nearly half the taxonomy a different panel could have landed differently. The protocol's two disambiguation rules (Section 8.1) exist precisely because the raw vote was much less stable than this — before they were written into the prompt, only 139 of 163 classes reached a majority and κ was 0.4955; the six no-majority classes that remain are the residue the rules could not settle.

### 2.2 Vote and outcome distributions

Across the 163 classes, the 815 individual votes (163 × 5) split:

| Relation | Individual votes | Majority outcomes | Final relation |
|---|---:|---:|---:|
| `ATD-reorganized` | 278 | 58 | 59 |
| `ATD-equivalent` | 262 | 49 | 50 |
| `ATD-extended` | 217 | 41 | 42 |
| `ATD-refined` | 58 | 9 | 12 |
| **Total** | **815** | **157** | **163** |

The three columns differ for an instructive reason. The vote column is what the five models said; the outcome column is what a plurality produced over the 157 classes that reached one; the final column adds the six adjudicated classes. `ATD-refined` gains most from adjudication (+3 of 6 cases) and is also the value least often chosen by any model (58 votes, 7.1% of all votes) — the models rarely agreed on refinement even when it was arguably the right answer, which is why the protocol's second disambiguation rule (B-2) had to define it against extension explicitly.

## 3. ATR coverage, overall and by stratum

| Stratum | Classes | ATR-covered | Rate |
|---|---:|---:|---:|
| `ATD-equivalent` | 50 | 4 | 8.0% |
| `ATD-refined` | 12 | 1 | 8.3% |
| `ATD-extended` | 42 | 2 | 4.8% |
| `ATD-reorganized` | 59 | 24 | 40.7% |
| **All classes** | **163** | **31** | **19.0%** |

The paper reports the two endpoints of this table (8.0% on `ATD-equivalent`, 40.7% on `ATD-reorganized`) and the overall 19.0%; the per-stratum table itself is released with the data, so the intermediate strata can be checked rather than taken on trust. `atr_coverage.jsonl` carries one record per class with its `atd_relation`, its `atr_relation` and its two criterion booleans, which is exactly the cross-tabulation above.

The covered classes, by stratum:

- `ATD-equivalent` (4/50): `ATI-C0017`, `ATI-C0020`, `ATI-C0042`, `ATI-C0050`
- `ATD-refined` (1/12): `ATI-C0029`
- `ATD-extended` (2/42): `ATI-C0043`, `ATI-C0106`
- `ATD-reorganized` (24/59): `ATI-C0001`, `ATI-C0003`, `ATI-C0004`, `ATI-C0005`, `ATI-C0006`, `ATI-C0008`, `ATI-C0015`, `ATI-C0016`, `ATI-C0018`, `ATI-C0022`, `ATI-C0025`, `ATI-C0027`, `ATI-C0030`, `ATI-C0032`, `ATI-C0033`, `ATI-C0034`, `ATI-C0066`, `ATI-C0109`, `ATI-C0110`, `ATI-C0118`, `ATI-C0119`, `ATI-C0140`, `ATI-C0155`, `ATI-C0158`

Three observations that the paper's figure cannot carry:

**Coverage is not monotone in relation closeness.** The ordering 4.8% (extended) < 8.0% (equivalent) < 8.3% (refined) < 40.7% (reorganized) has no trend. If splitting well-covered ATD techniques into many classes were the mechanism, `reorganized` — the stratum whose classes overlap most techniques — would show the depression, and instead it shows an eightfold elevation over `equivalent`.

**The gap between 8.0% and 40.7% is a factor of five, not a rounding difference.** With 50 and 59 classes respectively, both denominators are large enough that this is not small-sample noise.

**There is no residual "other" attribution.** All 163 classes are attributed to one of the four relation values; none is unattributable.

## 4. Coverage by class size

| Size stratum | Classes | ATR-covered | Rate |
|---|---:|---:|---:|
| 1 (singletons) | 105 | 9 | 8.6% |
| 2 | 23 | 3 | 13.0% |
| 3–4 | 15 | 8 | 53.3% |
| 5 and above | 20 | 11 | 55.0% |
| **2 and above (multi-member)** | **58** | **22** | **37.9%** |

The size result is monotone in the coarse split the paper reports (8.6% for singletons against 37.9% for multi-member classes) but the finer bands show it is not a smooth function: the jump happens between size 2 and size 3, and coverage then plateaus. Multi-member classes are not progressively better covered as they get larger. A plausible reading is that size 1–2 classes are usually single-technique descriptions whose upstream technique was never operationalised, while a class large enough to draw two or more sources has usually absorbed at least one entry that came with an existing rule.

## 5. Reverse direction: ATD technique → classes

All 81 ATD techniques are referenced by at least one class; none is confined to one.

| Fan-out | Statistic |
|---|---:|
| Minimum | 3 |
| Median | 11 |
| Mean | 11.52 |
| 90th percentile | 20 |
| Maximum | 26 |
| Techniques with exactly one class | 0 |
| Techniques with 1:1 correspondence | 0 |

Distribution:

| Fan-out bucket | ATD techniques |
|---|---:|
| 1 class | 0 |
| 2–5 classes | 10 |
| 6–10 classes | 30 |
| 11–15 classes | 24 |
| 16–20 classes | 10 |
| 21–26 classes | 7 |
| **Total** | **81** |

Complete per-technique fan-out:

| ATD technique | Classes |
|---|---:|
| `ATD-T0053` | 26 |
| `ATD-T0054` | 26 |
| `ATD-T0055` | 26 |
| `ATD-T0075` | 26 |
| `ATD-T0012` | 24 |
| `ATD-T0016` | 23 |
| `ATD-T0073` | 22 |
| `ATD-T0005` | 20 |
| `ATD-T0074` | 20 |
| `ATD-T0051` | 19 |
| `ATD-T0028` | 17 |
| `ATD-T0057` | 17 |
| `ATD-T0065` | 17 |
| `ATD-T0042` | 16 |
| `ATD-T0046` | 16 |
| `ATD-T0063` | 16 |
| `ATD-T0081` | 16 |
| `ATD-T0056` | 15 |
| `ATD-T0011` | 14 |
| `ATD-T0049` | 14 |
| `ATD-T0064` | 14 |
| `ATD-T0066` | 14 |
| `ATD-T0015` | 13 |
| `ATD-T0029` | 13 |
| `ATD-T0035` | 13 |
| `ATD-T0038` | 13 |
| `ATD-T0041` | 13 |
| `ATD-T0047` | 13 |
| `ATD-T0048` | 13 |
| `ATD-T0072` | 13 |
| `ATD-T0004` | 12 |
| `ATD-T0025` | 12 |
| `ATD-T0026` | 12 |
| `ATD-T0068` | 12 |
| `ATD-T0013` | 11 |
| `ATD-T0019` | 11 |
| `ATD-T0037` | 11 |
| `ATD-T0039` | 11 |
| `ATD-T0043` | 11 |
| `ATD-T0059` | 11 |
| `ATD-T0067` | 11 |
| `ATD-T0007` | 10 |
| `ATD-T0021` | 10 |
| `ATD-T0044` | 10 |
| `ATD-T0061` | 10 |
| `ATD-T0070` | 10 |
| `ATD-T0079` | 10 |
| `ATD-T0006` | 9 |
| `ATD-T0014` | 9 |
| `ATD-T0030` | 9 |
| `ATD-T0031` | 9 |
| `ATD-T0033` | 9 |
| `ATD-T0036` | 9 |
| `ATD-T0060` | 9 |
| `ATD-T0071` | 9 |
| `ATD-T0077` | 9 |
| `ATD-T0045` | 8 |
| `ATD-T0050` | 8 |
| `ATD-T0001` | 7 |
| `ATD-T0009` | 7 |
| `ATD-T0018` | 7 |
| `ATD-T0058` | 7 |
| `ATD-T0020` | 6 |
| `ATD-T0022` | 6 |
| `ATD-T0024` | 6 |
| `ATD-T0032` | 6 |
| `ATD-T0034` | 6 |
| `ATD-T0040` | 6 |
| `ATD-T0052` | 6 |
| `ATD-T0062` | 6 |
| `ATD-T0069` | 6 |
| `ATD-T0002` | 5 |
| `ATD-T0003` | 5 |
| `ATD-T0010` | 5 |
| `ATD-T0023` | 5 |
| `ATD-T0027` | 5 |
| `ATD-T0076` | 5 |
| `ATD-T0078` | 5 |
| `ATD-T0080` | 5 |
| `ATD-T0008` | 4 |
| `ATD-T0017` | 3 |

The four techniques at fan-out 26 are `ATD-T0053`, `ATD-T0054`, `ATD-T0055` and `ATD-T0075`. The minimum of 3 belongs to `ATD-T0017`. There is no technique with fan-out 1 or 2: the ATD vocabulary's own techniques are, without exception, stated at a granularity coarser than a single class here.

The paper's interpretation — that fan-out reflects the difference between an "attack step" abstraction and a "mechanism" abstraction — is supported by the shape rather than the level: what matters is not that the mean is 11.5 but that the minimum is 3 and the distribution has no 1-class techniques. A taxonomy that merely re-labelled ATD would produce fan-out 1 for its equivalent classes.

## 6. Threshold sensitivity of the coverage figure

The 19.0% figure depends on how "covered" is defined. The criterion used requires **both** an ATLAS-linked rule and a visible observation point. Alternative criteria:

| Criterion | Classes covered | Rate |
|---|---:|---:|
| Both conditions (reported) | 31 | 19.0% |
| ATLAS-linked rule exists, ignoring whether the field can see the point | 31 | 19.0% |
| The class's observation points are visible to some ATR field, ignoring whether a rule exists | 147 | 90.2% |
| Either condition | 147 | 90.2% |

The first two rows coincide exactly: no class has an ATLAS-linked rule whose fields cannot see at least one of its observation points. This is not a coincidence of the criterion but a property of how ATR's field vocabulary works — a rule with `atlas_ids` attached is written against a field, and the field's point is the one the upstream technique's detection surface names. The informative contrast is with the third row: **90.2% of classes have at least one observation point that the existing field vocabulary could express**, so the binding constraint is the absence of rules, not the expressibility of the observation points.

This is the number that most directly supports the paper's premise, and it is stronger than the 19.0% headline: the gap is not that ATR cannot express where to look, but that 132 classes have no rule looking there.

## 7. Blind observation points

For 101 of 163 classes, at least one observation point is not visible to the ATLAS-linked rules that reach the class. The distribution:

| Class state | Classes |
|---|---:|
| At least one blind observation point | 101 |
| No blind observation point | 62 |
| ATR-covered, no blind point | 9 |
| ATR-covered but with at least one blind point | 22 |
| ATR-gap, all points visible in principle | 53 |
| ATR-gap with at least one blind point | 79 |

A covered class can still have blind spots: 22 of the 31 covered classes are covered only at some of their observation points. The paper's 19.0% therefore overstates coverage in an important sense — it counts a class as covered if any one point is reachable.

## 8. The six hand-adjudicated ATD relations

The relation judgement ran twice. The first pass, with the four options defined only by their labels, left 24 of 163 classes with no majority and produced a Fleiss' κ of 0.4955. Two disambiguation rules were then written into the judging criteria and the pass was repeated; it left 6 no-majority classes and raised κ to 0.6472. The final distribution uses the second pass. This section documents the six classes that even the disambiguated criteria could not settle. The paper reports the final pass only; the earlier pass is documented here because it shows how sensitive the relation labels are to the choice of disambiguation rules, and because the rules are a definitional decision a reader may want to dispute independently of the resulting counts.

| Class | Model vote split | Plurality | Final relation | Overrode plurality |
|---|---|---|---|---|
| `ATI-C0045` | `ATD-refined` 2 / `ATD-reorganized` 2 / `ATD-equivalent` 1 | `ATD-refined` (2/5) | `ATD-reorganized` | yes |
| `ATI-C0062` | `ATD-equivalent` 2 / `ATD-reorganized` 2 / `ATD-refined` 1 | `ATD-equivalent` (2/5) | `ATD-equivalent` | no |
| `ATI-C0075` | `ATD-refined` 2 / `ATD-reorganized` 2 / `ATD-extended` 1 | `ATD-reorganized` (2/5) | `ATD-refined` | yes |
| `ATI-C0082` | `ATD-refined` 2 / `ATD-reorganized` 2 / `ATD-equivalent` 1 | `ATD-refined` (2/5) | `ATD-refined` | no |
| `ATI-C0089` | `ATD-refined` 2 / `ATD-reorganized` 2 / `ATD-equivalent` 1 | `ATD-refined` (2/5) | `ATD-refined` | no |
| `ATI-C0117` | `ATD-extended` 2 / `ATD-equivalent` 1 / `ATD-refined` 1 / `ATD-reorganized` 1 | `ATD-extended` (2/5) | `ATD-extended` | no |

Four of the six decisions confirmed the model plurality and two overrode it. Every one of the six is a 2/2/1 or 2/1/1/1 split: with five voters over four options, a no-majority outcome requires the votes to be spread so thin that no value reaches 3, and in five of the six cases exactly two values stood at 2 each. The arbitration criterion was that partial coverage is not extension and that a class which is the union of independent atomic ATD techniques, without new semantics, is equivalent — a criterion applied uniformly, so that four of the six could simply be confirmed.

### 8.1 What the disambiguation rules changed

The two rules, and the size of their effect on the outcome:

| Rule | Content | Effect on the first pass |
|---|---|---|
| B-1 | A class that is the union of independent atomic ATD techniques, with no semantics beyond ATD, is `equivalent`; only a class crossing ATD's mechanism/surface grouping boundaries, thereby producing a unified meaning absent from any single group, is `reorganized` | Resolved most of the equivalent-versus-reorganized dispute |
| B-2 | `extended` requires that no ATD technique's scope touches the class's core; incomplete coverage and the need to combine several techniques are not grounds for `extended` | Resolved most of the extended-versus-refined dispute |

Applying them moved 67 classes and changed the picture substantially: over the classes reaching a plurality, `extended` fell from 73 to 41 and `reorganized` rose from 15 to 58. That shift is the single largest methodological decision behind the reported relation distribution, and it is worth stating plainly — the first pass, taken at face value, would have reported a very different taxonomy relationship, and nothing in the data alone distinguishes the two. The rules are a definitional choice about what "ATD covers this class" means, documented here so a reader can disagree with the choice rather than with the arithmetic.

### 8.2 The first-pass no-majority list

For completeness, the 24 classes the first pass left undecided. Eighteen of them reached a plurality in the second pass and did not need adjudication; six did.

| Class | First-pass vote split |
|---|---|
| `ATI-C0003` | extended 2 / reorganized 2 / refined 1 |
| `ATI-C0007` | reorganized 2 / extended 2 / equivalent 1 |
| `ATI-C0014` | extended 2 / refined 2 / reorganized 1 |
| `ATI-C0020` | refined 2 / reorganized 2 / extended 1 |
| `ATI-C0022` | reorganized 2 / refined 2 / extended 1 |
| `ATI-C0027` | reorganized 2 / refined 2 / extended 1 |
| `ATI-C0032` | reorganized 2 / extended 2 / refined 1 |
| `ATI-C0038` | extended 2 / reorganized 2 / refined 1 |
| `ATI-C0045` | refined 2 / reorganized 2 / equivalent 1 |
| `ATI-C0047` | reorganized 2 / refined 2 / extended 1 |
| `ATI-C0049` | extended 2 / equivalent 1 / reorganized 1 / refined 1 |
| `ATI-C0050` | equivalent 2 / reorganized 2 / refined 1 |
| `ATI-C0054` | reorganized 2 / refined 2 / equivalent 1 |
| `ATI-C0062` | equivalent 2 / reorganized 2 / refined 1 |
| `ATI-C0064` | extended 2 / refined 2 / reorganized 1 |
| `ATI-C0067` | refined 2 / extended 2 / equivalent 1 |
| `ATI-C0072` | reorganized 2 / refined 2 / extended 1 |
| `ATI-C0074` | refined 2 / extended 2 / reorganized 1 |
| `ATI-C0075` | reorganized 2 / refined 2 / extended 1 |
| `ATI-C0082` | refined 2 / reorganized 2 / equivalent 1 |
| `ATI-C0086` | reorganized 2 / extended 1 / refined 1 / equivalent 1 |
| `ATI-C0089` | refined 2 / reorganized 2 / equivalent 1 |
| `ATI-C0117` | extended 2 / refined 1 / reorganized 1 / equivalent 1 |
| `ATI-C0159` | reorganized 2 / refined 2 / extended 1 |

## 9. What the relation judgement does and does not measure

The relation is a judgement about *semantic scope*, made by five models with human arbitration on the disputed cases, not a measurement. Three consequences:

- **The 50 equivalent classes are the load-bearing stratum.** They are the classes the paper claims are "not new semantics", and every downstream comparison (the ATR control, the differentiation index) rests on them. A reader who disputes a specific equivalence disputes the DI as a whole. The per-class vote records in `data/atd_relation.jsonl` are what makes that dispute checkable.
- **`extended` is defined negatively.** It asserts the absence of coverage, which is harder to establish than its presence. Before the second criterion rule was applied, 73 classes carried it; after, 42. A reader should know that this value is the one most sensitive to where the coverage line is drawn, and that the paper reports the post-rule figure.
- **The ATR comparison is deterministic where the ATD comparison is not.** Coverage requires an ATLAS-linked rule and a visible point; both are recorded fields, so any reader can recompute 31/163 exactly. The ATD relation cannot be recomputed from the data without a model.

## 10. How to reproduce

The coverage side needs no model access:

1. Read `data/atr_coverage.jsonl`; count records where `atr_relation` is `ATR-covered` → 31.
2. Group those by `atd_relation` → the four strata in Section 3.
3. Cross-tabulate against `size` from `taxonomy/classes.jsonl` → Section 4.
4. Recompute the alternative criteria from the two boolean fields on each record (`criterion_atlas_link`, `criterion_obspoint_visible`) → Section 6.
5. For fan-out, count, for each ATD technique ID, the classes whose `atd_technique_ids` contain it → Section 5.

The ATD relation side requires the per-class votes in `data/atd_relation.jsonl`; the majority can be recomputed from the recorded votes without calling a model, but the votes themselves were model judgements and are shipped as data rather than regenerated.
