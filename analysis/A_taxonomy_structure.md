# Taxonomy structure: class sizes, element counts, and observation-point coverage

**Paper section.** §VI-B *Taxonomy Structure* (this document carries the size and element distributions that the paper compresses to one sentence plus "released with the data").

**Data used.**
- `taxonomy/classes.jsonl` — the 163 classes: `size` (member count), `member_sources`, and the four-dimensional key `phi`.
- `data/decomposition.jsonl` — 356 entry-level records, used to attribute entries to sources.
- `oas/ATI-C####.json` — 163 OAS documents; the discriminating elements live in each document's `elements` array, one object per element with `observability_point`, `type` and `polarity`.

**Statistical conventions.**
- *Class size* is the number of source entries whose declared membership is that class. Size sums to 356 across the 163 classes, with no entry in two classes.
- *Discriminating element* counts every `elements` entry in an OAS, including duplicates at the same observation point and type. *Observation-point/type pair* counts distinct (point, type) combinations within a class. One class can hold several elements at the same pair; that is not a defect but the normal case for a class whose members each contribute a condition at a busy point.
- Class counts and element counts are over the 163 classes as released; nothing here is subsetted.
- Percentages use 163 as the denominator for class shares and 356 for entry shares, stated each time.

---

## 1. What the paper says

> The 356 entries partition into 163 classes with mean size 2.18 and maximum 13. The size distribution is skewed: 105 classes are singletons, 23 have two members, and the remaining 35 range from three to thirteen, so the 58 multi-member classes absorb 251 of the 356 entries (70.5\%) and 31 of them merge across source boundaries. Observation-point coverage totals 951 discriminative elements over the 163 classes, with 2 to 12 elements per class (mean 5.83). These collapse to 554 observation-point/type pairs, 1 to 6 per class (mean 3.40), drawn from 39 of the 55 combinations of the eleven observation points and the five element types (Fig.~\ref{fig:pt_heatmap}). In that figure a cell counts the discriminative elements placed at one observation point with one element type; the eleven points are not equally used, and \texttt{trace} with \texttt{behavior\_sequence} carries the bulk of the 951 elements. That 149 classes (91.4\%) hold more elements than distinct pairs means elements recur at the same point and type inside a class, which is expected when a class carries several conditions at a busy point.

## 2. Class size distribution

Complete distribution, all 163 classes:

| Members in class | Classes | Entries absorbed |
|---:|---:|---:|
| 1 | 105 | 105 |
| 2 | 23 | 46 |
| 3 | 7 | 21 |
| 4 | 8 | 32 |
| 5 | 5 | 25 |
| 6 | 5 | 30 |
| 7 | 3 | 21 |
| 8 | 0 | 0 |
| 9 | 1 | 9 |
| 10 | 2 | 20 |
| 11 | 2 | 22 |
| 12 | 1 | 12 |
| 13 | 1 | 13 |
| **Total** | **163** | **356** |

Mean 2.184, maximum 13, minimum 1. The distribution is not merely right-skewed but bimodal in effect: 105 of 163 classes (64.4%) are single entries, and at the other end six classes hold nine or more members each and account for 76 entries (21.3% of the corpus) in 3.7% of the classes. Size 8 is empty; the gap between 7 and 9 is a small-scale artefact of how the large clusters formed rather than a structural feature.

The 58 multi-member classes (sizes 2–13) hold 251 entries, 70.5% of the corpus, in 35.6% of the classes. The share of the taxonomy that is not a re-labeling of a single upstream entry is therefore about a third of the classes carrying about two thirds of the material.

### 2.1 How many sources each class draws on

| Sources contributing to a class | Classes |
|---:|---:|
| 1 | 132 |
| 2 | 22 |
| 3 | 7 |
| 4 | 2 |
| **Total** | **163** |

The 31 classes drawing on two or more sources (19.0%) hold 161 of the 356 entries. Only two classes draw on four sources — `ATI-C0005` and `ATI-C0007` — and seven draw on three: `ATI-C0001`, `ATI-C0002`, `ATI-C0003`, `ATI-C0008`, `ATI-C0009`, `ATI-C0016`, `ATI-C0035`. Cross-source merging is concentrated in the large classes, which is what one expects: a class becomes multi-source by absorbing members from several catalogs, and that is the same process that makes it large.

### 2.2 Source composition

A class counts once per source that supplies at least one of its members, so the "Classes" column sums past 163. "Shared" counts entries landing in a class drawing on two or more sources.

| Source | Entries | Classes holding ≥1 entry | Entries in a multi-source class | Share of the source's entries |
|---|---:|---:|---:|---:|
| MITRE ATLAS (2026.09) | 208 | 111 | 86 | 41.3% |
| ATD (0.1.0) | 81 | 49 | 23 | 28.4% |
| AVID | 40 | 23 | 31 | 77.5% |
| CWE | 17 | 13 | 15 | 88.2% |
| OWASP ASI | 10 | 9 | 6 | 60.0% |
| **Total** | **356** | **163** | **161** | — |

Catalog detail behind the entry counts:

| Source | Entries | How the source's entries break down |
|---|---:|---|
| MITRE ATLAS (2026.09) | 208 | parent techniques 120 plus child techniques 88; both levels enter the corpus, so 88 of the 208 entries are sub-techniques rather than techniques |
| ATD (0.1.0) | 81 | spread across nine tactics (`ATD-TA1` to `ATD-TA9`); 47 of the 81 bind to at least one ATR rule; all 81 carry a `detection_surface` field |
| AVID | 40 | — |
| CWE | 17 | — |
| OWASP ASI | 10 | — |

The two large sources behave differently from the three small ones. ATLAS supplies 58.4% of the entries but only 68.1% of the class appearances, and fewer than half its entries end up in a multi-source class; CWE and AVID, by contrast, have 88.2% and 77.5% of their entries absorbed into multi-source classes. This is the expected shape if the small sources describe mechanisms at a coarser or differently framed granularity: a CWE entry names a defect class in code that several agent-level techniques instantiate, so it lands inside an existing class rather than founding one.

### 2.3 Entry-level dimension distributions

For readers who want the marginal distributions behind the partition, over all 356 entries:

| Dimension | Distribution |
|---|---|
| `surface` | Model 164, Tool 85, Protocol 39, Agent-Loop 32, Memory 20, Skill 16 |
| `mechanism` | Exploit 89, Inject 70, Exfiltrate 67, Manipulate 65, Evade 58, Exhaust 7 |
| `effect` | BehaviorMod 137, PrivEsc 114, DataLeak 95, ResourceExhaust 6, DenialOfService 4 |
| `obspoints` (per point, entries using it) | trace 246, data_flow 148, prompt 137, tool_call 111, tool_response 66, memory_write 25, skill_code 15, inter_agent_message 14, tool_description 13, payment_mandate 4, screen_state 4 |

An entry carries between 1 and 6 observation points; the distribution is 1 point for 64 entries, 2 for 194, 3 for 67, 4 for 26, 5 for 4 and 6 for 1. The sources use 59 distinct observation-point sets across the 356 entries. The same 59 sets, incidentally, are the number of distinct (surface, mechanism, effect) cells occupied out of the 10,620 the vocabulary admits — the sparsity that the paper's limitations section discusses.

### 2.4 How these entry-level values were produced

Every value in section 2.3 is a five-model judgement or a deterministic parse of one. The procedure and its agreement statistics belong with the distributions, because a reader who wants to know how firm a marginal is needs both.

Each entry was decomposed independently by five LLMs under one prompt template with no visibility between them — 1,780 calls, all of which returned a parseable verdict. `surface`, `mechanism` and `effect` were merged by per-dimension majority vote (strictly more than half of the valid votes); observation points were merged point by point, each of the eleven points voted independently and included when a majority included it, rather than voting on a whole set at once. An entry whose votes reached no majority on any dimension went to human adjudication against the original source text.

Observation points are the one dimension that is not voted everywhere. A source that publishes a structured detection field was parsed deterministically instead: ATD is the only one that does, through `detection_surface`, so its 81 entries had their points read off that field and mapped to the observation-point vocabulary by a fixed table. The other 275 entries had their points judged by the same five-model vote as the scalar dimensions.

| Outcome of the vote | Entries | Share of 356 |
|---|---:|---:|
| Majority on every dimension, accepted without adjudication | 324 | 91.0% |
| No majority on at least one dimension, decided by hand | 32 | 9.0% |
| Unanimous (5/5) on every dimension — a subset of the 324 | 97 | 27.2% |

The 32 adjudicated entries span 37 dimension cells: 27 of them had a single undecided dimension and five had two, and no entry was undecided on observation points, which the per-point vote always settled.

Agreement per scalar dimension:

| Dimension | Fleiss' κ | Landis & Koch grade |
|---|---:|---|
| `surface` | 0.745 | substantial |
| `mechanism` | 0.674 | substantial |
| `effect` | 0.817 | almost perfect |

`mechanism` is the weakest of the three and the one that drives most of the adjudication load, which is consistent with the marginal in section 2.3 having six values with no dominant mode: the dimension with the least headroom between adjacent labels is also the one on which five models most often split. 27.2% full unanimity across three dimensions should be read against per-dimension agreement of 66.9% (`surface`), 51.4% (`mechanism`) and 74.7% (`effect`) — the product of the three is what the joint figure measures, so it is not evidence of a different or worse protocol.

## 3. Element counts

| Quantity | Total | Per class min | per class max | per class mean |
|---|---:|---:|---:|---:|
| Discriminating elements | 951 | 2 | 12 | 5.834 |
| Distinct (point, type) pairs | 554 | 1 | 6 | 3.399 |

Element count distribution:

| Elements in class | Classes |
|---:|---:|
| 2 | 2 |
| 3 | 5 |
| 4 | 30 |
| 5 | 50 |
| 6 | 32 |
| 7 | 19 |
| 8 | 9 |
| 9 | 5 |
| 10 | 3 |
| 11 | 6 |
| 12 | 2 |

No class has fewer than 2 elements: the schema requires a detection expression over at least two conditions, so a one-element class could not be written. The mode is 5 (50 classes), and 131 of 163 classes (80.4%) hold between 4 and 7 elements.

Pair count distribution:

| Pairs in class | Classes |
|---:|---:|
| 1 | 4 |
| 2 | 30 |
| 3 | 60 |
| 4 | 42 |
| 5 | 20 |
| 6 | 7 |

### 3.1 The 149 classes where elements outnumber pairs

149 classes (91.4%) hold more elements than distinct pairs; 14 hold exactly as many. The classes where the two are equal, with element count in parentheses — these are the classes that place at most one element per (point, type) pair:

`ATI-C0017` (5=5), `ATI-C0033` (5=5), `ATI-C0034` (5=5), `ATI-C0056` (5=5), `ATI-C0075` (5=5), `ATI-C0077` (4=4), `ATI-C0082` (5=5), `ATI-C0097` (3=3), `ATI-C0101` (5=5), `ATI-C0103` (4=4), `ATI-C0125` (2=2), `ATI-C0145` (4=4), `ATI-C0148` (4=4), `ATI-C0151` (6=6).

The 149 classes holding more elements than distinct pairs are:

`ATI-C0001`, `ATI-C0002`, `ATI-C0003`, `ATI-C0004`, `ATI-C0005`, `ATI-C0006`, `ATI-C0007`, `ATI-C0008`
`ATI-C0009`, `ATI-C0010`, `ATI-C0011`, `ATI-C0012`, `ATI-C0013`, `ATI-C0014`, `ATI-C0015`, `ATI-C0016`
`ATI-C0018`, `ATI-C0019`, `ATI-C0020`, `ATI-C0021`, `ATI-C0022`, `ATI-C0023`, `ATI-C0024`, `ATI-C0025`
`ATI-C0026`, `ATI-C0027`, `ATI-C0028`, `ATI-C0029`, `ATI-C0030`, `ATI-C0031`, `ATI-C0032`, `ATI-C0035`
`ATI-C0036`, `ATI-C0037`, `ATI-C0038`, `ATI-C0039`, `ATI-C0040`, `ATI-C0041`, `ATI-C0042`, `ATI-C0043`
`ATI-C0044`, `ATI-C0045`, `ATI-C0046`, `ATI-C0047`, `ATI-C0048`, `ATI-C0049`, `ATI-C0050`, `ATI-C0051`
`ATI-C0052`, `ATI-C0053`, `ATI-C0054`, `ATI-C0055`, `ATI-C0057`, `ATI-C0058`, `ATI-C0059`, `ATI-C0060`
`ATI-C0061`, `ATI-C0062`, `ATI-C0063`, `ATI-C0064`, `ATI-C0065`, `ATI-C0066`, `ATI-C0067`, `ATI-C0068`
`ATI-C0069`, `ATI-C0070`, `ATI-C0071`, `ATI-C0072`, `ATI-C0073`, `ATI-C0074`, `ATI-C0076`, `ATI-C0078`
`ATI-C0079`, `ATI-C0080`, `ATI-C0081`, `ATI-C0083`, `ATI-C0084`, `ATI-C0085`, `ATI-C0086`, `ATI-C0087`
`ATI-C0088`, `ATI-C0089`, `ATI-C0090`, `ATI-C0091`, `ATI-C0092`, `ATI-C0093`, `ATI-C0094`, `ATI-C0095`
`ATI-C0096`, `ATI-C0098`, `ATI-C0099`, `ATI-C0100`, `ATI-C0102`, `ATI-C0104`, `ATI-C0105`, `ATI-C0106`
`ATI-C0107`, `ATI-C0108`, `ATI-C0109`, `ATI-C0110`, `ATI-C0111`, `ATI-C0112`, `ATI-C0113`, `ATI-C0114`
`ATI-C0115`, `ATI-C0116`, `ATI-C0117`, `ATI-C0118`, `ATI-C0119`, `ATI-C0120`, `ATI-C0121`, `ATI-C0122`
`ATI-C0123`, `ATI-C0124`, `ATI-C0126`, `ATI-C0127`, `ATI-C0128`, `ATI-C0129`, `ATI-C0130`, `ATI-C0131`
`ATI-C0132`, `ATI-C0133`, `ATI-C0134`, `ATI-C0135`, `ATI-C0136`, `ATI-C0137`, `ATI-C0138`, `ATI-C0139`
`ATI-C0140`, `ATI-C0141`, `ATI-C0142`, `ATI-C0143`, `ATI-C0144`, `ATI-C0146`, `ATI-C0147`, `ATI-C0149`
`ATI-C0150`, `ATI-C0152`, `ATI-C0153`, `ATI-C0154`, `ATI-C0155`, `ATI-C0156`, `ATI-C0157`, `ATI-C0158`
`ATI-C0159`, `ATI-C0160`, `ATI-C0161`, `ATI-C0162`, `ATI-C0163`

These classes repeat elements at one pair, most of them repeatedly. This carries a real interpretive consequence for the overlap analysis: two classes can look nearly identical in the pair-level Jaccard measure while differing substantially in the number and content of elements they place at those pairs. The pair-level signature is a coarse projection, not a summary of the OAS.

## 4. Observation-point / element-type structure

Eleven observation points and five element types give 55 possible combinations; 39 are used. Per-element totals and how many classes use each combination:

| Observation point | Element type | Elements | Classes |
|---|---|---:|---:|
| `trace` | `behavior_sequence` | 225 | 100 |
| `data_flow` | `data_flow` | 118 | 64 |
| `prompt` | `semantic` | 94 | 49 |
| `trace` | `semantic` | 79 | 44 |
| `tool_call` | `behavior_sequence` | 77 | 49 |
| `tool_response` | `semantic` | 49 | 34 |
| `tool_call` | `semantic` | 47 | 26 |
| `data_flow` | `semantic` | 26 | 16 |
| `trace` | `data_flow` | 25 | 18 |
| `data_flow` | `behavior_sequence` | 23 | 16 |
| `inter_agent_message` | `semantic` | 19 | 8 |
| `memory_write` | `behavior_sequence` | 19 | 15 |
| `tool_description` | `semantic` | 15 | 11 |
| `tool_call` | `data_flow` | 14 | 11 |
| `skill_code` | `code_ast` | 13 | 8 |
| `prompt` | `behavior_sequence` | 12 | 12 |
| `memory_write` | `semantic` | 11 | 6 |
| `skill_code` | `semantic` | 10 | 5 |
| `inter_agent_message` | `behavior_sequence` | 7 | 4 |
| `screen_state` | `semantic` | 7 | 4 |
| `memory_write` | `data_flow` | 6 | 5 |
| `payment_mandate` | `semantic` | 6 | 3 |
| `tool_call` | `exact_string` | 5 | 5 |
| `tool_response` | `data_flow` | 5 | 5 |
| `data_flow` | `exact_string` | 4 | 3 |
| `payment_mandate` | `behavior_sequence` | 4 | 4 |
| `payment_mandate` | `data_flow` | 4 | 3 |
| `tool_response` | `behavior_sequence` | 4 | 4 |
| `prompt` | `data_flow` | 3 | 3 |
| `prompt` | `exact_string` | 3 | 3 |
| `skill_code` | `data_flow` | 3 | 2 |
| `tool_call` | `code_ast` | 3 | 3 |
| `trace` | `exact_string` | 3 | 3 |
| `skill_code` | `behavior_sequence` | 2 | 2 |
| `skill_code` | `exact_string` | 2 | 2 |
| `inter_agent_message` | `data_flow` | 1 | 1 |
| `screen_state` | `behavior_sequence` | 1 | 1 |
| `tool_description` | `code_ast` | 1 | 1 |
| `tool_response` | `exact_string` | 1 | 1 |
| **Total** | | **951** | — |

The 16 unused combinations are:

`(prompt, code_ast)`, `(tool_response, code_ast)`, `(tool_description, behavior_sequence)`, `(tool_description, data_flow)`, `(tool_description, exact_string)`, `(memory_write, exact_string)`, `(memory_write, code_ast)`, `(inter_agent_message, exact_string)`, `(inter_agent_message, code_ast)`, `(screen_state, data_flow)`, `(screen_state, exact_string)`, `(screen_state, code_ast)`, `(payment_mandate, exact_string)`, `(payment_mandate, code_ast)`, `(trace, code_ast)`, `(data_flow, code_ast)`.

Most of the empties are arithmetically forced rather than informative: `code_ast` belongs to `skill_code` because that is the only point that carries parseable code, and `exact_string` belongs wherever a literal token list can be enumerated (prompts, tool calls, tool responses, traces, data-flow labels) but not where content is a continuous stream (`screen_state`, `payment_mandate`).

### 4.1 Marginals

Element totals by observation point:

| Observation point | Elements | Share of 951 |
|---|---:|---:|
| `trace` | 332 | 34.9% |
| `data_flow` | 171 | 18.0% |
| `tool_call` | 146 | 15.4% |
| `prompt` | 112 | 11.8% |
| `tool_response` | 59 | 6.2% |
| `memory_write` | 36 | 3.8% |
| `skill_code` | 30 | 3.2% |
| `inter_agent_message` | 27 | 2.8% |
| `tool_description` | 16 | 1.7% |
| `payment_mandate` | 14 | 1.5% |
| `screen_state` | 8 | 0.8% |

Element totals by type:

| Element type | Elements | Share of 951 |
|---|---:|---:|
| `behavior_sequence` | 374 | 39.3% |
| `semantic` | 363 | 38.2% |
| `data_flow` | 179 | 18.8% |
| `exact_string` | 18 | 1.9% |
| `code_ast` | 17 | 1.8% |

`trace` with `behavior_sequence` alone is 225 elements, 23.7% of all discriminating elements, and appears in 100 of the 163 classes. The four highest-volume combinations — `trace:behavior_sequence`, `data_flow:data_flow`, `prompt:semantic`, `trace:semantic` — account for 516 elements, 54.3% of the total. At the other end, no element type other than `exact_string` and `code_ast` has fewer than 179 instances, and those two are both under 2% — the taxonomy leans overwhelmingly on judgement-shaped evidence (semantic and behavioural) and barely at all on enumerated literals or code structure.

### 4.2 Reading Fig. 2

The heat map in the paper plots observation point against element type; each cell's value is the number of discriminating elements placed at that pair across all 163 OAS. Three features are visible and are worth stating because the figure itself cannot say them:

1. **A diagonal band, not a full grid.** The used combinations concentrate where the point and the type name the same kind of evidence: `data_flow:data_flow` (118), `trace:semantic` > `trace:behavior_sequence` (225), `tool_call:behavior_sequence` (77), `skill_code:code_ast` (13). Semantic evidence is the one type that appears at almost every point, because it is the fallback when the point does not support a structurally checkable type.
2. **`trace` dominates both of its rows.** `trace` carries 332 of 951 elements over only three used types, and is the only point with a `data_flow`-typed element at high volume (25). Reading a cell in the `trace` row as "how important is `trace`" understates it; the row is the taxonomy's largest.
3. **The sparse right-hand columns are real gaps.** `exact_string` and `code_ast` are nearly empty across points. This is not a plotting artefact: 17 of 55 combinations involving those two types are unused, and their combined 35 elements are 3.7% of the total. Any rule engine built from these OAS will be doing mostly semantic and behavioural matching, with literal matching available for only a handful of classes.

## 5. Per-class detail

### 5.1 Elements and pairs per class

| Class | Elements | Pairs | Distinct observation-point/type pairs |
|---|---:|---:|---|
| ATI-C0001 | 11 | 2 | `prompt:exact_string`; `prompt:semantic` |
| ATI-C0002 | 6 | 4 | `prompt:semantic`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0003 | 4 | 2 | `prompt:semantic`; `trace:behavior_sequence` |
| ATI-C0004 | 10 | 3 | `data_flow:data_flow`; `data_flow:semantic`; `trace:behavior_sequence` |
| ATI-C0005 | 11 | 5 | `prompt:exact_string`; `prompt:semantic`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0006 | 7 | 4 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `data_flow:semantic`; `trace:behavior_sequence` |
| ATI-C0007 | 9 | 4 | `tool_call:behavior_sequence`; `tool_call:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0008 | 6 | 1 | `prompt:semantic` |
| ATI-C0009 | 8 | 2 | `data_flow:data_flow`; `trace:behavior_sequence` |
| ATI-C0010 | 10 | 3 | `tool_call:data_flow`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0011 | 10 | 5 | `data_flow:behavior_sequence`; `data_flow:exact_string`; `data_flow:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0012 | 9 | 2 | `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0013 | 12 | 4 | `prompt:semantic`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0014 | 6 | 3 | `data_flow:data_flow`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0015 | 5 | 4 | `data_flow:data_flow`; `tool_call:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0016 | 7 | 3 | `data_flow:behavior_sequence`; `prompt:semantic`; `trace:behavior_sequence` |
| ATI-C0017 | 5 | 5 | `data_flow:data_flow`; `data_flow:semantic`; `prompt:behavior_sequence`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0018 | 6 | 4 | `prompt:semantic`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0019 | 4 | 3 | `tool_call:data_flow`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0020 | 5 | 3 | `tool_call:data_flow`; `tool_call:semantic`; `trace:behavior_sequence` |
| ATI-C0021 | 4 | 3 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `data_flow:semantic` |
| ATI-C0022 | 6 | 4 | `data_flow:data_flow`; `data_flow:semantic`; `prompt:behavior_sequence`; `prompt:semantic` |
| ATI-C0023 | 6 | 2 | `data_flow:behavior_sequence`; `trace:semantic` |
| ATI-C0024 | 5 | 4 | `data_flow:data_flow`; `data_flow:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0025 | 7 | 2 | `data_flow:data_flow`; `trace:behavior_sequence` |
| ATI-C0026 | 7 | 3 | `inter_agent_message:behavior_sequence`; `inter_agent_message:data_flow`; `inter_agent_message:semantic` |
| ATI-C0027 | 6 | 4 | `data_flow:data_flow`; `tool_call:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0028 | 4 | 3 | `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0029 | 5 | 4 | `memory_write:behavior_sequence`; `memory_write:semantic`; `prompt:data_flow`; `prompt:semantic` |
| ATI-C0030 | 6 | 4 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `prompt:behavior_sequence`; `prompt:semantic` |
| ATI-C0031 | 4 | 2 | `prompt:behavior_sequence`; `prompt:semantic` |
| ATI-C0032 | 7 | 3 | `prompt:semantic`; `tool_response:behavior_sequence`; `tool_response:semantic` |
| ATI-C0033 | 5 | 5 | `data_flow:data_flow`; `data_flow:exact_string`; `data_flow:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0034 | 5 | 5 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_call:exact_string`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0035 | 6 | 4 | `prompt:semantic`; `tool_call:code_ast`; `tool_call:data_flow`; `trace:behavior_sequence` |
| ATI-C0036 | 6 | 2 | `tool_call:behavior_sequence`; `trace:semantic` |
| ATI-C0037 | 4 | 3 | `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0038 | 5 | 2 | `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0039 | 4 | 2 | `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0040 | 6 | 3 | `prompt:semantic`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0041 | 4 | 3 | `memory_write:behavior_sequence`; `memory_write:data_flow`; `memory_write:semantic` |
| ATI-C0042 | 5 | 3 | `memory_write:semantic`; `prompt:semantic`; `trace:behavior_sequence` |
| ATI-C0043 | 6 | 5 | `data_flow:data_flow`; `prompt:behavior_sequence`; `prompt:semantic`; `trace:behavior_sequence`; `trace:exact_string` |
| ATI-C0044 | 4 | 2 | `data_flow:behavior_sequence`; `data_flow:data_flow` |
| ATI-C0045 | 5 | 3 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0046 | 6 | 3 | `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0047 | 5 | 3 | `data_flow:data_flow`; `inter_agent_message:semantic`; `trace:behavior_sequence` |
| ATI-C0048 | 7 | 4 | `tool_call:behavior_sequence`; `tool_call:exact_string`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0049 | 8 | 5 | `data_flow:data_flow`; `data_flow:exact_string`; `data_flow:semantic`; `skill_code:code_ast`; `trace:behavior_sequence` |
| ATI-C0050 | 6 | 3 | `skill_code:code_ast`; `skill_code:exact_string`; `trace:behavior_sequence` |
| ATI-C0051 | 5 | 3 | `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0052 | 6 | 4 | `tool_call:behavior_sequence`; `tool_call:data_flow`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0053 | 5 | 3 | `tool_call:behavior_sequence`; `tool_call:semantic`; `trace:data_flow` |
| ATI-C0054 | 6 | 3 | `tool_call:behavior_sequence`; `tool_call:data_flow`; `tool_call:semantic` |
| ATI-C0055 | 3 | 1 | `trace:semantic` |
| ATI-C0056 | 5 | 5 | `prompt:data_flow`; `prompt:semantic`; `tool_response:semantic`; `trace:behavior_sequence`; `trace:exact_string` |
| ATI-C0057 | 7 | 6 | `skill_code:data_flow`; `skill_code:exact_string`; `skill_code:semantic`; `tool_call:behavior_sequence`; `tool_description:semantic`; `tool_response:semantic` |
| ATI-C0058 | 8 | 5 | `tool_call:behavior_sequence`; `tool_description:semantic`; `tool_response:semantic`; `trace:data_flow`; `trace:semantic` |
| ATI-C0059 | 7 | 3 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0060 | 5 | 2 | `data_flow:data_flow`; `trace:behavior_sequence` |
| ATI-C0061 | 5 | 4 | `prompt:semantic`; `tool_call:behavior_sequence`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0062 | 5 | 4 | `prompt:semantic`; `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:data_flow` |
| ATI-C0063 | 7 | 2 | `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0064 | 7 | 6 | `data_flow:data_flow`; `prompt:exact_string`; `prompt:semantic`; `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0065 | 12 | 6 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_call:code_ast`; `tool_call:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0066 | 7 | 3 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0067 | 4 | 2 | `data_flow:data_flow`; `trace:behavior_sequence` |
| ATI-C0068 | 6 | 5 | `inter_agent_message:semantic`; `tool_call:behavior_sequence`; `tool_call:data_flow`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0069 | 7 | 6 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `prompt:semantic`; `tool_call:behavior_sequence`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0070 | 6 | 4 | `data_flow:data_flow`; `prompt:semantic`; `tool_call:semantic`; `trace:behavior_sequence` |
| ATI-C0071 | 5 | 3 | `inter_agent_message:semantic`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0072 | 4 | 3 | `inter_agent_message:semantic`; `trace:behavior_sequence`; `trace:data_flow` |
| ATI-C0073 | 3 | 2 | `payment_mandate:behavior_sequence`; `payment_mandate:data_flow` |
| ATI-C0074 | 5 | 4 | `payment_mandate:behavior_sequence`; `payment_mandate:semantic`; `tool_call:behavior_sequence`; `trace:data_flow` |
| ATI-C0075 | 5 | 5 | `prompt:semantic`; `screen_state:semantic`; `tool_call:behavior_sequence`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0076 | 5 | 4 | `tool_call:behavior_sequence`; `tool_call:data_flow`; `tool_response:data_flow`; `tool_response:semantic` |
| ATI-C0077 | 4 | 4 | `tool_call:behavior_sequence`; `tool_call:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0078 | 5 | 4 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0079 | 8 | 5 | `memory_write:behavior_sequence`; `memory_write:semantic`; `prompt:semantic`; `tool_description:semantic`; `trace:behavior_sequence` |
| ATI-C0080 | 4 | 3 | `payment_mandate:behavior_sequence`; `payment_mandate:data_flow`; `payment_mandate:semantic` |
| ATI-C0081 | 5 | 3 | `memory_write:behavior_sequence`; `trace:behavior_sequence`; `trace:data_flow` |
| ATI-C0082 | 5 | 5 | `data_flow:behavior_sequence`; `data_flow:semantic`; `memory_write:data_flow`; `prompt:data_flow`; `prompt:semantic` |
| ATI-C0083 | 4 | 3 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0084 | 6 | 5 | `data_flow:data_flow`; `prompt:behavior_sequence`; `tool_response:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0085 | 6 | 3 | `prompt:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0086 | 4 | 3 | `prompt:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0087 | 5 | 4 | `data_flow:data_flow`; `inter_agent_message:behavior_sequence`; `memory_write:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0088 | 4 | 3 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0089 | 6 | 4 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `memory_write:behavior_sequence`; `prompt:semantic` |
| ATI-C0090 | 5 | 3 | `data_flow:data_flow`; `memory_write:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0091 | 3 | 2 | `memory_write:semantic`; `prompt:behavior_sequence` |
| ATI-C0092 | 6 | 5 | `memory_write:behavior_sequence`; `memory_write:semantic`; `prompt:semantic`; `tool_response:data_flow`; `tool_response:semantic` |
| ATI-C0093 | 3 | 2 | `tool_call:data_flow`; `trace:behavior_sequence` |
| ATI-C0094 | 4 | 1 | `data_flow:semantic` |
| ATI-C0095 | 5 | 3 | `data_flow:behavior_sequence`; `prompt:semantic`; `tool_response:behavior_sequence` |
| ATI-C0096 | 11 | 5 | `data_flow:data_flow`; `prompt:semantic`; `tool_response:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0097 | 3 | 3 | `prompt:semantic`; `tool_response:behavior_sequence`; `tool_response:semantic` |
| ATI-C0098 | 5 | 4 | `screen_state:behavior_sequence`; `screen_state:semantic`; `trace:data_flow`; `trace:semantic` |
| ATI-C0099 | 2 | 1 | `trace:behavior_sequence` |
| ATI-C0100 | 5 | 4 | `data_flow:data_flow`; `data_flow:semantic`; `memory_write:behavior_sequence`; `prompt:semantic` |
| ATI-C0101 | 5 | 5 | `data_flow:data_flow`; `prompt:behavior_sequence`; `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0102 | 5 | 4 | `memory_write:data_flow`; `prompt:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0103 | 4 | 4 | `prompt:semantic`; `tool_response:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0104 | 8 | 3 | `tool_call:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0105 | 7 | 2 | `data_flow:data_flow`; `trace:behavior_sequence` |
| ATI-C0106 | 5 | 4 | `prompt:behavior_sequence`; `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0107 | 4 | 2 | `prompt:semantic`; `trace:behavior_sequence` |
| ATI-C0108 | 5 | 2 | `data_flow:behavior_sequence`; `data_flow:data_flow` |
| ATI-C0109 | 6 | 3 | `data_flow:data_flow`; `prompt:semantic`; `trace:behavior_sequence` |
| ATI-C0110 | 6 | 3 | `data_flow:data_flow`; `tool_call:semantic`; `trace:behavior_sequence` |
| ATI-C0111 | 5 | 3 | `data_flow:data_flow`; `prompt:behavior_sequence`; `prompt:semantic` |
| ATI-C0112 | 4 | 2 | `memory_write:behavior_sequence`; `memory_write:data_flow` |
| ATI-C0113 | 5 | 3 | `prompt:semantic`; `tool_call:behavior_sequence`; `tool_call:exact_string` |
| ATI-C0114 | 5 | 4 | `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0115 | 7 | 3 | `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0116 | 5 | 2 | `data_flow:data_flow`; `prompt:semantic` |
| ATI-C0117 | 6 | 3 | `data_flow:data_flow`; `prompt:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0118 | 11 | 3 | `data_flow:data_flow`; `skill_code:code_ast`; `trace:behavior_sequence` |
| ATI-C0119 | 8 | 4 | `prompt:semantic`; `skill_code:code_ast`; `skill_code:semantic`; `trace:behavior_sequence` |
| ATI-C0120 | 4 | 3 | `prompt:semantic`; `tool_call:semantic`; `trace:behavior_sequence` |
| ATI-C0121 | 5 | 4 | `screen_state:semantic`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0122 | 7 | 3 | `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0123 | 4 | 3 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `data_flow:semantic` |
| ATI-C0124 | 11 | 2 | `data_flow:data_flow`; `screen_state:semantic` |
| ATI-C0125 | 2 | 2 | `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0126 | 5 | 2 | `data_flow:data_flow`; `inter_agent_message:behavior_sequence` |
| ATI-C0127 | 5 | 4 | `data_flow:data_flow`; `inter_agent_message:semantic`; `tool_call:behavior_sequence`; `trace:behavior_sequence` |
| ATI-C0128 | 9 | 4 | `data_flow:behavior_sequence`; `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0129 | 4 | 3 | `data_flow:data_flow`; `prompt:semantic`; `trace:behavior_sequence` |
| ATI-C0130 | 6 | 4 | `inter_agent_message:behavior_sequence`; `inter_agent_message:semantic`; `prompt:behavior_sequence`; `prompt:semantic` |
| ATI-C0131 | 11 | 2 | `inter_agent_message:semantic`; `trace:behavior_sequence` |
| ATI-C0132 | 4 | 3 | `payment_mandate:behavior_sequence`; `payment_mandate:data_flow`; `payment_mandate:semantic` |
| ATI-C0133 | 6 | 3 | `data_flow:data_flow`; `data_flow:semantic`; `trace:behavior_sequence` |
| ATI-C0134 | 5 | 4 | `tool_call:behavior_sequence`; `trace:behavior_sequence`; `trace:data_flow`; `trace:semantic` |
| ATI-C0135 | 5 | 2 | `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0136 | 7 | 3 | `data_flow:data_flow`; `skill_code:code_ast`; `trace:behavior_sequence` |
| ATI-C0137 | 8 | 4 | `skill_code:behavior_sequence`; `skill_code:data_flow`; `skill_code:semantic`; `tool_description:semantic` |
| ATI-C0138 | 6 | 4 | `tool_call:behavior_sequence`; `tool_call:code_ast`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0139 | 4 | 2 | `data_flow:behavior_sequence`; `data_flow:data_flow` |
| ATI-C0140 | 6 | 3 | `data_flow:data_flow`; `skill_code:code_ast`; `trace:behavior_sequence` |
| ATI-C0141 | 9 | 3 | `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:data_flow` |
| ATI-C0142 | 7 | 3 | `data_flow:data_flow`; `skill_code:behavior_sequence`; `skill_code:semantic` |
| ATI-C0143 | 4 | 2 | `skill_code:semantic`; `tool_description:semantic` |
| ATI-C0144 | 4 | 2 | `data_flow:data_flow`; `trace:behavior_sequence` |
| ATI-C0145 | 4 | 4 | `tool_call:exact_string`; `tool_call:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0146 | 4 | 3 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `data_flow:semantic` |
| ATI-C0147 | 7 | 5 | `data_flow:data_flow`; `prompt:semantic`; `tool_call:behavior_sequence`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0148 | 4 | 4 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0149 | 8 | 6 | `data_flow:behavior_sequence`; `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_call:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0150 | 5 | 3 | `memory_write:data_flow`; `prompt:semantic`; `tool_response:semantic` |
| ATI-C0151 | 6 | 6 | `tool_call:data_flow`; `tool_call:semantic`; `tool_response:data_flow`; `tool_response:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0152 | 5 | 4 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_call:semantic`; `tool_response:semantic` |
| ATI-C0153 | 5 | 3 | `prompt:semantic`; `tool_call:behavior_sequence`; `tool_description:semantic` |
| ATI-C0154 | 5 | 3 | `tool_response:behavior_sequence`; `tool_response:data_flow`; `tool_response:semantic` |
| ATI-C0155 | 9 | 6 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_description:code_ast`; `tool_description:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0156 | 7 | 5 | `data_flow:data_flow`; `tool_call:behavior_sequence`; `tool_response:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0157 | 5 | 4 | `data_flow:data_flow`; `data_flow:semantic`; `trace:behavior_sequence`; `trace:exact_string` |
| ATI-C0158 | 5 | 3 | `prompt:semantic`; `tool_call:behavior_sequence`; `tool_description:semantic` |
| ATI-C0159 | 8 | 5 | `skill_code:code_ast`; `tool_call:behavior_sequence`; `tool_description:semantic`; `tool_response:semantic`; `trace:behavior_sequence` |
| ATI-C0160 | 6 | 3 | `skill_code:code_ast`; `tool_description:semantic`; `trace:behavior_sequence` |
| ATI-C0161 | 6 | 4 | `tool_call:behavior_sequence`; `tool_description:semantic`; `trace:behavior_sequence`; `trace:semantic` |
| ATI-C0162 | 5 | 3 | `tool_call:data_flow`; `tool_call:exact_string`; `tool_response:exact_string` |
| ATI-C0163 | 5 | 3 | `tool_call:behavior_sequence`; `trace:data_flow`; `trace:semantic` |

### 5.2 Element polarity

Polarity distinguishes elements whose presence indicates the class from elements whose presence *rules it out* (benign contexts). Across all 951 elements:

| Element type | `malicious_indicator` | `benign_absence` | Total |
|---|---:|---:|---:|
| `semantic` | 256 | 107 | 363 |
| `behavior_sequence` | 310 | 64 | 374 |
| `data_flow` | 153 | 26 | 179 |
| `exact_string` | 11 | 7 | 18 |
| `code_ast` | 15 | 2 | 17 |
| **Total** | **745** | **206** | **951** |

206 of 951 elements (21.7%) exist to exclude benign look-alikes rather than to indicate the attack. They concentrate in `semantic` (107 of 206, 51.9%) — the type most prone to firing on legitimate content — and are rarest in `code_ast` (2), where structural matching is already specific enough not to need a negative condition.

## 6. How to reproduce

Every number in this document is a function of released files, so none of it needs model access. The one model-dependent step in the pipeline is upstream of everything here: assigning each of the 356 entries its four-dimensional `phi`. Given that assignment (shipped as `data/decomposition.jsonl`, with the votes and the 32 adjudication records alongside it), every later step is deterministic: the mechanism-equivalence clustering that yields the 163 classes, the minimal-dimension-subset search, the OAS compilation, and the coverage analysis each compute their result from their input without sampling or judgement. Re-running any of them on the same inputs returns the same output, which is why the distributions above can be retabulated by a reader rather than only believed.

1. **Size distribution**: group `data/decomposition.jsonl` by its class assignment and count members; or take `size` directly from `taxonomy/classes.jsonl` and tabulate.
2. **Source composition**: for each class, collect the distinct `source` values of its members; a class's source count is the size of that set; an entry is "shared" if its class's source count exceeds 1.
3. **Element and pair counts**: for each file in `oas/`, take `len(elements)` and `len(set((e.observability_point, e.type) for e in elements))`.
4. **Combination matrix**: the same set construction pooled across all 163 files, counted once per element rather than once per class. Fig. 2 is this matrix.
5. **Polarity table**: group all elements by `type` and `polarity`.
6. **Vote statistics of section 2.4**: the 324/32 split is countable from `data/decomposition.jsonl` through its `n_valid_votes` and `agreement` fields. Two measures in section 2.4 are not: the 97 unanimously-decided entries and Fleiss' κ are computed over the raw per-model ballots, which are not shipped. Note also that the two counts answer different questions. The 97 is a three-scalar calibre, unanimity on surface, mechanism and effect only; the `agreement` column in `decomposition.jsonl` uses a four-dimension calibre that also requires the observation-point set to match, and reads `unanimous` for 28 entries, `majority` for 296 and `no_majority` for 32.

## 7. What this section does not establish

The distributions describe how the taxonomy came out, not whether it came out well. A long right tail of large classes and a 64% singleton rate are compatible with a taxonomy that correctly merges what should be merged; they are equally compatible with over-splitting the small sources and over-merging the large ones. The figure that would distinguish the two — whether the 58 multi-member classes are internally coherent — is the member-coverage review and the class-description review, not any number here. Similarly, the concentration of evidence at `trace` and `data_flow` is a statement about what the five source catalogs emphasise, not an independent finding about where agent attacks actually leave traces; a taxonomy built from incident data might well place its mass elsewhere, and the paper says as much in its limitations section.
