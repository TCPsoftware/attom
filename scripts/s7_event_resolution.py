#!/usr/bin/env python3
"""§VI-G — Event-to-category resolution.

A taxonomy is only usable if a concrete incident can be traced to a class. This
script reports how well that step worked: how many of the 100 annotated events
resolved to a class by exact key match, how many the degraded nearest-neighbour
rule recovered, and how the failures break down.

Data provenance
---------------
The event annotations are **not shipped in this repository**. The events are
drawn from public benchmarks (InjecAgent, MCPTox, SafeClawArena, AgentHazard,
Agent-SafetyBench, AgentHarm, OS-Harm, AgentTrap, MalSkillBench, PhantomSkill)
plus events annotated against the ATR corpus, and the annotation records
themselves carry annotator working notes. `../analysis/F_event_to_category.md`
reports the results; supply the two record files below to recompute them.

Expected inputs (JSON, produced by the event-study pipeline):

``consistency.json``
    Per-event consensus four-tuples plus the exact-match outcome counts.
    Keys used: ``events`` (list), ``map_rate`` (dict with resolved / unmapped /
    ambiguous / incomplete / strict_rate), ``n_arbitrated_cells``.

``mapping.json``
    Per-event degraded nearest-neighbour assignment.
    Keys used: ``events`` (list with ``layer``), ``layer_counts``,
    ``assigned_count``, ``assigned_rate``, ``covered_categories``, ``n_events``.

Run:
    python scripts/s7_event_resolution.py --consistency PATH --mapping PATH

Everything printed here appears in §VI-G of the paper.
"""

from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402


def load(path: Path) -> dict:
    import json

    if not path.exists():
        raise SystemExit(
            f"not found: {path}\n"
            "  The event-study record files are not part of this repository.\n"
            "  See ../analysis/F_event_to_category.md for the reported results, and\n"
            "  pass --consistency / --mapping to point at your own copies."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Recompute the event-to-category resolution figures of §VI-G.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--consistency", metavar="PATH",
                    help="Consensus four-tuples and exact-match outcome counts.")
    ap.add_argument("--mapping", metavar="PATH",
                    help="Degraded nearest-neighbour assignment records.")
    args = ap.parse_args(argv)

    if not args.consistency and not args.mapping:
        ap.error(
            "supply at least one of --consistency / --mapping; the event records "
            "are not shipped with this repository"
        )

    if args.consistency:
        cons = load(Path(args.consistency))
        C.section("Exact key matching")
        n_events = cons.get("n_events") or len(cons.get("events") or [])
        rate = cons.get("map_rate") or {}
        print(f"  events annotated            : {n_events}")
        print(f"  arbitrated cells            : {cons.get('n_arbitrated_cells')}")
        print()
        for key in ("resolved", "unmapped", "ambiguous", "incomplete"):
            if key in rate:
                print(f"  {key:<26s} {rate[key]:>4d}")
        if "strict_rate" in rate:
            print()
            print(f"  exact-match rate            : {rate['strict_rate']}%")

        resolved = rate.get("resolved", 0)
        unresolved = n_events - resolved
        if unresolved:
            C.section("Failure breakdown")
            print(f"  unresolved events           : {unresolved}")
            for key in ("unmapped", "ambiguous", "incomplete"):
                if key in rate:
                    print(f"    {key:<22s} {rate[key]:>4d}  "
                          f"({C.pct(rate[key], unresolved)} of unresolved)")

        C.section("Why the failure mode is a schema problem, not an annotator problem")
        print("  The dominant bucket is 'unmapped': no class carries that key at all.")
        print("  The cause is a vocabulary collision. In the class definition, obspoints")
        print("  summarises where the members of that class leave traces; an annotator")
        print("  records where this one event left traces. Demanding equality between a")
        print("  class-level summary and a single-event observation cannot hold in")
        print("  general, so the fix is a schema change rather than more labelling.")

    if args.mapping:
        m = load(Path(args.mapping))
        C.section("Degraded nearest-neighbour matching")
        n = m.get("n_events") or len(m.get("events") or [])
        assigned = m.get("assigned_count")
        print(f"  rule                        : {m.get('rule', 'jaccard_nearest')}")
        print(f"  tie policy                  : {m.get('tie_policy', 'unmap')}")
        print(f"  events                      : {n}")
        if assigned is not None:
            print(f"  assigned                    : {assigned}  "
                  f"({C.pct(assigned, n)})")
        if m.get("unmapped_count") is not None:
            print(f"  unmapped                    : {m['unmapped_count']}")
        if m.get("covered_categories") is not None:
            print(f"  distinct classes reached    : {m['covered_categories']}")
        if m.get("assigned_rate") is not None:
            print(f"  reported rate               : "
                  f"{m['assigned_rate'] * 100:.1f}%")

        layers = m.get("layer_counts") or {}
        if layers:
            C.section("Why each event did or did not resolve")
            for layer, count in sorted(layers.items(), key=lambda kv: -kv[1]):
                print(f"  {layer:<18s} {count:>4d}")

        C.section("Caveat on the degraded rate")
        print("  This is reported as a degraded rate only. It was not validated against")
        print("  a gold standard, and it must not be read as accuracy: the nearest class")
        print("  by observation-point overlap is a plausible neighbour, not a verified")
        print("  answer.")

    if args.consistency and args.mapping:
        C.section("Relation between the two numbers")
        rate = (load(Path(args.consistency)).get("map_rate") or {}).get("strict_rate")
        m = load(Path(args.mapping))
        if rate is not None and m.get("assigned_rate") is not None:
            print(f"  exact match    : {rate}%")
            print(f"  degraded rule  : {m['assigned_rate'] * 100:.1f}%")
            print()
            print("  The gap between them measures how much of the failure comes from the")
            print("  observation-point key specifically, rather than from the other three")
            print("  dimensions. It is not evidence about the taxonomy's discriminative")
            print("  power.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
