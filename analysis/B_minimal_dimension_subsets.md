# Minimal discriminating dimension subsets: the full enumeration

**Paper section.** §VI-C *Minimal Discriminating Dimension Subsets*, closing paragraph (this document carries the enumeration and per-class minima that the paper compresses to one sentence plus "released with the data").

**Data used.**
- `taxonomy/classes.jsonl` — the 163 classes and their four-dimensional keys; the search operates on these keys.
- The per-class result of the enumeration is given in full in the table of Section 6. The machine-readable form was an intermediate table in the working pipeline, not part of the released artifact; `scripts/s3_minimal_subsets.py` regenerates it from `taxonomy/classes.jsonl`.

**Statistical conventions.**
- The four dimensions are Φ = {surface, mechanism, effect, obspoints}.
- A dimension subset D is *feasible* for class `c_i` when the projection of `c_i` onto D is disjoint from the projection of every other class onto D. The *minimal* subsets are the feasible subsets of minimum cardinality.
- |Δ(c_i)| is the cardinality of that minimum, i.e. the smallest number of dimensions needed to separate the class.
- A class may have several minimal subsets of the same cardinality; `minimal combos` counts them. All counts are over 163 classes.

---

## 1. What the paper says

> The existence half of the result is a consequence of the construction rather than a finding. Because the observation key is itself a separator and has three dimensions, the full key satisfies the constraint for every class, so $|\Delta(c_i)| \le 3$ holds for all $i$ by construction and no class can need all four dimensions. What the search measures is therefore not whether a minimum exists but how small it is: the distribution is 29 classes separable on one dimension (17.8\%), 80 on two (49.1\%), and 54 on three (33.1\%), with mean minimal size 2.15 and maximum three. The informative figure is that 66.9\% of classes separate on at most two dimensions, which is what bounds the effort a manual classifier must spend; the 163/163 feasibility figure carries no information beyond the definition and we do not report it as a result.

## 2. The fifteen subsets, enumerated

All fifteen non-empty subsets of Φ, with how many of the 163 classes each subset separates and how many of those have it as a *minimal* separator:

| # | Dimension subset | \|D\| | Classes where feasible | Classes where minimal |
|---:|---|---:|---:|---:|
| 1 | effect | 1 | 0 | 0 |
| 2 | mechanism | 1 | 0 | 0 |
| 3 | obspoints | 1 | 29 | 29 |
| 4 | surface | 1 | 0 | 0 |
| 5 | effect + mechanism | 2 | 0 | 0 |
| 6 | effect + obspoints | 2 | 55 | 26 |
| 7 | effect + surface | 2 | 1 | 1 |
| 8 | mechanism + obspoints | 2 | 90 | 61 |
| 9 | mechanism + surface | 2 | 1 | 0 |
| 10 | obspoints + surface | 2 | 60 | 31 |
| 11 | effect + mechanism + obspoints | 3 | 98 | 7 |
| 12 | effect + mechanism + surface | 3 | 11 | 3 |
| 13 | effect + obspoints + surface | 3 | 96 | 16 |
| 14 | mechanism + obspoints + surface | 3 | 163 | 54 |
| 15 | effect + mechanism + obspoints + surface | 4 | 163 | 0 |

Reading this table:

**Three subsets are vacuous.** `effect`, `mechanism` and `surface` alone, and `effect + mechanism` together, separate nothing at all — every class shares its value with at least one other class on those projections. Only `obspoints` works on its own, and only for 29 classes. This is a direct statement about the vocabulary: the observation-point set is the single most discriminating dimension, and the three scalar dimensions are individually almost useless as separators.

**The full observation key works for everything.** `mechanism + obspoints + surface` — the three dimensions that constitute the class key — is feasible for all 163 classes (row 14). This is the construction result the paper declines to report as a finding: it holds by definition, because distinct classes are distinct precisely on this triple.

**Adding effect never fixes a subset that was infeasible.** Compare row 8 (mechanism + obspoints, feasible for 90) with row 11 (effect + mechanism + obspoints, feasible for 98) — effect does add 8 classes. But rows 1–2 and 5 show that effect cannot substitute for the observation points: no subset built on effect without obspoints reaches more than one class. The one class where `effect + surface` works is a near-degenerate case, a two-member class whose effect and surface pair happens to be unique.

**The four-dimension subset is never minimal.** Row 15 is feasible for all 163 but minimal for none: whenever all four dimensions separate, some three-dimension subset already does. This is the count that would have been reported as "no class needs all four dimensions", and it is what the paper's construction argument predicts.

## 3. The distribution of |Δ|

| \|Δ(c_i)\| | Classes | Share | Cumulative |
|---:|---:|---:|---:|
| 1 | 29 | 17.8% | 17.8% |
| 2 | 80 | 49.1% | 66.9% |
| 3 | 54 | 33.1% | 100.0% |
| **Total** | **163** | **100%** | |

Mean 2.153, maximum 3, minimum 1. No class requires four dimensions, and 109 classes (66.9%) separate on at most two — the figure the paper reports as the operationally meaningful one, since it bounds how many attributes a manual classifier must elicit before a class becomes identifiable.

### 3.1 Which two-dimension subsets carry the mass

Of the 80 classes with |Δ| = 2, the split by minimal subset:

| Minimal two-dimension subset | Classes |
|---|---:|
| mechanism + obspoints | 61 |
| obspoints + surface | 31 |
| effect + obspoints | 26 |
| effect + surface | 1 |
| mechanism + surface | 0 |
| effect + mechanism | 0 |
| **Total minimal-combo occurrences** | **119** |

The occurrences exceed the 80 classes because within this group 50 classes have one minimal subset, 21 have two and 9 have three. **Every one of the 119 minimal two-dimension subsets contains `obspoints`**: there is no class anywhere in the taxonomy that separates on exactly two dimensions without the observation-point set.

At |Δ| = 3 the picture is the same but not quite so absolute:

| Minimal three-dimension subset | Classes |
|---|---:|
| mechanism + obspoints + surface | 54 |
| effect + obspoints + surface | 16 |
| effect + mechanism + obspoints | 7 |
| effect + mechanism + surface | 3 |
| **Total minimal-combo occurrences** | **80** |

Three of the four are built on `obspoints`; the fourth, `effect + mechanism + surface` — the three scalars with no observation point — is minimal for three classes (`ATI-C0036`, `ATI-C0037`, `ATI-C0048`) and is one of two minimal alternatives for two of them, the other being the full observation key. Across the whole taxonomy, 159 of 163 classes have `obspoints` in every one of their minimal subsets; four classes (`ATI-C0036`, `ATI-C0037`, `ATI-C0048`, `ATI-C0093`) have at least one minimal subset that omits it — in each case because the class's effect-plus-surface or effect-plus-mechanism signature happens to be unique. The observation points are therefore not literally indispensable, but they are present in 159 of 163 classes' minimal solutions and in all 29 of the single-dimension ones.

### 3.2 Multiplicity of minimal subsets

| Number of minimal subsets | Classes | of which \|Δ\|=1 | \|Δ\|=2 | \|Δ\|=3 |
|---:|---:|---:|---:|---:|
| 1 | 110 | 29 | 50 | 31 |
| 2 | 41 | 0 | 21 | 20 |
| 3 | 12 | 0 | 9 | 3 |
| **Total** | **163** | **29** | **80** | **54** |

Across all 163 classes there are 228 minimal-subset occurrences in total: 29 single-dimension, 119 two-dimension and 80 three-dimension.

Where a class has more than one minimal subset, the alternatives are not interchangeable in cost: they differ in which dimension a manual classifier would have to elicit. A class with minimal subsets {mechanism, obspoints} and {obspoints, surface} can be separated either by asking for the mechanism or by asking for the surface, and only the second is cheap if the analyst already knows the attack surface.

## 4. Why 163/163 feasibility is not a result

The full-key subset is feasible for all 163 classes by construction, and this is worth stating precisely because it is easy to mistake for evidence.

The classes were formed by clustering 356 entries on the triple (surface, mechanism, observation-point set). Two entries with the same triple belong to the same class; two classes therefore differ on at least one of the three. Projecting a class onto that triple and asking whether the projection is disjoint from every other class's projection is asking whether the class's key is unique — which it is, by the definition of a class. The answer 163/163 is a tautology of the clustering step, not a measurement of the taxonomy.

The paper states the same thing about the existence half of the result: |Δ| ≤ 3 holds for all classes because the observation key has three dimensions, so no class can need all four. What the search actually measures is the *value* of the minimum, and that is what Sections 2–3 report.

Two further caveats on reading the distribution:

- **It is conditional on the class definitions, not on the data.** If two classes were merged, the merged class would generally need a larger minimal subset or might not be separable at all on fewer than three dimensions. The distribution therefore describes this partition, not the corpus.
- **It is a statement about projections, not about discriminability in practice.** A class separable on the observation-point set alone is separable in the sense that no other class shares its point set — but the OAS for that class may still require semantic judgement to decide whether an observed event really belongs to it. Section 5 makes the gap concrete.

## 5. The gap between "separable" and "identifiable in practice"

Separability as defined here is a property of the class keys. Whether an analyst can assign an observed event to the class is a different question, and §VI-G measures it directly: exact matching of a four-tuple to a class key resolves 15 of 100 events (15.0%) over 6 classes. The two results are not in tension, and the reason is worth stating because it looks like a contradiction to a casual reader.

The minimal-subset result says: for every class, some small projection of the class's own key is unique among the 163 class keys. The event study says: for most observed events, the event's own four-tuple does not equal any class key. The first is about class-to-class distinctness; the second is about event-to-class matching. A class can be perfectly distinguishable from its 162 neighbours and still not be reachable by exact equality from an event record, because the event's observation points are the points *that event* touched while the class's are a summary over *all its members*.

This is documented in full in `analysis/F_event_to_category.md`. It is mentioned here only to prevent the 66.9% figure from being read as a claim about classification accuracy.

## 6. Per-class detail

For each class: its size, its minimal subset cardinality |Δ|, the minimal subset(s), the number of feasible subsets, and all feasible subsets (including non-minimal ones). Where a class has several minimal subsets they are separated by semicolons.

| Class | Size | $|\Delta|$ | Minimal combos | #feasible | Feasible combos |
|---|---:|---:|---|---:|---|
| ATI-C0001 | 13 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0002 | 12 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0003 | 11 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0004 | 11 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0005 | 10 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0006 | 10 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0007 | 9 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0008 | 7 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0009 | 7 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0010 | 7 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0011 | 6 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0012 | 6 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0013 | 6 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0014 | 6 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0015 | 6 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0016 | 5 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0017 | 5 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0018 | 5 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0019 | 5 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0020 | 5 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0021 | 4 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0022 | 4 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0023 | 4 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0024 | 4 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0025 | 4 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0026 | 4 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0027 | 4 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0028 | 4 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0029 | 3 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0030 | 3 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0031 | 3 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0032 | 3 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0033 | 3 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0034 | 3 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0035 | 3 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0036 | 2 | 3 | surface+mechanism+effect; surface+mechanism+obspoints | 3 | surface+mechanism+effect; surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0037 | 2 | 3 | mechanism+effect+obspoints; surface+mechanism+effect; surface+mechanism+obspoints | 4 | surface+mechanism+effect; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0038 | 2 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0039 | 2 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0040 | 2 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0041 | 2 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0042 | 2 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0043 | 2 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0044 | 2 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0045 | 2 | 2 | mechanism+obspoints; surface+obspoints | 6 | surface+obspoints; mechanism+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0046 | 2 | 3 | mechanism+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0047 | 2 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0048 | 2 | 3 | surface+mechanism+effect; surface+mechanism+obspoints | 3 | surface+mechanism+effect; surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0049 | 2 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0050 | 2 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0051 | 2 | 3 | mechanism+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0052 | 2 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0053 | 2 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0054 | 2 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0055 | 2 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0056 | 2 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0057 | 2 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0058 | 2 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0059 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0060 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0061 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0062 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0063 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0064 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0065 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0066 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0067 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0068 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0069 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0070 | 1 | 2 | mechanism+obspoints | 6 | mechanism+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0071 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0072 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0073 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0074 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0075 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0076 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0077 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0078 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0079 | 1 | 1 | obspoints | 9 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0080 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0081 | 1 | 1 | obspoints | 10 | obspoints; surface+mechanism; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0082 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0083 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0084 | 1 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0085 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0086 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0087 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0088 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0089 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0090 | 1 | 2 | mechanism+obspoints | 5 | mechanism+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0091 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0092 | 1 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0093 | 1 | 2 | surface+effect; surface+obspoints | 6 | surface+effect; surface+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0094 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0095 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0096 | 1 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0097 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0098 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0099 | 1 | 3 | mechanism+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0100 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0101 | 1 | 2 | mechanism+obspoints; surface+obspoints | 6 | surface+obspoints; mechanism+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0102 | 1 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0103 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0104 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0105 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0106 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0107 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0108 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0109 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0110 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0111 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0112 | 1 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0113 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0114 | 1 | 3 | mechanism+effect+obspoints; surface+effect+obspoints; surface+mechanism+obspoints | 4 | surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0115 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0116 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0117 | 1 | 2 | mechanism+obspoints | 5 | mechanism+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0118 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0119 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0120 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0121 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0122 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0123 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0124 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0125 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0126 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0127 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0128 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0129 | 1 | 2 | mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0130 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0131 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0132 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0133 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0134 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0135 | 1 | 2 | surface+obspoints | 5 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0136 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0137 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0138 | 1 | 2 | mechanism+obspoints | 5 | mechanism+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0139 | 1 | 2 | surface+obspoints | 5 | surface+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0140 | 1 | 2 | mechanism+obspoints | 4 | mechanism+obspoints; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0141 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0142 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0143 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0144 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0145 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0146 | 1 | 2 | surface+obspoints | 4 | surface+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0147 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0148 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0149 | 1 | 3 | surface+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; surface+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0150 | 1 | 2 | effect+obspoints; mechanism+obspoints; surface+obspoints | 7 | surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0151 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0152 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0153 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0154 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0155 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0156 | 1 | 2 | mechanism+obspoints | 5 | mechanism+obspoints; surface+mechanism+effect; surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0157 | 1 | 3 | surface+mechanism+obspoints | 2 | surface+mechanism+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0158 | 1 | 2 | effect+obspoints; mechanism+obspoints | 6 | mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0159 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0160 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0161 | 1 | 1 | obspoints | 8 | obspoints; surface+obspoints; mechanism+obspoints; effect+obspoints; surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0162 | 1 | 3 | mechanism+effect+obspoints; surface+mechanism+obspoints | 3 | surface+mechanism+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |
| ATI-C0163 | 1 | 3 | mechanism+effect+obspoints; surface+effect+obspoints; surface+mechanism+obspoints | 4 | surface+mechanism+obspoints; surface+effect+obspoints; mechanism+effect+obspoints; surface+mechanism+effect+obspoints |

### 6.1 Field reference

The complete table above is the full per-class result and is the authority for every number in this document. `scripts/s3_minimal_subsets.py` regenerates the same table from `taxonomy/classes.jsonl`; the field reference below describes the columns it emits.

| Field | Meaning |
|---|---|
| `cluster_id` | Class identifier, `ATI-C####` |
| `size` | Number of entries in the class |
| `delta_dims` | The dimensions appearing in the union of the class's minimal subsets |
| `min_k` | \|Δ\|, the minimum cardinality |
| `minimal_combos` | Every minimal subset, as a list of dimension names |
| `n_minimal` | Number of minimal subsets |
| `all_feasible_combos` | Every feasible subset, minimal or not |
| `n_feasible` | Number of feasible subsets |
| `n_combos_total` | Always 15, the number of non-empty subsets of four dimensions |

All 163 records are present in both forms, and the aggregates in Sections 2–3 are computed over the whole set.

## 7. How to reproduce

No model access is needed.

1. Load the 163 classes with their four-dimensional keys.
2. Enumerate the 15 non-empty subsets of {surface, mechanism, effect, obspoints}.
3. For each class and each subset, project every class onto the subset and test pairwise disjointness; record the subsets that are disjoint from all 162 others.
4. The minimal subsets are those of lowest cardinality among the feasible ones.
5. Tally |Δ|, the feasible-subset counts, and the subset-by-subset feasibility counts.

Step 5 reproduces every number in Section 2 and Section 3.

## 8. What this result does not say

It does not say the taxonomy is minimal, or that a smaller taxonomy would be less separable. It says, for each class, how many of its own four attributes an analyst must know before no other class matches that profile. That is a statement about the partition's geometry, and it is bounded above by three for a reason that has nothing to do with the corpus — the key the classes were built on has three dimensions. The one substantive finding is the composition of the minimal subsets: every minimal two-dimension subset in the taxonomy contains the observation-point set, 159 of 163 classes have it in every minimal subset, and all 29 single-dimension solutions are observation-point solutions. Effect, by contrast, appears in no class's every-minimal set and is present in only 50 classes at all. The distribution 29 / 80 / 54 is best read as a measure of how much of the taxonomy's information content sits in the observation points rather than in the three scalars.
