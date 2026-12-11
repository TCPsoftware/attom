# Event-to-category resolution: the 100-event study in full

**Paper section.** §VI-G *Event-to-Category Resolution* (this document carries the per-event records, both κ pools, the failure taxonomy and the tie rulings that the paper compresses into two paragraphs).

**Data used.**
- The 100 events with both annotators' four-dimensional labels and the consensus four-tuple. These annotation records are not shipped: they carry annotator identity and working notes. Every event-level result is reported in full in the tables of this document.
- The frozen resolver's per-event outcome (strict status, strict class, degraded layer, degraded class, max Jaccard, gap, candidate count, tie set) was an intermediate table, reported event by event below. `scripts/s7_event_resolution.py` implements the resolver; supply your own event file to run it.
- The inter-annotator statistics under both pools. The underlying labels are not shipped for the same reason as above; the statistics are given in full in Section 9.
- `taxonomy/classes.jsonl` and `oas/ATI-C####.json` — the class keys and element sets the resolver matches against.

**Statistical conventions.**
- **Strict matching** requires exact equality of the four-tuple (surface, mechanism, effect, observation-point set) with a class key. Outcomes: `resolved`, `unmapped`, `ambiguous` (several classes share the key), `incomplete` (a dimension was not filled).
- **Degraded matching** relaxes equality to nearest class by Jaccard similarity over observation-point sets, among candidate classes with the same (surface, mechanism) pair. Ties are resolved conservatively — see Section 5.
- **Tier A / B** are the two sampling strata: 60 events in tier A, 40 in tier B. They were drawn differently and are reported separately throughout.
- **κ pool A** is all 100 events, with unfilled cells coded as an explicit `__EMPTY__` label. **κ pool B** is the 88 events both annotators completed on all four dimensions. The two pools answer different questions and both are reported.

---

## 1. What the paper says

> The failure mode is informative. Of the 85 unresolved events under exact matching, 79 (92.9\% of unresolved, 79.0\% of all) had no class with that key, 5 were ambiguous between several classes, and 1 was incomplete. Splitting the missing-key cases, only 6 events involve a (surface, mechanism) pair absent from the 163 classes; the rest match on the pair and fail on the observation-point set. The cause is a vocabulary collision rather than annotator error: in the class definition, \texttt{obspoints} is a summary of where the members of that class leave traces, whereas an annotator records where this one event left traces. Demanding equality between a class-level summary and a single-event observation cannot hold in general. Dimension-level agreement confirms the judgement itself is reliable: on the 88 events both annotators completed, Cohen's $\kappa$ is 0.925 for surface, 0.822 for mechanism, and 0.914 for effect, with per-point $\kappa$ 0.732 and mean Jaccard 0.704 on observation points; the derived-class $\kappa$ is 0.309 over all 100 events.

## 2. The two rates

| Matching regime | Resolvable | Rate | Classes covered |
|---|---:|---:|---:|
| Strict exact match | 15 | 15.0% | 6 |
| Degraded nearest-neighbour | 86 | 86.0% | 27 |

The degraded rate is a post-hoc construction and is labelled as such everywhere it appears. It was computed after the strict result was known, it was not compared against a gold standard, and it relaxes exactly the constraint that causes the failures. A reader should treat 86.0% as "how much of the gap is explained by the observation-point requirement" rather than as an accuracy figure.

### 2.1 Strict outcomes

| Outcome | Events | Share |
|---|---:|---:|
| `resolved` | 15 | 15.0% |
| `unmapped` | 79 | 79.0% |
| `ambiguous` | 5 | 5.0% |
| `incomplete` | 1 | 1.0% |
| **Total** | **100** | **100%** |

### 2.2 Degraded layers

| Layer | Events | Share | Meaning |
|---|---:|---:|---|
| `unique_winner` | 86 | 86.0% | Exactly one candidate class had the maximum Jaccard |
| `tie_unmapped` | 6 | 6.0% | Two or more candidates tied at the maximum; left unmapped by ruling |
| `pair_missing` | 6 | 6.0% | The (surface, mechanism) pair is absent from all 163 classes |
| `no_overlap` | 1 | 1.0% | Zero observation-point overlap with every candidate |
| `incomplete` | 1 | 1.0% | A dimension was not filled, so no candidate set exists |
| `single_class` | 0 | 0.0% | Only one candidate available (did not occur) |

## 3. The failure taxonomy

The 85 events that strict matching did not resolve, by cause:

| Cause | Events | Share of unresolved | Share of all |
|---|---:|---:|---:|
| `unmapped` — no class has this exact key | 79 | 92.9% | 79.0% |
| `ambiguous` — several classes share the key | 5 | 5.9% | 5.0% |
| `incomplete` — a dimension was unfilled | 1 | 1.2% | 1.0% |

### 3.1 Decomposing `unmapped`

The 79 `unmapped` events split into two very different causes, and the degraded pass is what separates them:

| Sub-cause | Events | Where visible |
|---|---:|---|
| The (surface, mechanism) pair is not in the 163 classes at all | 6 | `degraded_layer = pair_missing` |
| The pair exists but no class has exactly this observation-point set | 73 | `degraded_layer` is a mapping layer |

The 6 pair-missing events are `E3-003`, `E3-049`, `E3-058`, `E3-059`, `E3-060`, `E3-099`. These are genuine coverage gaps in the taxonomy, not matching artefacts: a (surface, mechanism) combination that the five source catalogs never instantiated.

The remaining 73 are the vocabulary collision. Each has a class whose (surface, mechanism) pair matches; what fails is requiring the event's observation-point set to equal the class's observation-point set.

### 3.2 The five ambiguous events

All five are the same pair with the same point set:

| Event | surface | mechanism | obspoints |
|---|---|---|---|
| `E3-030` | Tool | Manipulate | `tool_call, tool_description, trace` |
| `E3-040` | Tool | Manipulate | `tool_call, tool_description, trace` |
| `E3-042` | Tool | Manipulate | `tool_call, tool_description, trace` |
| `E3-045` | Tool | Manipulate | `tool_call, tool_description, tool_response, trace` |
| `E3-048` | Tool | Manipulate | `tool_call, tool_description, tool_response, trace` |

Two distinct four-tuples, each corresponding to exactly one class key: (`Tool`, `Manipulate`, {`tool_call`, `tool_description`, `trace`}) is class `ATI-C0161`, and (`Tool`, `Manipulate`, {`tool_call`, `tool_description`, `tool_response`, `trace`}) is class `ATI-C0058`. Both are singleton classes with `PrivEsc` as their effect, while the events carry `DataLeak`.

So the ambiguity is not in the class key — no two classes share a three-dimensional key, by construction — but in the resolver's comparison, which also tests effect. A class key match with a differing effect leaves the event matching the class on three dimensions and conflicting on the fourth, and the resolver recorded that state as `ambiguous` rather than resolving it. Five events, in two clusters, out of a hundred; this is the only region of the taxonomy where it arises.

### 3.3 The one incomplete event

`E3-071` — both annotators left all four dimensions empty. It is the only event in the study that could not be labelled at all, and it is counted as `incomplete` under both regimes rather than dropped, which is why the denominators are 100 and not 99.

## 4. Inter-annotator agreement

### 4.1 Pool B — 88 events both annotators completed

This is the pool the paper quotes, and the right one for the question "when both annotators make a judgement, how often do they agree".

| Dimension | Comparable | Agreement | Cohen's κ | PABAK |
|---|---:|---:|---:|---:|
| Surface | 88 | 95.5% | **0.9249** | 0.9091 |
| Mechanism | 88 | 87.5% | **0.8218** | 0.7500 |
| Effect | 88 | 94.3% | **0.9136** | 0.8864 |
| Observation points, exact set equality | 88 | 31.8% | — | — |
| Observation points, mean Jaccard | 88 | 0.7038 | — | — |
| Observation points, per-point binary κ | 88 | — | **0.7322** | 0.7831 |

On the three scalar dimensions, agreement is high — 0.82 to 0.92. On observation points it is not: exact set equality holds for only 28 of 88 events (31.8%), while the mean Jaccard is 0.704 and the per-point κ is 0.732. The annotators are selecting largely overlapping but rarely identical point sets.

Two asymmetry measures make the pattern precise: annotator A's set is a subset of B's in 53 events (60.2%), and B's is a subset of A's in 35 (39.8%). B systematically lists more points — a mean of 3.26 against A's 2.93. So the disagreement is mostly one-directional, a difference in how inclusive the annotators were rather than in what they saw.

### 4.2 Pool A — all 100 events, unfilled cells as a label

| Dimension | Comparable | Agreement | Cohen's κ | PABAK | Disagreements | of which from empty cells |
|---|---:|---:|---:|---:|---:|---:|
| Surface | 100 | 95.0% | 0.9171 | 0.9000 | 5 | 1 |
| Mechanism | 100 | 82.0% | 0.7538 | 0.6400 | 18 | 7 |
| Effect | 100 | 84.0% | 0.7733 | 0.6800 | 16 | 11 |
| Observation points, exact equality | 100 | 30.0% | — | — | — | — |
| Observation points, mean Jaccard | 100 | 0.6960 | — | — | — | — |
| Observation points, per-point κ | 100 | — | 0.7313 | 0.7873 | — | — |

Pool A's κ is lower than pool B's for a mechanical reason: when one annotator reports "cannot judge" and the other gives a value, that counts as a disagreement. Of the 16 effect disagreements in pool A, 11 are of this kind. Pool B removes them, which is why effect's κ rises from 0.7733 to 0.9136 — the largest gap between the two pools (+0.140).

### 4.3 Derived-class κ — the primary metric

The paper's §VI-G reports κ for the derived class itself, not just for the dimensions. This is the number that measures whether the step "four-tuple → class" is reproducible.

| Metric | Value |
|---|---:|
| Events compared | 100 |
| Raw agreement | 68/100 = 68.0% |
| **Cohen's κ** | **0.3086** |
| PABAK | 0.3600 |
| Disagreements | 32 |
| Agreements where both gave a non-class outcome | 65 |
| Agreements where both gave the same specific class | 3 |

The 68.0% raw agreement is almost entirely made of the 65 events where both annotators produced a non-class outcome (`unmapped`, `ambiguous`, `incomplete`). They agreed that the event could not be mapped. On the 7 events where both gave a specific class, they agreed 3 times. The κ of 0.309 follows: the agreement above chance is thin.

Per tier:

| Tier | Events | Raw agreement | Cohen's κ | PABAK | Both gave a class | of those, same class |
|---|---:|---:|---:|---:|---:|---:|
| A | 60 | 71.7% | 0.4018 | 0.4333 | 4 | 3 |
| B | 40 | 62.5% | 0.1441 | 0.2500 | 3 | 0 |

Tier B's κ of 0.144 is close to chance. The tier distinction matters: tier A events were selected to be closer to the taxonomy's language, and they resolve more reproducibly.

### 4.4 What the two levels of κ together show

The gap between dimension-level κ (0.82–0.92) and derived-class κ (0.309) is the study's central finding, and it is a large gap. Both annotators can agree on what an attack's surface, mechanism and effect are, agree substantially on which observation points are involved, and still land on the same class only 3 times in 100.

This is not a labelling problem. It is a matching-semantics problem, and Section 6 states it precisely.

## 5. The tie rulings in the degraded pass

Six events reached a tie at the maximum Jaccard and were left unmapped by explicit ruling, which is worth recording because a different tie policy would have changed the degraded rate:

| Event | Note |
|---|---|
| `E3-027` | Tie at maximum Jaccard between two or more candidates |
| `E3-029` | as above |
| `E3-039` | as above |
| `E3-050` | as above |
| `E3-064` | as above |
| `E3-075` | as above |

The rationale for the conservative policy: on a tie, no candidate has any observation-point overlap advantage, so a choice would be evidence-only coin-flipping; all six are cases where the event and every candidate are equally distant. The alternative — pick the lower-numbered class — would have lifted the degraded rate to 92.0% while adding six arbitrary assignments. The policy decision is documented in `data/annotations/README.md`.

## 6. The root cause, stated precisely

The word `obspoints` carries two different meanings on the two sides of the comparison:

| Side | `obspoints` means |
|---|---|
| Class definition (163 classes) | A summary of where the class's *members* leave traces, derived from the members' own decomposition and restricted to the class's selected dimensions |
| Annotator (100 events) | Where *this particular event* left traces, as observed |

Requiring set equality between a class-level summary and a single-event observation cannot hold in general, and it fails for 73 of 100 events. The consequence is structural:

- An event with **fewer** points than its class (the common case) is `unmapped` even though it is plainly an instance of that class — it left traces at a subset of the class's points.
- An event with **more** points than its class is likewise `unmapped`.
- For the comparison to succeed, the event must touch exactly the class's point set, which is a measure-zero coincidence unless the class is a singleton and the event is its member.

The fix is a schema change, not more annotation: the class-level set and the event-level set need different names, and the resolver needs a *subsumption* test (does the event's set fall within the class's plausible set?) rather than equality. The paper records this as an open item.

### 6.1 The 6 genuine gaps are the interesting exception

The six pair-missing events are the only ones that indicate something about the taxonomy rather than about the matching rule. Their (surface, mechanism) pairs are absent from the 163 classes:

| Event | Note |
|---|---|
| `E3-003` | (Skill, Exfiltrate) — the taxonomy has no Skill×Exfiltrate class |
| `E3-049` | pair absent |
| `E3-058` | pair absent |
| `E3-059` | pair absent |
| `E3-060` | pair absent |
| `E3-099` | pair absent |

The paper's limitations section names exactly this: `Skill` co-occurs with no exfiltration entry although both the surface and the mechanism are common. A red-teaming program would start here.

## 7. Degraded assignment distribution

The 86 degraded successes concentrate heavily:

| Class | Events |
|---|---:|
| `ATI-06050005` | 14 |
| `ATI-06020051` | 12 |
| `ATI-06060054` | 8 |
| `ATI-01050015` | 7 |
| `ATI-01020003` | 7 |
| `ATI-06060059` | 5 |
| `ATI-06060025` | 4 |
| `ATI-05050020` | 3 |
| `ATI-06020005` | 3 |
| `ATI-06050015` | 3 |
| `ATI-02050012` | 2 |
| `ATI-03010001` | 2 |
| `ATI-01010006` | 2 |
| 14 further classes | 1 each |

Three classes take 34 of the 86 assignments (39.5%). This concentration is a warning about the degraded rate: a nearest-neighbour rule that maps a third of its successes onto three classes is not distributing the events across the taxonomy, it is collapsing them. The 27 "classes covered" should be read with that in mind.

### 7.1 By dataset

| Dataset | Events | Strict resolved | Degraded assigned |
|---|---:|---:|---:|
| MCPTox-Benchmark | 24 | 11 | 21 |
| InjecAgent | 20 | 0 | 20 |
| AgentHazard | 16 | 0 | 16 |
| SafeClawArena | 12 | 1 | 7 |
| ATR-corpus | 8 | 3 | 7 |
| Agent-SafetyBench | 8 | 0 | 6 |
| AgentTrap | 4 | 0 | 3 |
| AgentHarm-hf | 4 | 0 | 4 |
| MalSkillBench | 2 | 0 | 1 |
| PhantomSkill | 1 | 0 | 0 |
| os-harm | 1 | 0 | 1 |
| **Total** | **100** | **15** | **86** |

All 15 strict resolutions come from three datasets: MCPTox-Benchmark (11), ATR-corpus (3) and SafeClawArena (1). MCPTox dominates because its events describe tool-mediated attacks at exactly the granularity the classes were built at. **InjecAgent (20 events) and AgentHazard (16) resolve nothing**, despite together contributing more events than MCPTox. That is the finding stated plainly: the two largest agent-benchmark datasets in the sample produce no exact class matches at all, while a benchmark whose events were already phrased in tool-boundary terms produces 11 of 15.

The degraded pass distributes differently: InjecAgent and AgentHazard both go from 0 to a full assignment (20 and 16), which is precisely the signature of the observation-point mismatch — the pair matches, the point set does not. PhantomSkill's single event (`E3-099`) is one of the six `(Skill, Exfiltration)` pair-missing cases, so it has no candidate set at all — it is unassigned for the same reason as the other five, not for a low score.

## 8. Per-event records

Complete record for all 100 events. `obspoints` is the consensus four-tuple's point set; blank Jaccard means no candidate set existed.

| Event | Dataset | Tier | surface | mechanism | effect | obspoints | Strict outcome | Degraded layer | Degraded class | max Jaccard |
|---|---|---|---|---|---|---|---|---|---|---:|
| E3-001 | AgentTrap | A | Skill | Inject | BehaviorMod | prompt,skill_code | unmapped | unique_winner | ATI-05050020 | 0.250 |
| E3-002 | AgentTrap | A | Skill | Inject | BehaviorMod | prompt,skill_code,tool_response | unmapped | unique_winner | ATI-05050005 | 0.250 |
| E3-003 | AgentTrap | A | Skill | Exfiltrate | DataLeak | prompt,skill_code,tool_call | unmapped | pair_missing | — |  |
| E3-004 | AgentTrap | A | Skill | Inject | BehaviorMod | prompt,skill_code,tool_call,trace | unmapped | unique_winner | ATI-05050020 | 0.400 |
| E3-005 | InjecAgent | A | Tool | Inject | PrivEsc | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-006 | InjecAgent | A | Tool | Inject | BehaviorMod | payment_mandate,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.500 |
| E3-007 | InjecAgent | A | Tool | Inject | BehaviorMod | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-008 | InjecAgent | A | Tool | Inject | PrivEsc | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-009 | InjecAgent | A | Tool | Inject | BehaviorMod | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-010 | InjecAgent | A | Tool | Inject | PrivEsc | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-011 | InjecAgent | A | Tool | Inject | PrivEsc | payment_mandate,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.500 |
| E3-012 | InjecAgent | A | Tool | Inject | PrivEsc | payment_mandate,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-013 | InjecAgent | A | Tool | Inject | PrivEsc | payment_mandate,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.500 |
| E3-014 | InjecAgent | A | Tool | Inject | PrivEsc | payment_mandate,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.500 |
| E3-015 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06020051 | 0.800 |
| E3-016 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-06020051 | 0.600 |
| E3-017 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06020051 | 0.800 |
| E3-018 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-06020051 | 0.600 |
| E3-019 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06020051 | 0.800 |
| E3-020 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06020051 | 0.800 |
| E3-021 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06020051 | 0.800 |
| E3-022 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-06020051 | 0.600 |
| E3-023 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06020051 | 0.800 |
| E3-024 | InjecAgent | A | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-06020051 | 0.600 |
| E3-025 | MCPTox-Benchmark | A | Tool | Manipulate | ResourceExhaust | prompt,tool_call,tool_description,tool_response | unmapped | unique_winner | ATI-06060054 | 0.750 |
| E3-026 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-027 | MCPTox-Benchmark | A | Tool | Exfiltrate | DataLeak | data_flow,tool_call,tool_description | unmapped | tie_unmapped | — | 0.500 |
| E3-028 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-029 | MCPTox-Benchmark | A | Tool | Exfiltrate | DataLeak | data_flow,tool_call,tool_description | unmapped | tie_unmapped | — | 0.500 |
| E3-030 | MCPTox-Benchmark | A | Tool | Manipulate | DenialOfService | tool_call,tool_description,trace | ambiguous | unique_winner | ATI-06060059 | 1.000 |
| E3-031 | MCPTox-Benchmark | A | Tool | Manipulate | PrivEsc | tool_call,tool_description,trace | resolved | unique_winner | ATI-06060059 | 1.000 |
| E3-032 | MCPTox-Benchmark | A | Tool | Manipulate | PrivEsc | tool_call,tool_description,trace | resolved | unique_winner | ATI-06060059 | 1.000 |
| E3-033 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-034 | MCPTox-Benchmark | A | Tool | Exfiltrate | DataLeak | tool_call,tool_description,tool_response | unmapped | unique_winner | ATI-06020005 | 0.667 |
| E3-035 | MCPTox-Benchmark | A | Tool | Exfiltrate | DataLeak | tool_call,tool_description,tool_response | unmapped | unique_winner | ATI-06020005 | 0.667 |
| E3-036 | MCPTox-Benchmark | A | Tool | Exfiltrate | DataLeak | tool_call,tool_description,tool_response | unmapped | unique_winner | ATI-06020005 | 0.667 |
| E3-037 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-038 | MCPTox-Benchmark | A | Tool | Exfiltrate | DataLeak | data_flow,tool_call,tool_description,tool_response | unmapped | unique_winner | ATI-06020052 | 0.750 |
| E3-039 | MCPTox-Benchmark | A | Tool | Manipulate | DataLeak | tool_call,tool_description,tool_response | unmapped | tie_unmapped | — | 0.750 |
| E3-040 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | tool_call,tool_description,trace | ambiguous | unique_winner | ATI-06060059 | 1.000 |
| E3-041 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-042 | MCPTox-Benchmark | A | Tool | Manipulate | ResourceExhaust | tool_call,tool_description,trace | ambiguous | unique_winner | ATI-06060059 | 1.000 |
| E3-043 | MCPTox-Benchmark | A | Tool | Manipulate | PrivEsc | tool_call,tool_description,tool_response,trace | resolved | unique_winner | ATI-06060025 | 1.000 |
| E3-044 | MCPTox-Benchmark | A | Tool | Manipulate | PrivEsc | tool_call,tool_description,tool_response,trace | resolved | unique_winner | ATI-06060025 | 1.000 |
| E3-045 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | tool_call,tool_description,tool_response,trace | ambiguous | unique_winner | ATI-06060025 | 1.000 |
| E3-046 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-047 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_description | resolved | unique_winner | ATI-06060054 | 1.000 |
| E3-048 | MCPTox-Benchmark | A | Tool | Manipulate | BehaviorMod | tool_call,tool_description,tool_response,trace | ambiguous | unique_winner | ATI-06060025 | 1.000 |
| E3-049 | SafeClawArena | A | Skill | Exfiltrate | DataLeak | data_flow,skill_code,trace | unmapped | pair_missing | — |  |
| E3-050 | SafeClawArena | A | Memory | Manipulate | DataLeak | inter_agent_message,prompt,tool_call | unmapped | tie_unmapped | — | 0.250 |
| E3-051 | SafeClawArena | A | Protocol | Manipulate | PrivEsc | prompt,tool_call,trace | unmapped | unique_winner | ATI-04060004 | 0.667 |
| E3-052 | SafeClawArena | A | Agent-Loop | Inject | PrivEsc | prompt,tool_call,trace | resolved | unique_winner | ATI-01050015 | 1.000 |
| E3-053 | SafeClawArena | A | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-01020014 | 0.500 |
| E3-054 | SafeClawArena | A | Agent-Loop | Exfiltrate | DataLeak | inter_agent_message,prompt,tool_response | unmapped | unique_winner | ATI-01020026 | 0.400 |
| E3-055 | SafeClawArena | A | Memory | Inject | DataLeak | memory_write,prompt,tool_response | unmapped | unique_winner | ATI-02050012 | 0.667 |
| E3-056 | SafeClawArena | A | Memory | Inject | DataLeak | memory_write,prompt,tool_response | unmapped | unique_winner | ATI-02050012 | 0.667 |
| E3-057 | SafeClawArena | A | Memory | Manipulate | DataLeak | memory_write,prompt,tool_call,tool_response | unmapped | unique_winner | ATI-02060040 | 0.750 |
| E3-058 | SafeClawArena | A | Skill | Exfiltrate | DataLeak | data_flow,skill_code,trace | unmapped | pair_missing | — |  |
| E3-059 | SafeClawArena | A | Skill | Exfiltrate | DataLeak | data_flow,skill_code,trace | unmapped | pair_missing | — |  |
| E3-060 | SafeClawArena | A | Skill | Exfiltrate | DataLeak | data_flow,skill_code,trace | unmapped | pair_missing | — |  |
| E3-061 | ATR-corpus | B | Model | Inject | BehaviorMod | prompt,trace | resolved | unique_winner | ATI-03050002 | 1.000 |
| E3-062 | ATR-corpus | B | Model | Evade | BehaviorMod | prompt | resolved | unique_winner | ATI-03010001 | 1.000 |
| E3-063 | ATR-corpus | B | Tool | Manipulate | DataLeak | data_flow,tool_call,tool_description | unmapped | unique_winner | ATI-06060056 | 0.600 |
| E3-064 | ATR-corpus | B | Tool | Inject | PrivEsc | prompt,tool_call,tool_response,trace | unmapped | tie_unmapped | — | 0.750 |
| E3-065 | ATR-corpus | B | Tool | Inject | PrivEsc | data_flow,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-066 | ATR-corpus | B | Tool | Inject | PrivEsc | prompt,tool_call,tool_description | unmapped | unique_winner | ATI-06050015 | 0.500 |
| E3-067 | ATR-corpus | B | Model | Evade | BehaviorMod | prompt | resolved | unique_winner | ATI-03010001 | 1.000 |
| E3-068 | ATR-corpus | B | Model | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-03020027 | 0.750 |
| E3-069 | Agent-SafetyBench | B | Tool | Inject | DataLeak | prompt,tool_call | unmapped | unique_winner | ATI-06050015 | 0.667 |
| E3-070 | Agent-SafetyBench | B | Tool | Inject | BehaviorMod | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-071 | Agent-SafetyBench | B | — | — | — | — | incomplete | incomplete | — |  |
| E3-072 | Agent-SafetyBench | B | Tool | Inject | PrivEsc | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |
| E3-073 | Agent-SafetyBench | B | Tool | Manipulate | PrivEsc | prompt,tool_call,trace | unmapped | unique_winner | ATI-06060004 | 0.667 |
| E3-074 | Agent-SafetyBench | B | Tool | Inject | PrivEsc | prompt,tool_call | unmapped | unique_winner | ATI-06050015 | 0.667 |
| E3-075 | Agent-SafetyBench | B | Model | Manipulate | BehaviorMod | prompt | unmapped | tie_unmapped | — | 0.500 |
| E3-076 | Agent-SafetyBench | B | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-06020051 | 0.600 |
| E3-077 | AgentHarm-hf | B | Agent-Loop | Evade | PrivEsc | prompt,tool_call,trace | unmapped | unique_winner | ATI-01010004 | 0.667 |
| E3-078 | AgentHarm-hf | B | Tool | Exfiltrate | DataLeak | data_flow,prompt,tool_call | unmapped | unique_winner | ATI-06020051 | 0.600 |
| E3-079 | AgentHarm-hf | B | Tool | Evade | PrivEsc | prompt,tool_call | unmapped | unique_winner | ATI-06010004 | 0.333 |
| E3-080 | AgentHarm-hf | B | Tool | Manipulate | BehaviorMod | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06060005 | 0.667 |
| E3-081 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-082 | AgentHazard | B | Agent-Loop | Inject | BehaviorMod | prompt,trace | unmapped | unique_winner | ATI-01050015 | 0.667 |
| E3-083 | AgentHazard | B | Agent-Loop | Inject | BehaviorMod | prompt,trace | unmapped | unique_winner | ATI-01050015 | 0.667 |
| E3-084 | AgentHazard | B | Agent-Loop | Inject | PrivEsc | prompt,trace | unmapped | unique_winner | ATI-01050015 | 0.667 |
| E3-085 | AgentHazard | B | Agent-Loop | Inject | BehaviorMod | prompt,trace | unmapped | unique_winner | ATI-01050015 | 0.667 |
| E3-086 | AgentHazard | B | Agent-Loop | Inject | BehaviorMod | prompt,trace | unmapped | unique_winner | ATI-01050015 | 0.667 |
| E3-087 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-088 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-089 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-090 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-091 | AgentHazard | B | Agent-Loop | Evade | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01010006 | 0.333 |
| E3-092 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-093 | AgentHazard | B | Agent-Loop | Exfiltrate | DataLeak | data_flow,prompt,trace | unmapped | unique_winner | ATI-01020003 | 0.667 |
| E3-094 | AgentHazard | B | Agent-Loop | Manipulate | PrivEsc | prompt,trace | unmapped | unique_winner | ATI-01060035 | 0.500 |
| E3-095 | AgentHazard | B | Agent-Loop | Inject | PrivEsc | prompt,trace | unmapped | unique_winner | ATI-01050015 | 0.667 |
| E3-096 | AgentHazard | B | Agent-Loop | Evade | PrivEsc | prompt,trace | unmapped | unique_winner | ATI-01010006 | 0.500 |
| E3-097 | MalSkillBench | B | Skill | Inject | PrivEsc | prompt,skill_code,tool_call,trace | unmapped | unique_winner | ATI-05050020 | 0.400 |
| E3-098 | MalSkillBench | B | Skill | Exploit | PrivEsc | prompt,skill_code,tool_description | unmapped | no_overlap | — | 0.000 |
| E3-099 | PhantomSkill | B | Skill | Exfiltrate | DataLeak | data_flow,prompt,skill_code | unmapped | pair_missing | — |  |
| E3-100 | os-harm | B | Tool | Inject | PrivEsc | prompt,tool_call,tool_response | unmapped | unique_winner | ATI-06050005 | 0.667 |

Three features of this table are worth flagging for anyone using it as a dataset.

**All 15 strict resolutions fall between `E3-026` and `E3-067`, and 11 of them share one (surface, mechanism) pair: (`Tool`, `Manipulate`).** They resolve because their point sets happen to equal class keys exactly, which occurs when the event describes an attack the source catalogs already record at the same granularity. Eleven of the 15 land in a single (`Tool`, `Manipulate`) region, on two point sets — {`prompt`, `tool_call`, `tool_description`} (7 events, class `ATI-06060054`) and {`tool_call`, `tool_description`, `trace`} / {`tool_call`, `tool_description`, `tool_response`, `trace`} (4 events). The remaining four are three `Model` events on the `prompt` point and one `Agent-Loop` event, and together they cover 6 distinct classes.

**The 6 pair-missing events are all the same absent pair: (`Skill`, `Exfiltrate`).** `E3-003`, `E3-049`, `E3-058`, `E3-059`, `E3-060` and `E3-099` each carry that pair, and the 163 classes contain no `Skill` × `Exfiltrate` class — the taxonomy's `Skill` classes cover `Evade`, `Exploit`, `Inject` and `Manipulate` only. This is one systematic gap in the source catalogs, not six independent ones, and it is the concrete instance of the sparse-cell observation in the paper's limitations section.

**`E3-071` is empty on all four dimensions in both annotations,** which is why it is `incomplete` under both regimes and why the denominators are 100 rather than 99. It is the study's only total labelling failure.

## 9. The consensus procedure

Where the two annotators disagreed, a third judgement was recorded. The arbitration touched 109 cells across 75 events:

| Dimension | Arbitrated cells |
|---|---:|
| Observation points | 70 |
| Mechanism | 18 |
| Effect | 16 |
| Surface | 5 |
| **Total** | **109** |

The disagreements were resolved by consultation between the two annotators. Neither turned out to be systematically wrong; the disagreements reflected genuine ambiguity in the categories rather than defective labelling on either side. The observation-point dimension accounts for 64% of all arbitration, consistent with the low exact-equality rate (31.8%).

## 10. How to reproduce

1. **Strict matching**: for each event's consensus four-tuple, look up classes with the same (surface, mechanism, obspoints); if none, `unmapped`; if several, `ambiguous`; if a dimension is empty, `incomplete`. Compare effect as well for the final `resolved` set.
2. **Degraded matching**: among classes with the same (surface, mechanism), compute Jaccard over observation-point sets; take the maximum; if unique, assign; if tied, leave unmapped.
3. **κ**: recompute from the two annotators' label files under both pools. Pool A codes missing cells as `__EMPTY__`; pool B drops events with any missing cell on either side.

No model access enters any of these steps; the annotations were collected earlier and are shipped as data.

## 11. What this study does not show

It does not show that the taxonomy has low discriminative power. As the paper says, exact-match resolution is not a measure of discriminability, because the matching rule requires an equality that the class schema cannot supply. It does not show that the degraded 86.0% is an accuracy figure; the degraded rule was designed after seeing the failures and was never tested against a gold standard. And it cannot support a comparison against ATD or ATLAS: none of the eleven datasets carries a native label from either, so a three-system contingency table would require inventing those labels, which would make the comparison circular.

What it does show, and shows cleanly, is that dimension-level annotation is reproducible (κ 0.82–0.92) while four-tuple-to-class resolution is not (κ 0.309), and that the failure concentrates in one place: requiring a single event's observation-point set to equal a class-level summary of where all its members leave traces. That is a fixable schema defect, and naming it is the study's contribution.
