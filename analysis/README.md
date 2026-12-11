# `analysis/` — index

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md).

Detailed analyses of the taxonomy, organised by the paper section each one backs. The paper reports the headline finding of each section; these documents carry the tables, the per-class records and the caveats that would not fit.

Every document opens with the paper section it corresponds to, the repository data files it draws on, and the statistical conventions it uses. Each one also reproduces the paper's own wording as a distinct section, so a reader can see exactly which claims are being expanded rather than having to hold both texts open.

| # | File | Paper section | What it covers |
|---|---|---|---|
| A | [`H_effect_ablation.md`](H_effect_ablation.md) | §VI-A *Setup and Data* | How the 150-class ablation over 324 entries becomes 174 classes when effect enters the membership condition, the 19 fragmenting groups and their effect distributions, and why neither 150 nor 174 reconciles numerically to 163 |
| B | [`A_taxonomy_structure.md`](A_taxonomy_structure.md) | §VI-B *Taxonomy Structure* | Complete class-size distribution, source composition, the 951 discriminating elements and 554 point/type pairs, the 39 used combinations of 55, element polarity, and per-class element and pair counts |
| C | [`B_minimal_dimension_subsets.md`](B_minimal_dimension_subsets.md) | §VI-C *Minimal Discriminating Dimension Subsets* | All fifteen non-empty dimension subsets with feasibility counts, the 29 / 80 / 54 distribution of minimal sizes, multiplicity of minimal solutions, and why the 163/163 feasibility figure is not a result |
| D | [`C_relationship_to_atd_atr.md`](C_relationship_to_atd_atr.md) | §VI-D *Relationship to ATD and ATR* | ATD relation strata and vote quality, ATR coverage overall and per stratum, coverage by class size, the complete 81-technique fan-out, threshold sensitivity of the coverage criterion, and the hand-adjudicated relations |
| E | [`D_compilation.md`](D_compilation.md) | §VI-E *Compilation* | The thirteen detection fields with rule counts, the eleven-point to field mapping in three tiers, element type and polarity distributions, per-class detection tiers, and the attribution of why no class compiles statically |
| F | [`E_coverage_and_overlap.md`](E_coverage_and_overlap.md) | §VI-F *Coverage and Class Overlap* | The full Jaccard histogram over 13,203 pairs, containment detail, threshold sensitivity from 0.2 to 0.75, the 22 identical-signature groups, and how this reconciles with the minimal-subset result |
| G | [`F_event_to_category.md`](F_event_to_category.md) | §VI-G *Event-to-Category Resolution* | The 100-event study: strict and degraded resolution rates, the failure taxonomy, both κ pools, the derived-class κ, the tie rulings, and the complete per-event record |
| H | [`G_multi_round_construction.md`](G_multi_round_construction.md) | §VI-H *Multi-Round Construction* | Round-by-round approval and issue counts, the six trajectory shapes, per-dimension failure rates across five rounds, the 29 never-cleared classes and their causes, and the two counts reported separately |

## Reading order

The table above lists the documents in the paper's section order, which is also a sensible reading order. The letters A to H are the file-name letters only; they do not track the paper's section letters, and the two happen to be offset by one. To avoid the ambiguity, cross-references below and throughout the documents name the file rather than the letter.

Two cross-references are worth knowing about:

- **`B_minimal_dimension_subsets.md` and `E_coverage_and_overlap.md` are the same data viewed two ways.** The first asks how many dimensions are needed to tell classes apart; the second asks how similar their evidence signatures are. The results look contradictory and are not: `E_coverage_and_overlap.md` §6 reconciles them, and `B_minimal_dimension_subsets.md` §5 gives the other side.
- **`A_taxonomy_structure.md` and `G_multi_round_construction.md` share the class-size distribution.** The first reports it as a property of the taxonomy; the second uses it to test whether large classes were harder to author. The two draw the same numbers from the same source.

## On the distinction between findings and construction

Several of these documents report numbers that measure how the taxonomy was built rather than what it contains. Where that is the case the document says so explicitly, and the paper does the same:

| Number | Where | Status |
|---|---|---|
| 163/163 minimal-subset feasibility | `B_minimal_dimension_subsets.md` §4 | Tautology of the clustering step |
| 150 / 174 ablation counts | `A_taxonomy_structure.md` §7 | Ablation, not a validation |
| 163/163 OAS generation consistency | not reported | Construction artefact |
| 134 / 163 reviewer approval | `G_multi_round_construction.md` §7 | Reviewer rate, not an admission rate |
| 86.0% degraded resolution | `F_event_to_category.md` §2 | Post-hoc rule, not validated against a gold standard |

The load-bearing findings are the ones that are not on this list: the relation distribution and DI, the per-stratum ATR coverage, the minimal-subset composition, the mapping gap in the compilation target, and the κ divergence between dimension-level and class-level agreement.

## Data files referenced

Each analysis names the data files it reads. All of them are under `../data/` and `../taxonomy/`, plus the OAS documents under `../oas/`. Field definitions are in the `README.md` of each data directory (`../taxonomy/`, `../oas/`, `../rules/`, `../data/`); the mapping from paper locations to files is in [`../docs/PAPER_MAPPING.md`](../docs/PAPER_MAPPING.md).
