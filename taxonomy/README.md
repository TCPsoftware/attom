# `taxonomy/`

> A Chinese version of this file is at [`README.zh-CN.md`](README.zh-CN.md).

The taxonomy itself: the four-dimensional vocabulary, the 163 mechanism-equivalence classes, and the stable class-ID map.

- `dimensions_vocabulary.json` — value definitions and tie-breaking rules for the four dimensions: surface, mechanism, effect and observation points.
- `classes.jsonl` — 163 classes, one per line, each carrying its class name, class definition, a summary of member variation, and its four-dimensional key (`phi`).
- `class_id_map.json` — the mapping between the drafting label `ATI-C####` and the released ID (`ATI-` followed by surface, mechanism and observation-point codes).

The source entries that make up each class live in `data/decomposition.jsonl`, and the entry text they were built from lives in `data/entries.jsonl`.
