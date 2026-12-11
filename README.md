# attom

**ATTOM: Agent Threat Taxonomy with Observability Metadata.** 163 attack classes, each carrying an Observability Anchor Specification (OAS): a machine-readable statement of the observation points at which that class leaves evidence, together with the discriminative elements that separate it from its neighbours in the taxonomy.

Accompanying data and analysis for the paper *ATTOM: A Mechanism-Equivalence Taxonomy of Agent Attacks with Observability Anchors* (IEEE CSCWD 2027 submission).

Released under the MIT License. See [`LICENSE`](LICENSE).

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md). Every directory README also has a `README.zh-CN.md` alongside it.

---

## What is in this repository

| Directory | Contents |
|---|---|
| `taxonomy/` | Four-dimensional vocabulary, the 163 classes, and the stable class-ID map. |
| `oas/` | 163 Observability Anchor Specification documents (JSON), one per class, plus the schema. |
| `rules/` | 163 ATR-compatible rule **skeletons** compiled from the OAS. Detection values are placeholders, not runnable rules. |
| `data/` | Flat data behind every number in the paper: entry decompositions, ATD relation judgements, ATR coverage, class-pair similarity, annotation records. |
| `analysis/` | Detailed analyses that the paper only summarises, organised by paper section. Start at `analysis/README.md`. |
| `scripts/` | Reproduction scripts. |
| `docs/` | Data dictionary, reproduction steps, and the paper-to-repository mapping. |
| `config.json5` | Model and retry configuration. Contains no keys and no endpoints; fill in your own. |

## Entry points

- **Paper mapping** → [`docs/PAPER_MAPPING.md`](docs/PAPER_MAPPING.md). Which paper section, table or figure each file backs, and which claims the repository cannot source directly.
- **Detailed analyses** → [`analysis/README.md`](analysis/README.md). Per-section analyses with the full tables the paper abbreviates.
- **Per-directory field reference** → the `README.md` inside each of `taxonomy/`, `oas/`, `rules/` and `data/` documents that directory's files, field by field, including the calibre notes where the paper and the data count the same quantity differently.

## Scale at a glance

| Quantity | Value |
|---|---|
| Source entries decomposed | 356 (ATLAS 208, ATD 81, AVID 40, CWE 17, OWASP ASI 10) |
| Classes | 163, mean size 2.18, maximum 13 |
| OAS documents | 163 |
| Compiled rule skeletons | 163 |
| Discriminative elements over all OAS | 951, collapsing to 554 distinct observation-point/type pairs |
| Observation points × element types | 11 × 5; 39 of the 55 combinations are used |
| Class pairs compared for overlap | 13,203 |

## How this repository relates to the paper

Three things are worth stating explicitly, because the correspondence is not one-to-one.

**This is not a mirror of the working tree.** The repository holds the artefacts that the paper's results rest on, in a form a reader can load and check. Intermediate drafts, alternative criterion schemes, superseded OAS revisions and raw model-call logs were deliberately left out: they document how the result was reached, not what the result is. Where a number in the paper depends on an intermediate artifact, the artifact is summarised in the relevant `analysis/` document rather than shipped.

**The paper's table and figure numbers do not appear in the data.** Class identifiers in the data are `ATI-C0001`–`ATI-C0163`, the drafting labels used throughout the paper; released identifiers of the form `ATI-03010001` encode surface, mechanism and observation-point codes and are given alongside. Neither sequence relates to experiment numbering.

**Several results are deliberately reported as null or as construction artefacts.** The ablation accounting, the existence half of the minimal-subset search, the 163/163 OAS-generation consistency check and the mutual-exclusivity trigger rate all measure properties of how the taxonomy was built rather than properties of the taxonomy itself. Each `analysis/` document states which of its figures are findings and which are constructional, in the same terms the paper uses.

**Skeletons are not detections.** `rules/` proves that an OAS can be transferred into an ATR-compatible rule structure while preserving its discriminative content. It does not prove that any class is detectable in practice, and the ATR coverage figure in the paper should not be read as implying that uncovered classes are undetectable.

## Configuration

Model roles, model names and retry behaviour are configured in `config.json5` at the repository root. **The file ships with empty `endpoint` and `api_key` fields**; supply your own credentials to run anything that calls a model. Analysis that is deterministic given the data — clustering verification, minimal-subset enumeration, overlap computation, coverage tallying — needs no configuration at all and needs no model access.
