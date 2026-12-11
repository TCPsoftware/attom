# Reproducing the paper

Every number and figure in the paper, and the command that recomputes it.

Two things are worth saying before the instructions. **Nothing here needs a model
or an API key**: the outputs of the model-dependent stages are frozen in `data/`,
`oas/` and `taxonomy/`, and the scripts recompute the statistics downstream of
them. And **one dataset cannot be reproduced exactly** — see
[Known gaps](#known-gaps).

---

## Quick start

```bash
cd attom-repo

# no dependencies for the statistics
python scripts/s1_setup_stats.py

# figures need matplotlib
pip install -r scripts/requirements.txt
python scripts/figures/make_fig2_atr_stratum.py
```

Each script prints the quantities the paper quotes. None of them write anywhere
except `scripts/_out/`, which version control ignores.

---

## What is in the repository and what has to be fetched

`data/`, `oas/`, `taxonomy/` and `rules/` are committed: they are the artefacts the
results rest on. Two categories are not, and the scripts that need them take a
path:

| Not committed | Why | How to supply it |
|---|---|---|
| Upstream sources (ATLAS, CWE, AVID, ATD, OWASP ASI) | Large, and republished upstream | `scripts/fetch_data.py` — see [Obtaining the upstream data](../scripts/README.md#obtaining-the-upstream-data) |
| ATR rule index (829 rules) | An upstream artefact, not ours to redistribute | Fetch it upstream; pass `--atr-index` where needed |
| Event records and review records | Carry annotator notes and reviewer output | Summarised in `analysis/`; pass the files to `s7` / `s8` |

If you already have any of these, point the scripts at your copy with
`--data-dir`; nothing is copied or downloaded.

---

## Section by section

### §VI-A — Setup and data

```bash
python scripts/s1_setup_stats.py
```

| Output | Paper |
|---|---|
| entries per source: ATLAS 208, ATD 81, AVID 40, CWE 17, OWASP ASI 10, total 356 | §VI-A, Table II |
| ATLAS parent / child: 120 / 88 | §VI-A |
| decided by model majority 324, adjudicated by hand 32 (9.0%) | §VI-A |
| agreement: unanimous 28, majority 296, no_majority 32 | §VI-A see note |
| unobservable entries: 17 CWE, of which 13 excluded from the denominator | §VI-F — **not reproducible**, see gaps |

**Note on the agreement counts.** The paper says *97 entries (27.2%) unanimous on
all dimensions*; this script reports 28 (7.9%). Both are right, on different
calibres: 97 counts entries where the three *scalar* dimensions (surface,
mechanism, effect) were unanimous; the `agreement` column in
`data/decomposition.jsonl` also requires the observation-point set to be
unanimous, which is the stricter four-dimension reading. `data/README.md` records
both.

### §VI-B — Taxonomy structure

```bash
python scripts/s2_taxonomy_structure.py
```

| Output | Paper |
|---|---|
| 163 classes, mean size 2.18, max 13 | §VI-B |
| 105 singletons, 58 multi-member absorbing 251 entries (70.5%) | §VI-B |
| 31 classes drawing on two or more sources, holding 161 entries | §VI-B |
| 951 discriminative elements, 2–12 per class | §VI-B |
| 554 pairs summed over classes; 39 of 55 (point, type) combinations used | §VI-B |
| element types 363 / 374 / 179 / 18 / 17; polarity 745 / 206 | §IV, §VI-B |

**Two counts, two readings.** `39 of 55` is the number of distinct
(observation-point, element-type) combinations across the whole element list.
`554` is the sum of each class's own distinct pairs. The paper quotes both
because they answer different questions — coverage of the type space versus work
per class.

### §VI-C — Minimal discriminating dimension subsets

```bash
python scripts/s3_minimal_subsets.py
```

| Output | Paper |
|---|---|
| 29 classes on one dimension (17.8%), 80 on two (49.1%), 54 on three (33.1%) | §VI-C |
| 109 / 163 = 66.9% separate on at most two dimensions | §VI-C |
| 0 classes need more than three | §VI-C |

**Why the comparison is set-valued.** A class occupies a *set* of values on a
dimension, one per member entry; two classes separate on a subset when those
sets are **disjoint**. Comparing single projected tuples over-counts
separability, because a class whose members span several values would look like
it occupies only one of them. Getting this wrong turns 66.9% into 73.0%.

### §VI-D — Relationship to ATD and ATR

```bash
python scripts/s4_atd_atr_relation.py
```

| Output | Paper |
|---|---|
| differentiation index 0.693 = 113/163 | §VI-D |
| 50 equivalent, 12 refined, 42 extended, 59 reorganized | §VI-D |
| 81 ATD techniques referenced, median 11 classes, max 26, none confined to one | §VI-D |
| ATR covers 31 of 163 (19.0%) | §VI-D |
| by stratum: equivalent 4/50 (8.0%), refined 1/12 (8.3%), extended 2/42 (4.8%), reorganized 24/59 (40.7%) | §VI-D, Fig. 2 |

The script also prints two confound checks the paper discusses but does not
tabulate: mean class size per stratum, and coverage restricted to singleton
classes. Both are worth looking at before trusting the stratified comparison.

### §VI-E — Compilation

```bash
python scripts/s5_compilation_stats.py
```

| Output | Paper |
|---|---|
| 163 skeletons, `compile_status: skeleton` throughout | §VI-E |
| 163 OAS documents ⇄ 163 skeletons, no orphans either way | §VI-E |
| 807 conditions total, 2–12 per skeleton | §VI-E |
| 807 of 807 condition values are `TODO_` placeholders | §VI-E |
| five reasons a skeleton still needs a human, 130 / 129 / 127 / 99 / 12 | §VI-E |

**Not reproducible here.** The paper's thirteen detection fields, the dominant
counts (content 409, user_input 244, tool_response 184) and *trace reachable via
`trace.*` in five rules* are properties of the upstream ATR rule index. Supply
that index and the tallies can be recomputed; `analysis/D_compilation.md` holds
the full table.

### §VI-F — Coverage and class overlap

```bash
python scripts/s6_overlap_stats.py
```

| Output | Paper |
|---|---|
| 356 entries, all accounted for; 163 classes | §VI-F |
| 13,203 unordered class pairs | §VI-F |
| median Jaccard 0.167, mean 0.172 | §VI-F |
| 5,078 pairs (38.5%) share no element | §VI-F |
| 2,732 pairs (20.7%) above the 0.3 threshold, involving 162 classes | §VI-F, Fig. 3 |

### §VI-G — Event-to-category resolution

```bash
python scripts/s7_event_resolution.py --consistency PATH --mapping PATH
```

The two record files are not committed. Without them the script exits and points
at `analysis/F_event_to_category.md`.

| Output | Paper |
|---|---|
| 100 events, 109 arbitrated cells | §VI-G |
| exact match resolved 15 (15.0%) | §VI-G |
| unresolved 85: unmapped 79, ambiguous 5, incomplete 1 | §VI-G |
| degraded nearest-neighbour rule: 86 assigned (86.0%) over 27 classes | §VI-G |

### §VI-H — Multi-round construction

```bash
python scripts/s8_multi_round.py --manifest PATH
```

| Output | Paper |
|---|---|
| round approvals 16 / 72 / 26 / 12 / 8 | §VI-H |
| cumulative 134 of 163 (82.2%) | §VI-H |
| 29 never approved | §VI-H |

---

## Figures

```bash
python scripts/figures/make_fig1_overview.py
python scripts/figures/make_fig2_atr_stratum.py
python scripts/figures/make_fig3_jaccard.py
```

PDF and PNG land in `scripts/_out/figures/`. Figures 2 and 3 reproduce the
paper's PDF label for label; Figure 1 is a schematic, and the three numbers on it
are read from the data. Expect small visual differences from the published
figures — fonts and matplotlib versions move layout. Compare the printed numbers,
not the pixels.

---

## Obtaining the upstream data

Five sources plus a rule repository, published through three different
mechanisms. `scripts/data_sources.json` records each one's commit and per-file
hash.

```bash
# what do I have already?
python scripts/fetch_data.py --data-dir ./data --status

# fetch what is missing (network access is opt-in)
python scripts/fetch_data.py --data-dir ./data --all --allow-download

# verify a copy you already have, offline
python scripts/fetch_data.py --data-dir /path/to/yours --verify-only
```

Repository sources are checked out at a recorded **commit**, not a tag, and the
resulting `HEAD` is compared character by character. Archive sources are checked
against a sha256. There is no default `--data-dir`: a script that guesses where
data lives is a script that reads the wrong data.

---

## Known gaps

**One dataset cannot be reproduced exactly.** The `PhantomSkill` archive has
changed upstream since the version used to build this dataset, and the upstream
serves no git history, so there is no commit to return to:

| | Files | zip sha256 |
|---|---:|---|
| Snapshot used here | 4,729 | `0d1ff639…` |
| Current upstream | 357 | `cebc16b1…` |

The current archive is a strict subset — 4,372 files removed, none added.
`fetch_data.py` prints this comparison whenever it touches the source. The impact
is bounded: that benchmark contributes 1 of the 100 events in §VI-G.

**Two further figures are not derivable from the shipped files:**

- The `343` observability denominator in §VI-F. The paper describes it as 356
  minus 13 CWE entries with no agent-side observable surface, but all 17 CWE
  entries in `data/decomposition.jsonl` carry a non-empty observation-point set.
  What the number 13 actually counts is the **classes** holding at least one CWE
  entry, not CWE entries; `scripts/s6_overlap_stats.py` prints that count
  alongside the others so the mismatch stays visible. Every entry is still in the
  partition; only the denominator was misdescribed.
- The `97` unanimous count in §VI-A, for the calibre reason given above.

**One stage needs a file the decomposition data does not carry.** The
class-semantics stage (`scripts/s3b_class_semantics.py`) needs each entry's
`definition` text, and `data/decomposition.jsonl` holds only the decomposition —
it carries `name` but no `definition`. That gap is closed by
`data/entries.jsonl`, which ships here and carries all 356 entries with their
definitions. So the chain does run from this repository alone:

```bash
# the entry table is in the repo; rebuild it from the five sources to verify
python scripts/s1a_build_entries.py --sources <five-source-dir> --check data/entries.jsonl
# -> 356/356 identical

# class semantics: 105 of 163 classes reproduce with no model at all
python scripts/s3b_class_semantics.py --entries data/entries.jsonl
# -> 105/105 single-member names and definitions byte for byte
```

Both `--clusters` and `--entries` default to shipped files
(`taxonomy/classes.jsonl` and `data/entries.jsonl`), so neither needs to be
supplied. `taxonomy/classes.jsonl` already carries the `cluster_id` and
`member_ids` the stage reads, which is why it doubles as the clustering input.

The remaining 58 classes were drafted by a model and will not reproduce; that is
the model-dependent half and is flagged in the output as `pending`.

---

**Model-dependent stages are not re-run.** Their outputs are frozen. Re-running
any of them would produce different numbers, because the models are sampled and
may have been updated. The ability to re-run is provided anyway, behind an
explicit flag — see
[Re-running the model-dependent stages](../scripts/README.md#re-running-the-model-dependent-stages).

---

## How the released text relates to its upstream sources

Three normalisations sit between the upstream data and what this repository
ships. None changes meaning, but each changes bytes, so a reader comparing the
two needs to know they exist.

**Prose.** ATLAS, ATD, AVID and CWE definitions carry Markdown link syntax
upstream, such as `[Reconnaissance](/tactics/AML.TA0002)`. The released text
keeps the label and drops the target, and collapses runs of spaces. The rule is
reconstructible and verifies: `scripts/s1a_build_entries.py` applies it and
`data/entries.jsonl` **is** its output, so the transformation is visible in the
shipped data rather than only described here.

**Lifted sentences.** OWASP ASI publishes no per-entry definition, so each class
built on it takes one sentence from the official page and prefixes it with
`(OWASP ASI official page sentence; this entry has no per-entry definition)`.
Lifting prose out of HTML leaves artefacts — a space before clause punctuation, a
space inside the parentheses holding the identifier, an en dash used as a hyphen,
`e.g` without its period — all normalised. The prefix is what makes such a class
auditable rather than silently implying the text is a definition.

**Field set.** Released `classes.jsonl` carries no model identifier and no
per-model vote record; those document how a judgement was reached rather than what
it is. `docs/PAPER_MAPPING.md` lists every field deliberately left out and where
its resulting numbers appear.

---

## Where the details live

| You want | Go to |
|---|---|
| Which file backs which claim | `docs/PAPER_MAPPING.md` |
| The full tables behind each section | `analysis/` — start at `analysis/README.md` |
| Field-by-field data reference | the `README.md` in each data directory |
| Pinning manifest for upstream sources | `scripts/data_sources.json` |
