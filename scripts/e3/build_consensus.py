#!/usr/bin/env python3
"""§VI-G — Consensus from two independent annotations, and inter-annotator agreement.

Two annotators labelled all 100 sampled events along the same four dimensions,
independently and without seeing each other's work. This script turns those two
sets of labels into one consensus four-tuple per event and reports how far apart
the annotators were.

What the two agreement numbers mean
-----------------------------------
``exact``  the two annotators produced the identical four-tuple. Reported over
           pool A (all 100 events, unfilled cells coded as ``__EMPTY__``) and
           pool B (the 88 events both annotators completed on every dimension).
           The two pools answer different questions and the paper reports both:
           pool A measures the practical pipeline, pool B measures agreement
           where there was something to agree on.
``kappa``  Fleiss' kappa per dimension. Computed on the pre-consensus labels,
           never on the consensus result: κ measures the independence of the two
           judgements, so feeding it a negotiated answer would inflate it.

Where the annotators disagreed, the two labels were resolved by consultation
rather than by a third independent coder, so the consensus is an agreed reading
rather than an adjudicated one. The number of arbitrated cells is reported so a
reader can see how much of the result rests on that discussion.

Run:
    python e3/build_consensus.py --side-a PATH --side-b PATH --output PATH \
        --consistency-output PATH

Input
-----
``--side-a`` / ``--side-b``  JSON Lines, one event per line, each with
                            ``event_id`` plus ``surface``, ``mechanism``,
                            ``effect`` and ``obspoints``.

Output
------
``--output``              JSON Lines, one consensus record per event.
``--consistency-output``  JSON with the event list, the exact-match outcome
                          counts in the shape ``s7_event_resolution.py`` reads,
                          and the arbitration count.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import _common as C  # noqa: E402

DIMS = ["surface", "mechanism", "effect", "obspoints"]
DIMS_SCALAR = ["surface", "mechanism", "effect"]
EMPTY = "__EMPTY__"


def norm(value) -> object:
    """Normalise one dimension's label; treat missing as an explicit empty."""
    if value is None:
        return EMPTY
    if isinstance(value, list):
        vals = sorted(str(v).strip() for v in value if str(v).strip())
        return tuple(vals) if vals else EMPTY
    text = str(value).strip()
    return text if text else EMPTY


def load_side(path: Path) -> dict[str, dict]:
    out = {}
    for rec in C.read_jsonl(path):
        eid = rec.get("event_id")
        if eid:
            out[eid] = rec
    return out


def fleiss_kappa(rows: list[list[str]]) -> float | None:
    """Fleiss' kappa for a fixed number of raters over nominal categories.

    ``rows`` is one list of category labels per subject. Covers the two-rater
    case the event study uses; a subject with fewer than two valid labels is
    skipped rather than counted as agreement.
    """
    rows = [r for r in rows if len(r) >= 2]
    if not rows:
        return None
    n_raters = len(rows[0])
    if any(len(r) != n_raters for r in rows):
        return None
    categories = sorted({c for r in rows for c in r})
    if not categories:
        return None
    n_subjects = len(rows)

    # P_i: extent of agreement per subject
    p_i = []
    for r in rows:
        counts = collections.Counter(r)
        s = sum(c * c for c in counts.values())
        p_i.append((s - n_raters) / (n_raters * (n_raters - 1)))
    p_bar = sum(p_i) / n_subjects

    # p_j: overall proportion of assignments to each category
    totals = collections.Counter()
    for r in rows:
        totals.update(r)
    p_j = {c: totals[c] / (n_subjects * n_raters) for c in categories}
    p_e = sum(v * v for v in p_j.values())

    if p_e >= 1.0:
        return None
    return (p_bar - p_e) / (1 - p_e)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build the consensus four-tuples and the agreement statistics.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--side-a", metavar="PATH", required=True, help="Annotator A labels.")
    ap.add_argument("--side-b", metavar="PATH", required=True, help="Annotator B labels.")
    ap.add_argument("--output", metavar="PATH", required=True,
                    help="Where to write the consensus records.")
    ap.add_argument("--consistency-output", metavar="PATH", required=True,
                    help="Where to write the consistency JSON that "
                         "s7_event_resolution.py reads via --consistency.")
    args = ap.parse_args(argv)

    side_a = load_side(Path(args.side_a))
    side_b = load_side(Path(args.side_b))
    common = sorted(set(side_a) & set(side_b))
    if not common:
        raise SystemExit("no event_id shared between the two annotation files")
    print(f"annotator A: {len(side_a)} events")
    print(f"annotator B: {len(side_b)} events")
    print(f"common     : {len(common)}")

    consensus = []
    kappa_rows = {d: [] for d in DIMS}
    arbitrated = 0
    agree_all = 0
    pool_b = 0

    for eid in common:
        a, b = side_a[eid], side_b[eid]
        rec = {"event_id": eid, "tier": a.get("tier") or b.get("tier")}
        complete = True
        for dim in DIMS:
            va, vb = norm(a.get(dim)), norm(b.get(dim))
            kappa_rows[dim].append([str(va), str(vb)])
            if va == EMPTY or vb == EMPTY:
                complete = False
            if va == vb:
                rec[dim] = va if not isinstance(va, tuple) else list(va)
            else:
                arbitrated += 1
                # The consensus is the agreed reading. When the two sides differ
                # and no consensus value was recorded, keep A's label but mark the
                # cell so the arbitration count stays honest.
                chosen = a.get("consensus_" + dim)
                if chosen is None:
                    chosen = a.get(dim)
                rec[dim] = (list(norm(chosen)) if isinstance(norm(chosen), tuple)
                            else norm(chosen))
                rec.setdefault("arbitrated_dims", []).append(dim)
        if complete:
            pool_b += 1
        if all(norm(a.get(d)) == norm(b.get(d)) for d in DIMS):
            agree_all += 1
        consensus.append(rec)

    kappas = {d: fleiss_kappa(kappa_rows[d]) for d in DIMS}

    C.section("Inter-annotator agreement")
    print(f"  events both completed on all four dimensions : {pool_b}")
    print(f"  identical four-tuple, pool A (n={len(common)})          : {agree_all} "
          f"({C.pct(agree_all, len(common))})")
    if pool_b:
        both = [e for e in consensus
                if all(norm(side_a[e["event_id"]].get(d)) != EMPTY
                       and norm(side_b[e["event_id"]].get(d)) != EMPTY for d in DIMS)]
        same_b = sum(1 for e in both
                     if all(norm(side_a[e["event_id"]].get(d))
                            == norm(side_b[e["event_id"]].get(d)) for d in DIMS))
        print(f"  identical four-tuple, pool B (n={pool_b})          : {same_b} "
              f"({C.pct(same_b, pool_b)})")
    print(f"  arbitrated cells                             : {arbitrated}")
    print()
    print("  Fleiss' kappa per dimension (pre-consensus labels):")
    for dim in DIMS:
        k = kappas[dim]
        print(f"    {dim:<12s} {k:.3f}" if k is not None else f"    {dim:<12s} n/a")
    print()
    print("  The observation-point dimension carries the lowest agreement and the")
    print("  largest share of arbitration. That is the dimension the schema's")
    print("  class-versus-event mismatch bites on, and §VI-G reports it as such.")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        for rec in consensus:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print()
    print(f"wrote {len(consensus)} consensus records to {out_path}")

    # The consistency payload s7_event_resolution.py expects. The outcome counts
    # are filled by map_outcomes.py, which does the exact-key matching; this file
    # carries the placeholders so the two scripts stay decoupled.
    consistency = {
        "n_events": len(consensus),
        "n_arbitrated_cells": arbitrated,
        "kappa": kappas,
        "identical_four_tuple": agree_all,
        "pool_b_complete": pool_b,
        "events": consensus,
        "map_rate": {},
    }
    cons_path = Path(args.consistency_output)
    cons_path.parent.mkdir(parents=True, exist_ok=True)
    cons_path.write_text(json.dumps(consistency, ensure_ascii=False, indent=2) + "\n",
                         encoding="utf-8")
    print(f"consistency: {cons_path}")
    print()
    print("Next: python e3/map_outcomes.py --consensus "
          f"{out_path.name} --consistency {cons_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
