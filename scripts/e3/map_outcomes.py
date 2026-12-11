#!/usr/bin/env python3
"""§VI-G — Exact key matching: can an event be traced to a class?

Each event's consensus four-tuple is compared against the classes. The test runs
in two steps, because the four dimensions do not carry equal weight: the
observation key (surface, mechanism, observation points) is what the taxonomy
clusters on, and effect was deliberately left out of that key.

Step 1 — the observation key.
    If exactly one class carries the event's (surface, mechanism,
    observation-point set), the event has found its class. If several do, the
    event is ``ambiguous``: the key does not single one out.

Step 2 — effect.
    A class that passed step 1 must also admit the event's effect. Effect is
    stored as a distribution over a class's members, so "admits" means the event's
    effect appears in that class's effect distribution.

    If the observation key matched but the effect did not, the event is
    ``ambiguous`` rather than unmapped. The key found a class, but that class's
    members do not carry this event's effect, so the class neither fits nor is
    absent: the effect dimension is doing work the key alone cannot. The paper
    counts these with the ambiguous bucket for exactly that reason, and the two
    buckets are reported separately so the distinction stays visible.

The four outcomes
-----------------
``resolved``    exactly one class matched the observation key and admits the effect
``ambiguous``   several classes shared the key, or one did but rejects the effect
``unmapped``    no class shares the observation key at all
``incomplete``  a dimension was left unfilled, so there was nothing to match

The dominant failure is ``unmapped``, and its cause is a schema collision rather
than annotator error: a class's observation-point set summarises *where its
members leave traces*, while an annotator records *where this one event left
traces*. Demanding equality between a class-level summary and a single-event
observation cannot hold in general. That is why this script reports the failure
mode rather than treating it as a labelling defect.

Run:
    python e3/map_outcomes.py --consensus PATH --consistency PATH

``--consistency`` is updated in place: its ``map_rate`` block is filled with the
outcome counts that ``s7_event_resolution.py --consistency`` reports.

This is the stage behind the 15.0% exact-match figure of §VI-G.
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


def class_effects(phi: dict) -> set[str]:
    """Every effect any member of the class carries.

    ``classes.jsonl`` stores effect as a distribution over the members rather
    than as one value, because effect was deliberately kept out of the
    clustering key: a class can hold members with different effects. A class
    therefore admits an event's effect when that effect appears anywhere in the
    distribution, not only when it is the largest bucket.
    """
    dist = phi.get("effect_distribution")
    if isinstance(dist, dict) and dist:
        return {k for k in dist}
    effect = phi.get("effect")
    if isinstance(effect, str):
        return {effect}
    if isinstance(effect, list):
        return set(effect)
    return set()


def observation_keys() -> dict[tuple, list[dict]]:
    """Group classes by the observation key the taxonomy clusters on."""
    keys: dict[tuple, list[dict]] = collections.defaultdict(list)
    for cls in C.read_jsonl(C.require(C.TAXONOMY_DIR / "classes.jsonl")):
        phi = cls.get("phi") or {}
        key = (
            phi.get("surface"),
            phi.get("mechanism"),
            tuple(sorted(phi.get("obspoints") or [])),
        )
        keys[key].append({"cluster_id": cls.get("cluster_id"),
                          "effects": class_effects(phi)})
    return keys


def observation_key_of(rec: dict) -> tuple:
    pts = rec.get("obspoints")
    if isinstance(pts, str):
        pts = [p for p in pts.replace("|", ",").split(",") if p.strip()]
    return (rec.get("surface"), rec.get("mechanism"), tuple(sorted(pts or [])))


def is_incomplete(rec: dict) -> bool:
    for dim in ("surface", "mechanism", "effect"):
        if rec.get(dim) in (None, "", EMPTY):
            return True
    pts = rec.get("obspoints")
    if not pts or (isinstance(pts, list) and EMPTY in pts):
        return True
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Exact-key match each event against the taxonomy.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--consensus", metavar="PATH", required=True,
                    help="Consensus event records from e3/build_consensus.py.")
    ap.add_argument("--consistency", metavar="PATH", default=None,
                    help="Consistency JSON to update in place with the outcome counts.")
    args = ap.parse_args(argv)

    events = C.read_jsonl(Path(args.consensus))
    keys = observation_keys()
    n_classes = sum(len(v) for v in keys.values())
    print(f"events  : {len(events)}")
    print(f"classes : {n_classes} over {len(keys)} observation keys")

    outcomes = collections.Counter()
    reasons = collections.Counter()
    for rec in events:
        if is_incomplete(rec):
            outcomes["incomplete"] += 1
            continue
        hits = keys.get(observation_key_of(rec)) or []
        if len(hits) > 1:
            outcomes["ambiguous"] += 1
            continue
        if not hits:
            outcomes["unmapped"] += 1
            eq = (rec.get("surface"), rec.get("mechanism"))
            if any((k[0], k[1]) == eq for k in keys):
                reasons["obspoints_mismatch"] += 1
            else:
                reasons["pair_missing"] += 1
            continue
        # Step 2: the single candidate must also admit the event's effect.
        if rec.get("effect") in hits[0]["effects"]:
            outcomes["resolved"] += 1
        else:
            outcomes["ambiguous"] += 1
            reasons["effect_not_in_class"] += 1

    n = len(events)
    C.section("Exact key matching")
    for key in ("resolved", "unmapped", "ambiguous", "incomplete"):
        print(f"  {key:<12s} {outcomes[key]:>4d}  ({C.pct(outcomes[key], n)})")
    rate = 100.0 * outcomes["resolved"] / n if n else 0.0
    print()
    print(f"  exact-match rate : {rate:.1f}%")

    if reasons:
        C.section("Why the unmapped events did not match")
        for key, count in sorted(reasons.items(), key=lambda kv: -kv[1]):
            print(f"  {key:<20s} {count:>4d}")
        print()
        print("  pair_missing means no class has that (surface, mechanism) at all:")
        print("  the sources describe the attack at a granularity the taxonomy does")
        print("  not carry. obspoints_mismatch means the pair exists but the")
        print("  observation-point sets differ, which is the schema collision this")
        print("  study is documenting rather than a labelling error.")

    if args.consistency:
        path = Path(args.consistency)
        if not path.exists():
            raise SystemExit(f"not found: {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        data["map_rate"] = {
            "resolved": outcomes["resolved"],
            "unmapped": outcomes["unmapped"],
            "ambiguous": outcomes["ambiguous"],
            "incomplete": outcomes["incomplete"],
            "strict_rate": round(rate, 1),
        }
        data["unmapped_reasons"] = dict(reasons)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        print()
        print(f"updated map_rate in {path}")

    print()
    print("Next:")
    print("  python e3/degraded_mapping.py --consensus PATH --out PATH")
    print("  python scripts/s7_event_resolution.py --consistency PATH --mapping PATH")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
