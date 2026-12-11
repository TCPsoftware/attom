# `scripts/`

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md).

Reproduction scripts. Every number in the paper can be recomputed from the data
shipped in this repository; these scripts do the recomputing, and state which
figure or table each number belongs to.

Two things are deliberately *not* here. Downloading upstream data lives in
`fetch_data.py` (see [Obtaining the upstream data](#obtaining-the-upstream-data)).
Model-dependent steps have their **outputs frozen** in `data/`, `oas/` and
`taxonomy/`, so the arithmetic downstream of them is reproducible without a model
or an API key; the ability to *re-run* those steps is provided separately and
optionally (see [Re-running the model-dependent stages](#re-running-the-model-dependent-stages)).

---

## Script index

| Script | Computes | Reads | Paper location |
|---|---|---|---|
| `fetch_data.py` | *(acquisition, not analysis)* | `data_sources.json` | — |
| `s1_setup_stats.py` | source mix, adjudication counts, agreement split | `data/decomposition.jsonl` | §VI-A, Table II |
| `s2_taxonomy_structure.py` | class sizes, singletons vs multi-member, element/pair counts | `taxonomy/classes.jsonl`, `oas/` | §VI-B |
| `s3_minimal_subsets.py` | minimal discriminating dimension subsets | `taxonomy/classes.jsonl`, `data/decomposition.jsonl` | §VI-C |
| `s4_atd_atr_relation.py` | differentiation index, ATD fan-out, ATR coverage by stratum | `data/atd_relation.jsonl`, `data/atr_coverage.jsonl` | §VI-D, Fig. 2 |
| `s5_compilation_stats.py` | compilation rate, detection-field coverage | `rules/` | §VI-E |
| `s6_overlap_stats.py` | Jaccard distribution over class pairs | `data/overlap_matrix.csv` | §VI-F, Fig. 3 |
| `s7_event_resolution.py` | exact vs degraded event resolution | event records (external) | §VI-G |
| `s8_multi_round.py` | per-round approvals, cumulative total | review records (external) | §VI-H |
| `figures/make_fig1_overview.py` | the two-panel overview diagram | `data/`, `taxonomy/`, `oas/` | Fig. 1 |
| `figures/make_fig2_atr_stratum.py` | coverage by ATD stratum | `data/atr_coverage.jsonl` | Fig. 2 |
| `figures/make_fig3_jaccard.py` | Jaccard histogram + ECDF | `data/overlap_matrix.csv` | Fig. 3 |

### Model-dependent stages — re-run scripts

These regenerate the inputs the analysis scripts consume. They are optional: the
shipped results are frozen, and nothing here overwrites them. See
[Re-running the model-dependent stages](#re-running-the-model-dependent-stages).

| Script | Stage | Shipped output it stands behind | Needs |
|---|---|---|---|
| `s1a_build_entries.py` | five-source flattening into one entry table | `data/entries.jsonl` | the five upstream sources |
| `s1b_decompose.py` | four-dimensional decomposition, five-model vote | `data/decomposition.jsonl` | LLM |
| `s3b_class_semantics.py` | class names and definitions | `taxonomy/classes.jsonl` | LLM for 58 of 163; the other 105 run without |
| `s5b_draft_oas.py` | OAS drafting, plus schema validation | `oas/` | LLM to draft; `--validate-only` needs none |
| `s6b_review_rounds.py` | the five generate-review rounds | summarised in `../analysis/G_multi_round_construction.md` | LLM, **two distinct roles** |
| `s7b_atd_relation.py` | ATD relation judgement, five-model vote | `data/atd_relation.jsonl` | LLM |

## Running the stages in order

`data/entries.jsonl` ships with this repository and is what `s1a_build_entries.py` produces, so a reader can start from the entry table without fetching anything:

```bash
# 1. entry table — already in the repo; rebuild it from the five sources to verify
python s1a_build_entries.py --sources <five-source-dir> --check ../data/entries.jsonl

# 2. decomposition — model stage; needs config.json5 filled in
python s1b_decompose.py --input ../data/entries.jsonl --allow-llm

# 3. class semantics — 105 of 163 reproduce without a model
python s3b_class_semantics.py --entries ../data/entries.jsonl

# 4. everything downstream is deterministic and runs on the shipped data
python s2_taxonomy_structure.py
python s3_minimal_subsets.py
python s4_atd_atr_relation.py
python s5_compilation_stats.py
python s6_overlap_stats.py
```

`data/entries.jsonl` was verified against a fresh build from the five sources:
356 of 356 records identical. Feeding it to `s3b_class_semantics.py` reproduces
all 105 single-member class names and definitions byte for byte.

### Event-study branch — `e3/`

The §VI-G study draws its own sample from public benchmarks and annotates it
twice; it does not run through the main chain. Four scripts, in order:

| Script | Does | Output feeds |
|---|---|---|
| `e3/sample_events.py` | draws the 100 events from a candidate pool | the annotation step |
| `e3/build_consensus.py` | merges two independent annotations, computes κ | `e3/map_outcomes.py`; consistency JSON for `s7_event_resolution.py --consistency` |
| `e3/map_outcomes.py` | exact key matching, outcome counts | `s7_event_resolution.py --consistency` |
| `e3/degraded_mapping.py` | nearest class by observation-point Jaccard | `s7_event_resolution.py --mapping` |

In order:

```bash
python e3/sample_events.py --pool pool.jsonl --output sample.jsonl --n 100 --seed 42
python e3/build_consensus.py --side-a A.jsonl --side-b B.jsonl \
    --output consensus.jsonl --consistency consistency.json
python e3/map_outcomes.py --consensus consensus.jsonl --consistency consistency.json
python e3/degraded_mapping.py --consensus consensus.jsonl --out mapping.json
python s7_event_resolution.py --consistency consistency.json --mapping mapping.json
```

Verified against the study's own records: the exact-match criterion reproduces
15 resolved / 79 unmapped / 5 ambiguous / 1 incomplete, and the degraded rule
reproduces 86 assigned (86.0%) over 27 distinct classes. Both reconcile exactly,
which is why the criteria are documented in the scripts rather than left implicit.

The annotation files themselves are not shipped: they carry benchmark content and
annotator working notes. `../analysis/F_event_to_category.md` reports the results.

**Status.** The eight analysis scripts, the five re-run scripts and the four
event-study scripts are all implemented and run clean. The analysis scripts
reproduce **72 numbers** quoted in the paper, verified automatically against the
LaTeX source.

Three of the analysis scripts need the event-study and review records, which
carry annotator working notes and reviewer outputs and are therefore summarised in
`../analysis/` rather than shipped. Give them the files on the command line:

```bash
python s7_event_resolution.py --consistency PATH --mapping PATH
python s8_multi_round.py --manifest PATH
```

`s5_compilation_stats.py` recomputes everything derivable from `rules/`; the
thirteen-detection-field table it also discusses is a property of the upstream
ATR index and is documented in `../analysis/D_compilation.md`.

---

## Re-running the model-dependent stages

The dataset was built with five models doing per-dimension majority votes, plus
model-drafted class descriptions, OAS documents and review verdicts. Those
outputs are frozen here. Nothing in this repository re-runs them, and nothing
overwrites them.

You can still run them yourself. `_llm.py` reads `config.json5` at the repository
root and gives you an OpenAI-compatible client; `s1b_decompose.py` is a worked
example of one stage.

```bash
# what roles are configured, and whether they are usable
python _llm.py

# re-run the decomposition stage on your own copy of the input
python s1b_decompose.py --input entries.jsonl --allow-llm
```

`--output` is optional. If you omit it the result goes to
`scripts/_out/decomposition.rerun.jsonl`, which version control ignores. Nothing
you produce this way can land in `data/` by accident.

Three guard rails, because re-running is easy to mistake for reproducing:

* **`--allow-llm` is required.** Without it the script prints what it would do
  and exits rather than touching a network.
* **`config.json5` ships with `endpoint` and `api_key` blank.** No credential and
  no gateway address is in this repository. Fill in your own, or point
  `ATTOM_CONFIG` at another file. The `api_key` field also accepts an
  environment reference (`"$ENV:ATTOM_LLM_A_KEY"`), which keeps the key out of
  the file.
* **Writing over the shipped results is refused.** `s1b_decompose.py` will not
  write to `data/decomposition.jsonl`; that file holds what the paper reports.
  Omit `--output` and it writes to `scripts/_out/` instead, which is ignored by
  version control.

**A fresh run will not match the shipped one**, and it is not supposed to. The
models are sampled, and they may have been updated since. Expect some entries to
land on a different mechanism or observation-point set, and expect the
per-dimension agreement levels to move. If you want to compare, compare the
*shape* — how many entries reached a majority, how the effects distribute — not
the tuples.

The stages that exist, in pipeline order, and which are deterministic:

| Stage | Model-dependent | Shipped output |
|---|---|---|
| Five-source assembly | no | `data/decomposition.jsonl` (input side) |
| Four-dimensional decomposition | **yes** — 5-model vote | `data/decomposition.jsonl` |
| Vote merge | no | (folded into the above) |
| Class semantics | **yes** — drafted, hand-reviewed | `taxonomy/classes.jsonl` |
| Stable ids | no | `taxonomy/class_id_map.json` |
| OAS drafting and validation | **yes** — drafted, schema-checked | `oas/` |
| Five review rounds | **yes** — separate reviewer model | (summarised in `../analysis/`) |
| ATD relation | **yes** — 5-model vote | `data/atd_relation.jsonl` |
| ATR coverage | no | `data/atr_coverage.jsonl` |
| Compilation | no | `rules/` |
| Class-pair overlap | no | `data/overlap_matrix.csv` |

---

## Obtaining the upstream data

Most scripts need nothing beyond what is committed here. The exceptions are
`fetch_data.py` (obviously) and any script that reads the ATR rule index.

### What the upstreams actually are

The five taxonomy sources and the rule repository do **not** share a delivery
mechanism, so neither can the fetch step:

| Source | Mechanism | How it is pinned |
|---|---|---|
| MITRE ATLAS | GitHub release asset | commit + per-file sha256 |
| AVID | GitHub repository | **commit** (tag `v0.3.3` resolves to it) |
| ATD | plain HTTPS JSON | per-file sha256 only — there is no versioned URL |
| CWE | plain HTTPS zip | per-file sha256 only — the URL is a rolling `latest` |
| OWASP ASI | plain HTTPS HTML | per-file sha256 only — the page is the only carrier |
| ATR | GitHub repository | **commit** |
| Event benchmarks | GitHub repos + one HF dataset | **commit** each |

Pinning details — full commit SHAs, per-file hashes, and the provenance of every
entry — are in [`data_sources.json`](data_sources.json).

### Three ways to get the data

**1. You already have it.** Point the scripts at it; nothing is copied or
downloaded.

```bash
python fetch_data.py --data-dir /path/to/your/copy --status
```

**2. Let the script fetch it.** Network access is opt-in and never implicit.

```bash
python fetch_data.py --data-dir ./data --all --allow-download
```

`git` sources are cloned and then checked out at the recorded **commit**, not at
a tag — tags can be moved upstream, commits cannot. Immediately after checkout
the resolved `HEAD` is compared character-by-character with the pinned commit
and a mismatch is a hard error.

**3. Fetch one source at a time.**

```bash
python fetch_data.py --data-dir ./data --source mitre_atlas --allow-download
python fetch_data.py --data-dir ./data --source event_benchmarks.MCPTox --allow-download
```

`--source` with no dots picks a top-level source; a dotted name picks one child
of a container. Run `--source __list__` to see every addressable name.

### Offline use

```bash
python fetch_data.py --data-dir ./data --verify-only
```

`--verify-only` never touches the network: it hashes what is on disk and reports
`ok` / `missing` / `hash_mismatch` per source. Use it to confirm a copy before
trusting it.

### Where the data may live

`--data-dir` accepts either layout, so an existing collection needs no
rearranging:

* a managed root created by this script, with one directory per source
  (`<root>/mitre_atlas`, `<root>/event_benchmarks/MCPTox`, …);
* a directory you already had, with sources at the top level under their
  upstream folder names (`<root>/MCPTox-Benchmark(git)`, …). The accepted names
  per source are listed in `local_dirs` inside `data_sources.json`.

There is **no default location**. Omitting `--data-dir` is an error, not a
fallback — a script that silently guesses where data lives is a script that
silently reads the wrong data.

---

## Regenerating the figures

```bash
python figures/make_fig1_overview.py
python figures/make_fig2_atr_stratum.py
python figures/make_fig3_jaccard.py
```

Each writes a PDF (vector, for submission) and a PNG (for preview) into
`scripts/_out/figures/`. `--out DIR` puts them elsewhere.

The counts on the figures are read from the shipped data, not typed in, so a
figure cannot drift away from the table it belongs to. Two of the three are
verified against the versions in the paper:

| Figure | Check |
|---|---|
| Fig. 2 | text content matches the paper's PDF label for label, including the 4.8% / 2-of-42 pair |
| Fig. 3 | text content matches the paper's PDF label for label |
| Fig. 1 | a schematic, so there is no data to match; its three annotations (356 entries, 163 classes, 163 OAS) are read from `data/` and `taxonomy/` |

Figures are the one place where a visual difference is expected even when every
number agrees: fonts on the producing machine, and matplotlib version, both move
layout. Compare the printed numbers, not the pixels.

---

## What cannot be reproduced exactly

One source is recorded and consciously *not* pinned to an immutable snapshot.

**`PhantomSkill`** has changed upstream since the version used when this dataset
was assembled. The upstream serves a zip with no git history, so there is no
commit to return to:

| | Files | zip sha256 |
|---|---:|---|
| Snapshot used to build this dataset | 4,729 | `0d1ff639670001e382386740f1feae48683f3e4646361636ba09909eade5212b` |
| Current upstream | 357 | `cebc16b1e0c7a36b77ea09c119f5a6a889db4e6f025f2197681182e312b3234e` |

The current archive is a strict subset of the snapshot — 4,372 files were
removed, none added. `fetch_data.py` prints this comparison as a warning
whenever it touches the source, and verifies against the *current* hash because
that is the only thing a user can obtain.

The impact on the paper is bounded: this benchmark contributes **1 of the 100
events** in the event study (§VI-G).

Other sources that need an external copy rather than a download:

* **ATR rule index** — the 829-rule index (`822` effective) is an upstream
  artifact that is not redistributed here. Scripts that need it take its path on
  the command line.
* **Event benchmark corpora** — obtained by cloning at the pinned commit; the
  annotation records themselves are summarised in `../analysis/F_event_to_category.md`
  rather than shipped.

---

## Conventions

**No absolute paths.** Everything is resolved from the repository root, which
`_common.py` discovers from its own location. External data arrives on the
command line.

**No network, no models.** Aside from `fetch_data.py`, the scripts read files and
do arithmetic. A script that needs a model does not belong in this directory.

**One script, one paper section.** The name says which. Each script prints the
quantities the paper quotes and, where a figure exists, the values that go into
it.

**Verify before trusting.** For repository sources the pinned commit is
authoritative. For archive sources the sha256 is. A file that exists but hashes
differently is treated as absent, not as acceptable — a rolling URL can silently
start serving a newer version, and that should be a loud failure.

---

## Requirements

```bash
pip install -r requirements.txt
```

The analysis scripts need only the Python standard library. `requirements.txt`
lists the optional extras used for figure regeneration and for validating the
OAS documents against their schema.

---

## Related documents

* [`../docs/PAPER_MAPPING.md`](../docs/PAPER_MAPPING.md) — every paper claim mapped to the file that backs it.
* [`../analysis/README.md`](../analysis/README.md) — per-section analyses with the full tables the paper abbreviates.
* [`../data/README.md`](../data/README.md), [`../oas/README.md`](../oas/README.md), [`../rules/README.md`](../rules/README.md), [`../taxonomy/README.md`](../taxonomy/README.md) — per-directory field reference.
