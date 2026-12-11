# Multi-round construction: five generate–review rounds in full

**Paper section.** §VI-H *Multi-Round Construction* (this document carries the per-round verdicts, per-class trajectories, per-dimension failure rates and issue counts that the paper compresses into one paragraph).

**Data used.**
- The per-class review record (`review_trajectory` with verdict and severity per round, `approve_round`, `reject_rounds`, `last_review_round`, `final_verdict`, `final_reject_issue_count`, `final_reject_dims_failed`, `n_versions`, `status`) was an intermediate table, not part of the released artifact. Every count derived from it is reported in full below; `scripts/s8_multi_round.py` recomputes them from a manifest you supply.
- The raw reviewer output for each round, one record per class per review, with per-dimension pass/fail verdicts and issue lists, is likewise not shipped. The aggregate counts appear throughout this document.
- `oas/ATI-C####.json` — the final OAS documents.

**Statistical conventions.**
- A **round** is one complete review of every class still outstanding plus one complete revision of every returned class. Half-rounds do not count.
- A class is **approved** in a round when the reviewer's verdict is `approve`; it then leaves the pool and is not reviewed again.
- **Distinct classes approved** is the number of different classes approved at least once. It differs from the sum of per-round approval counts when a class is approved more than once — see Section 3.
- The reviewer's per-dimension verdicts are `dim1_selection` (choice of discriminating dimensions), `dim2_elements`, `dim3_logic` (the detection expression), `dim4_logic_note` (the prose explanation), and `coverage`.
- All 163 final documents pass structural validation regardless of reviewer verdict; the two counts are reported separately throughout.

---

## 1. What the paper says

> OAS authoring ran in five generate-review rounds with fixed role separation: one model drafted and revised, a different model reviewed and never generated, and neither role was swapped. A round is one full review plus a complete revision. Round one, applied to all 163 classes, approved 16 (9.8\%) and returned 147; from the second round the per-round approval rate fell monotonically from 49.0\% to 34.7\% to 24.5\% to 21.6\% on the shrinking pool of rejected classes, and newly approved classes fell from 72 to 8, showing a clear ceiling on what further rounds yield. By round five 134 distinct classes (82.2\%) had been approved and 29 remained below the reviewer's bar; the per-round approval counts sum past 134 because two classes were approved twice, so the cumulative figure counts each class once. Mechanical validation ran before each submission, and all 163 final documents pass the structural checks. The 29 unresolved classes were admitted on structural grounds, since they satisfy the four admission criteria of Section~\ref{sec:admission}, not on reviewer approval, and we report the two counts separately rather than collapsing them.

## 2. Role separation

| Role | Function | Constraint |
|---|---|---|
| Drafter / reviser | Wrote every OAS revision | Never reviewed |
| Reviewer | Reviewed every OAS in every round | Never generated or revised |

The two roles used different models and were never swapped. The pipeline is one-directional: draft → review → revise → review → … . A reviewer's verdict is the only gate a class must pass to leave the pool, but it is not the only gate a class must pass to be admitted — see Section 7.

## 3. Round-by-round accounting

| Round | Classes reviewed | Approved | Returned | Approval rate | Newly approved, cumulative | Cumulative rate |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 163 | 16 | 147 | 9.8% | 16 | 9.8% |
| 2 | 147 | 72 | 75 | 49.0% | 88 | 54.0% |
| 3 | 75 | 26 | 49 | 34.7% | 114 | 69.9% |
| 4 | 49 | 12 | 37 | 24.5% | 126 | 77.3% |
| 5 | 37 | 8 | 29 | 21.6% | **134** | **82.2%** |
| **Sum** | **471 review-instances** | **134** | **337** | — | — | — |

Two numbers need care because they look inconsistent and are not:

**The per-round approvals sum to exactly 134.** In the manifest, no class carries two `approve` verdicts: the 16 + 72 + 26 + 12 + 8 = 134 approvals are 134 distinct classes, and 29 classes are never approved. The 134 + 29 = 163 identity holds exactly. Two classes do appear twice in the round-3 raw reviewer output with the same verdict (`ATI-C0002` and `ATI-C0003`, both `approve` twice), but that is a duplicated record within that round's file, not a second approval. Deduplicating gives the 26 above. So: **134 distinct classes approved, 29 never approved, no class approved twice.**

**The 471 review-instances are not 471 distinct reviews of distinct classes.** They are the sum of the "classes reviewed" column, and a class reviewed in rounds 1, 2 and 3 counts three times. The number of distinct class-round review events is the same 471; the number of distinct classes is 163.

### 3.1 The convergence curve

```
100% |                                          ● 82.2%
 80% |                              ● 77.3%
 60% |                    ● 69.9%
 40% |          ● 54.0%
 20% |  ● 9.8%
  0% +----+----+----+----+----
      R1   R2   R3   R4   R5
```

The shape is a long tail with one dominant step. Round 2 alone resolves 72 classes, 53.7% of everything that will ever be approved; rounds 4 and 5 together resolve 20, 14.9%. Monotone decline in both the rate and the count is what distinguishes a converging process from one that would eventually clear everything given more rounds.

### 3.2 Issue counts

| Round | Classes reviewed | Major | Minor | None | Issues raised |
|---|---:|---:|---:|---:|---:|
| 1 | 163 | 137 | 10 | 16 | 697 |
| 2 | 147 | 66 | 51 | 30 | 341 |
| 3 | 75 | 42 | 18 | 15 | 183 |
| 4 | 49 | 31 | 10 | 8 | 130 |
| 5 | 37 | 28 | 2 | 7 | 99 |
| **Total** | | **304** | **91** | **76** | **1,450** |

Issue volume falls by 85.8% from round 1 to round 5, faster than the class count falls (77.3%), so the per-class issue density drops too. But the *severity* mix gets worse: in round 1, 137 of 163 reviews were `major`; in round 5, 28 of 37. The absolute number of `major` verdicts falls from 137 to 28, but as a share of the pool it rises from 84.0% to 75.7% — the classes that survive to late rounds are not getting structurally better, they are the ones whose defects are hardest to fix.

## 4. Per-class trajectories

Every class follows one of six shapes:

| Trajectory | Classes | Share | Meaning |
|---|---:|---:|---|
| approve in round 1 | 16 | 9.8% | Passed first time |
| reject, approve | 72 | 44.2% | Cleared after one revision |
| reject, reject, approve | 26 | 16.0% | Two revisions |
| reject, reject, reject, approve | 12 | 7.4% | Three revisions |
| reject, reject, reject, reject, approve | 8 | 4.9% | Four revisions |
| reject × 5 | **29** | **17.8%** | Never cleared |
| **Total** | **163** | **100%** | |

115 classes (70.6%) clear within two rounds. 49 classes (30.1%) form the tail that costs the majority of the review effort: rounds 3–5 process 75, 49 and 37 classes respectively, and 29 of those never exit.

A seventh shape exists in the raw data and is *not* a taxonomy outcome: one class appears in round 3's file without a parsed verdict (a parse failure, retried and recovered). It is excluded from the table above and resolved in the manifest.

### 4.1 Convergence against class size

| Class size | Classes | Cleared | Never cleared | Share never cleared |
|---|---:|---:|---:|---:|
| 1 (singleton) | 105 | 88 | 17 | 16.2% |
| 2 or more | 58 | 46 | 12 | 20.7% |
| **Total** | **163** | **134** | **29** | 17.8% |

Multi-member classes failed slightly more often than singletons (20.7% against 16.2%). At these counts that difference is not statistically meaningful — 12 of 58 against 17 of 105 is well within chance — and it should not be read as evidence that larger classes were harder to author. If anything the direction is counter-intuitive: a multi-member class has more members to synthesise a coherent definition over, so one might predict it to be harder, but the data neither confirms nor refutes that.

### 4.2 Document versions per class

| Versions produced | Classes | Approve round |
|---|---:|---|
| 1 | 16 | 1 |
| 2 | 72 | 2 |
| 3 | 26 | 3 |
| 4 | 12 | 4; plus 14 classes never approved |
| 5 | 5 | 5; plus 15 classes never approved |

The never-approved classes split between those that reached a fifth version (15) and those that stopped at a fourth (14); the latter were the classes whose remaining defects were judged upstream rather than revisable.

## 5. Per-dimension failure rates

The reviewer scored five dimensions per class. The table gives classes failing each dimension over classes reviewed that round:

| Round | dim1 selection | dim2 elements | dim3 logic | dim4 logic_note | coverage |
|---|---|---|---|---|---|
| 1 | 19/163 = 11.7% | 116/163 = 71.2% | 122/163 = **74.8%** | 109/163 = 66.9% | 99/163 = 60.7% |
| 2 | 25/147 = 17.0% | 49/147 = 33.3% | 59/147 = 40.1% | 54/147 = 36.7% | 36/147 = 24.5% |
| 3 | 15/75 = 20.0% | 33/75 = 44.0% | 37/75 = 49.3% | 38/75 = **50.7%** | 28/75 = 37.3% |
| 4 | 14/49 = 28.6% | 23/49 = 46.9% | 26/49 = 53.1% | 31/49 = **63.3%** | 20/49 = 40.8% |
| 5 | 15/37 = **40.5%** | 19/37 = 51.4% | 19/37 = 51.4% | 24/37 = **64.9%** | 16/37 = 43.2% |

Four observations, and the third and fourth are the ones that matter:

**Round 1 to round 2 is a collapse across every dimension.** Elements 71.2% → 33.3%, logic 74.8% → 40.1%, coverage 60.7% → 24.5%. The first-round drafts carried structural defects that one revision removed en masse.

**The apparent worsening after round 2 is survivorship, not regression.** The denominator is only the classes that failed the previous round. As the easy cases leave, the residual pool is by construction the harder ones, so per-dimension failure rates rise while the absolute count of failing classes falls.

**`dim4_logic_note` is the worst dimension in four of five rounds.** The prose explanation failing to match the actual detection expression is the most persistent defect class in the whole exercise, and it is the one that no amount of expression-level fixing addresses. It rises monotonically from 66.9% to 64.9% while staying the highest or near-highest throughout.

**`dim1_selection` is the only dimension that worsens monotonically in real terms:** 11.7% → 17.0% → 20.0% → 28.6% → 40.5%. This is not survivorship alone, because the share rises at every step rather than only after the pool has been winnowed. The cause is structural: the selected dimensions and their values come from upstream, and the drafting stage is not permitted to change them. When the reviewer objects to a selection, the drafter can only rewrite the justification, so the objection survives to the next round by construction. Ten of the 29 never-cleared classes are attributed to this in the original analysis.

## 6. The 29 classes that never cleared

| Property | Value |
|---|---:|
| Classes | 29 (17.8%) |
| Rounds reviewed | 5 |
| Issues raised in their final review | 98 |
| Final severity `major` | 28 |
| Final severity `minor` | 1 |

### 6.1 Which dimensions were still failing at the end

Counting how many of the 29 had each combination of failing dimensions in their final review:

| Failing dimensions in the final review | Classes |
|---|---:|
| all five | 5 |
| coverage, elements, logic, logic_note | 4 |
| elements only | 4 |
| coverage, selection, logic_note | 4 |
| elements, logic, logic_note | 4 |
| coverage, selection, logic, logic_note | 3 |
| selection, elements, logic, logic_note | 1 |
| elements, logic_note | 1 |
| logic, logic_note | 1 |
| selection only | 1 |
| selection, logic, logic_note | 1 |
| **Total** | **29** |

`dim4_logic_note` appears in 24 of the 29 final failures, `dim2_elements` and `dim3_logic` in 19 each, `coverage` in 16 and `dim1_selection` in 15. The explanation-versus-expression mismatch is again the most common defect, and it is present in 83% of the classes that never cleared. No single dimension accounts for the residuum — these are classes with several things wrong at once, not classes blocked by one fixable defect.

### 6.2 Root causes, by class

The original analysis grouped the 29 by cause; a class can appear under more than one:

| Cause | Classes | Nature |
|---|---:|---|
| Selection depends on an upstream attribute this stage cannot change | 10 | Structural, unfixable here |
| Coverage / under-detection | 10 | Design trade-off |
| Polarity direction wrong | 8 | Has a single correct answer, repeatedly got it wrong |
| Explanation inconsistent with the expression | 27 | The dominant defect |
| Observation-point mismatch | 9 | Structural |
| `supporting_logic` misuse | 7 | Schema misunderstanding |

Two of these are qualitatively different from the rest. The **selection** cause is genuinely unfixable at this stage: the selected dimensions and values are inputs, and 10 classes can never pass while the upstream constraint stands. The **polarity** cause is the opposite — there is one correct answer, and the drafter got it wrong repeatedly. Neither is a capability limit of the reviewer.

### 6.3 Representative reviewer findings

Verbatim excerpts from the final review of classes that never cleared, translated. They show the flavour of what survives five rounds:

- `ATI-C0001`: "This round fixed E1's executability, parts of the E2/E9 boundary, the strong/weak split of E5/E11, and the terminology limits on E4, but E6/E7 polarity direction is still ambiguous, E10 still has an independent false-positive path, and the main branches' over-reliance on E8/E9 is unresolved. Together with the structural coverage gap between prompt-only observability and the class definition, this cannot be released."
- `ATI-C0006`: "The class definition, chain coverage and the outbound-as-terminal-gate design basically hold, but the two core problems from the previous round — the E5 polarity conflict and the E7 type conflict — were not actually fixed, so this round cannot pass either."
- `ATI-C0014`: "Element content and coverage are reasonably complete, and the E6/E5 type problems are fixed; but per-event-cluster exclusion has not entered the formal detection expression, and E3's dependency is still not formalised, so this round cannot pass."
- `ATI-C0131`: "This round has a reasonably complete basis for the main body coverage and detection branches, but the E1/E6 polarity conflict and the non-executable `supporting_logic` raised in the previous round have not been fixed at the structural level, so it still cannot be released."

The recurring phrase is "not actually fixed". A substantial share of the tail is not classes whose defects resist solution but classes whose defects were re-reported without being repaired — the drafter's revision addressed something adjacent.

## 7. The two counts, and why they are not collapsed

| Count | Value | What it measures |
|---|---:|---|
| Reviewer-approved | 134 | Cleared the reviewer's bar over five rounds |
| Admitted to the taxonomy | 163 | Pass five structural checks and four admission criteria |

All 163 final documents pass the structural validator regardless of reviewer verdict. The 29 classes admitted without reviewer approval satisfy:

| Admission criterion | Result |
|---|---|
| Observability — a valid OAS exists with at least one element and a well-formed detection expression | 163/163 |
| Mutual exclusivity — flagged pairs inspected | 162 flagged for adjudication, 1 clean; all admitted with overlaps recorded |
| Empirical support — at least one documented instance reference | 163/163 |
| Differentiation — an argued relation to ATD and ATR | 163/163 |

The two counts are reported separately because collapsing them would claim 163 reviewer approvals, which is false. The 29 are in the taxonomy on structural grounds and their reviewer status is a known, stated limitation.

The quality consequence is measurable: the 29 non-approved classes contribute 203 of the 951 discriminating elements (21.3%) and 170 of the 807 compiled conditions (21.1%). A fifth of the OAS content comes from documents the reviewer never passed.

## 8. Structural validation

A 15-check mechanical validator ran before every submission, with 28 self-test cases, all passing. The checks that caught the most defects:

| Check | What it catches |
|---|---|
| Boolean expression syntax | Malformed expressions: unbalanced parentheses, unknown operators, bad element references |
| Dead elements | Elements declared but referenced by no expression |
| Top-level field set | Extra fields beyond the twelve the schema allows |
| `logic_note` element references | Prose citing element IDs that do not exist or that no expression uses |
| Observation-point coverage | Elements not covering every point in the class's observation key |
| `supporting_logic` disjointness | A `supporting_logic` identical to the `detection_logic` element set, which would be redundant |
| Polarity direction | An element marked `benign_absence` used without negation, or vice versa |

The validator could not catch the dominant defect — an explanation that is internally consistent and structurally valid but describes a different detection logic than the expression implements. That is the limit of mechanical checking against this schema, and it is why `dim4_logic_note` stayed the worst-scoring dimension while the validator reported clean.

The distribution of document versions produced per class reflects the same story: 16 classes reached their final form in one version, 72 in two, 26 in three, and 12 in four; the 29 never-approved classes produced four versions (14 of them) or five (15 of them) without reaching a final form.

## 9. Behaviour of the two roles

The original analysis recorded stable, reproducible failure modes on both sides. Two are worth carrying here because they bear on how the 134 should be interpreted.

**The reviewer accepted documents it also faulted.** In round 2, two classes were marked `approve` while their own `dim4_logic_note` verdict was `fail` in the same response. The reviewer is internally inconsistent on a small but non-zero share of cases, which means `approve` is not equivalent to "no defects found".

**The reviewer misread the schema's own semantics.** It repeatedly read the class's observation-point set as a conjunction ("all these points must be observed on one event") rather than as a coverage set, and repeatedly asked for legitimate `benign_absence` elements to be flipped to `malicious_indicator`. In both cases the drafter sometimes complied, introducing a defect the reviewer had not intended.

**The drafter reverted fixes.** The clearest instance: in round 4 the reviewer correctly identified a polarity error, it was corrected, and in round 5 the drafter reverted the correction while revising something else. The reviewer identified it again. That cycle is why some classes show a defect reported in consecutive rounds with no intervening resolution.

These are recorded as limitations of the process, not repaired within it. No human gate was applied: the reviewer's model verdict is the only review that happened. During the review loop the `review_status` field read `pending` on every class; once the loop closed it was written to `approved` in one pass, and that value records that the review loop finished, not that a person approved the output.

## 10. How to reproduce

No model access is needed to verify any number here; all of it follows deterministically from the per-class trajectories and the per-round reviewer records. Those two tables are not shipped, so the recomputation requires records of your own, of the same shape. `scripts/s8_multi_round.py` takes a manifest and a round-record file and prints every count in this document.

With a manifest of that shape:

1. For each class, its `review_trajectory` gives the verdict per reviewed round.
2. Per-round counts: for each round index, count classes whose trajectory has an entry at that round (classes reviewed), of which `approve` (approved) and `reject` (returned).
3. Cumulative: count classes whose `approve_round` is ≤ the round index.
4. Trajectory shapes: collapse each class's per-round verdict list to a shape string and tally.
5. Per-dimension failure rates: read the round-record file, count records where the dimension's `pass` is false, over records that round.
6. Issue counts: sum the length of each record's `issues` array per round.

## 11. What this experiment measures and does not

It measures the convergence of one specific generate–review pipeline on one specific task, not the difficulty of OAS authoring in general. A different reviewer, a different prompt, or a human reviewer would produce different numbers, and the paper's limitations section says so. The 82.2% is a reviewer approval rate and always was.

What the experiment does establish is the ceiling: with role separation fixed, review strictness roughly constant, and 471 review-instances spent, 29 classes did not clear, and the marginal yield of each additional round decayed from 72 to 8. That is the empirically supported claim — further rounds of the same process would not have finished the job, so the choice was between stopping and redesigning the pipeline, not between stopping and continuing.
