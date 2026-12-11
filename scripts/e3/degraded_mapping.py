#!/usr/bin/env python3
"""§VI-G — Degraded matching: nearest class by observation-point overlap.

Exact matching fails on most events, and the failure is a schema collision rather
than an annotation problem. Degraded matching asks the weaker, more useful
question: among the classes that share the event's (surface, mechanism) pair,
which one's observation-point set is closest, and how close is it?

The rule
--------
1. Keep the classes whose (surface, mechanism) matches the event's.
2. Score each by Jaccard similarity over observation-point sets.
3. Take the best.
4. If the best score is **tied**, leave the event unmapped rather than pick one.

The tie policy is deliberate and was ruled on explicitly. Breaking a tie by
preference would manufacture a resolution the evidence does not support, and six
events reach a tie, so the choice is visible in the reported rate.

Why this is called degraded and not accuracy
--------------------------------------------
The nearest class by observation-point overlap is a plausible neighbour, not a
verified answer. No gold standard exists for these 100 events, so the rate this
script produces must not be reported as accuracy. It is a ceiling on what a
schema-aware resolver could do, and the paper says so.

Run:
    python e3/degraded_mapping.py --consensus PATH --out PATH
    python e3/degraded_mapping.py --consensus PATH --out PATH --tie-policy report

``--out`` is in the shape ``s7_event_resolution.py --mapping`` reads.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import _common as C  # noqa: E402

EMPTY = "__EMPTY__"


def jaccard(a: set, b: set) -> float:
    if not a and not b:
        return 0.0
    union = a | b
    if not union:
        return 0.0
    return len(a & b) / len(union)


def load_classes() -> dict[tuple, list[dict]]:
    """Group classes by (surface, mechanism), the degraded rule's candidate pool."""
    pool: dict[tuple, list[dict]] = collections.defaultdict(list)
    for cls in C.read_jsonl(C.require(C.TAXONOMY_DIR / "classes.jsonl")):
        phi = cls.get("phi") or {}
        key = (phi.get("surface"), phi.get("mechanism"))
        pool[key].append({
            "cluster_id": cls.get("cluster_id"),
            "points": set(phi.get("obspoints") or []),
        })
    return pool


def event_points(rec: dict) -> set:
    pts = rec.get("obspoints")
    if isinstance(pts, str):
        pts = [p for p in pts.replace("|", ",").split(",") if p.strip()]
    return {p for p in (pts or []) if p and p != EMPTY}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Nearest-class matching over observation-point overlap.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--consensus", metavar="PATH", required=True,
                    help="Consensus event records from e3/build_consensus.py.")
    ap.add_argument("--out", metavar="PATH", required=True,
                    help="Where to write the mapping JSON.")
    ap.add_argument("--tie-policy", choices=("unmap", "report"), default="unmap",
                    help="On a tie: leave unmapped (default) or map to the first "
                         "and record the tie set.")
    args = ap.parse_args(argv)

    events = C.read_jsonl(Path(args.consensus))
    pool = load_classes()
    print(f"events  : {len(events)}")
    print(f"(surface, mechanism) pairs with classes: {len(pool)}")

    results = []
    layers = collections.Counter()
    ties = []
    reached = set()

    for rec in events:
        eid = rec.get("event_id")
        pair = (rec.get("surface"), rec.get("mechanism"))
        pts = event_points(rec)

        if not pair[0] or not pair[1] or pair[0] == EMPTY or pair[1] == EMPTY or not pts:
            layers["incomplete"] += 1
            results.append({"event_id": eid, "layer": "incomplete", "final_id": None})
            continue

        cands = pool.get(pair) or []
        if not cands:
            layers["pair_missing"] += 1
            results.append({"event_id": eid, "layer": "pair_missing", "final_id": None})
            continue
        if len(cands) == 1:
            chosen = cands[0]
            layers["single_class"] += 1
            reached.add(chosen["cluster_id"])
            results.append({
                "event_id": eid, "layer": "single_class",
                "final_id": chosen["cluster_id"], "max_jaccard": 1.0,
            })
            continue

        scored = [(jaccard(pts, c["points"]), c["cluster_id"]) for c in cands]
        scored.sort(key=lambda kv: (-kv[0], kv[1]))
        best = scored[0][0]
        if best == 0.0:
            layers["no_overlap"] += 1
            results.append({"event_id": eid, "layer": "no_overlap", "final_id": None})
            continue
        winners = [cid for score, cid in scored if score == best]
        if len(winners) > 1:
            ties.append({"event_id": eid, "tie_set": winners, "max_jaccard": best})
            if args.tie_policy == "report":
                layers["unique_winner"] += 1
                reached.add(winners[0])
                results.append({
                    "event_id": eid, "layer": "unique_winner",
                    "final_id": winners[0], "max_jaccard": best,
                    "tie_set": winners,
                })
            else:
                layers["tie_unmapped"] += 1
                results.append({
                    "event_id": eid, "layer": "tie_unmapped",
                    "final_id": None, "max_jaccard": best, "tie_set": winners,
                })
            continue

        layers["unique_winner"] += 1
        reached.add(winners[0])
        results.append({
            "event_id": eid, "layer": "unique_winner",
            "final_id": winners[0], "max_jaccard": best,
        })

    n = len(events)
    assigned = sum(1 for r in results if r.get("final_id"))
    C.section("Degraded nearest-neighbour matching")
    print(f"  rule        : jaccard_nearest")
    print(f"  tie policy  : {args.tie_policy}")
    print(f"  events      : {n}")
    print(f"  assigned    : {assigned}  ({C.pct(assigned, n)})")
    print(f"  unmapped    : {n - assigned}")
    print(f"  distinct classes reached : {len(reached)}")

    C.section("Why each event did or did not resolve")
    for layer, count in sorted(layers.items(), key=lambda kv: -kv[1]):
        print(f"  {layer:<18s} {count:>4d}")

    if ties:
        C.section("Ties")
        print(f"  events tied at the maximum Jaccard : {len(ties)}")
        print(f"  policy applied                     : {args.tie_policy}")
        print()
        print("  A tie means several classes are equally close, so the evidence does")
        print("  not choose among them. Mapping such an event would invent a")
        print("  resolution; leaving it unmapped is the defensible reading and is why")
        print("  the reported rate is a floor on this rule's reach.")

    payload = {
        "created": "recomputed",
        "rule": "jaccard_nearest",
        "tie_policy": args.tie_policy,
        "n_events": n,
        "layer_counts": dict(layers),
        "assigned_count": assigned,
        "assigned_rate": round(assigned / n, 4) if n else 0.0,
        "unmapped_count": n - assigned,
        "covered_categories": len(reached),
        "category_distribution": dict(collections.Counter(
            r["final_id"] for r in results if r.get("final_id"))),
        "events": results,
        "tie_unmapped_events": [t["event_id"] for t in ties]
        if args.tie_policy == "unmap" else [],
    }
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n",
                        encoding="utf-8")
    print()
    print(f"wrote {out_path}")
    print()
    print("This is a degraded rate, not accuracy: there is no gold standard for")
    print("these events. Report it as the reach of a schema-aware resolver.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
