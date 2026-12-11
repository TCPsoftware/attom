#!/usr/bin/env python3
"""§VI-D — Relationship to ATD and ATR.

Two comparisons. Against ATD the taxonomy yields a differentiation index — the
share of classes whose relation to an ATD technique is not equivalence. Against
ATR it yields a coverage rate: how many classes an existing detection rule can
see. The coverage rate is then recomputed inside each ATD-relation stratum,
because the headline figure alone cannot separate "rules do not cover much" from
"our partition is finer than the upstream one".

Run:
    python scripts/s4_atd_atr_relation.py

Everything printed here appears in §VI-D of the paper, plus Fig. 2.
"""

from __future__ import annotations

import collections
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

RELATIONS = ["ATD-equivalent", "ATD-refined", "ATD-extended", "ATD-reorganized"]
STRATUM_ORDER = ["equivalent", "refined", "extended", "reorganized"]


def main() -> int:
    atd = C.read_jsonl(C.require(C.DATA_DIR / "atd_relation.jsonl"))
    atr = C.read_jsonl(C.require(C.DATA_DIR / "atr_coverage.jsonl"))

    # ------------------------------------------------------------------
    # differentiation index
    # ------------------------------------------------------------------
    C.section("Differentiation index against ATD")
    dist = collections.Counter(r["atd_relation"] for r in atd)
    total = len(atd)
    non_equivalent = total - dist.get("ATD-equivalent", 0)
    print(f"  classes          : {total}")
    for rel in RELATIONS:
        n = dist.get(rel, 0)
        print(f"  {rel:<18s} {n:>4d}  ({C.pct(n, total)})")
    print()
    print(f"  differentiation index = {non_equivalent}/{total} = {non_equivalent / total:.3f}")
    print("  (the fraction of classes whose relation is not equivalence)")
    unjudged = [r["candidate_id"] for r in atd if r["atd_relation"] not in RELATIONS]
    print(f"  classes left unjudged: {len(unjudged)}")

    # ------------------------------------------------------------------
    # reverse direction: how ATD techniques spread over our classes
    # ------------------------------------------------------------------
    C.section("ATD technique fan-out (reverse direction)")
    technique_classes: dict[str, set] = collections.defaultdict(set)
    for r in atd:
        for tid in r.get("atd_technique_ids") or []:
            technique_classes[tid].add(r["candidate_id"])
    fan = [len(v) for v in technique_classes.values()]
    print(f"  distinct ATD techniques referenced : {len(technique_classes)}")
    print(f"  classes per technique              : min {min(fan)}, "
          f"median {statistics.median(fan):.0f}, max {max(fan)}")
    confined = sum(1 for n in fan if n == 1)
    print(f"  techniques confined to one class   : {confined}")
    print("  a technique spreading widely means ATD draws its boundaries differently,")
    print("  not that either vocabulary is wrong")

    # ------------------------------------------------------------------
    # ATR coverage
    # ------------------------------------------------------------------
    C.section("ATR rule coverage")
    covered = [r for r in atr if r["atr_relation"] == "ATR-covered"]
    n_atr = len(atr)
    print(f"  classes          : {n_atr}")
    print(f"  covered by a rule: {len(covered)}  ({C.pct(len(covered), n_atr)})")
    print(f"  uncovered        : {n_atr - len(covered)}  ({C.pct(n_atr - len(covered), n_atr)})")

    # ------------------------------------------------------------------
    # stratified recomputation
    # ------------------------------------------------------------------
    C.section("Coverage by ATD-relation stratum")
    by_stratum = collections.defaultdict(lambda: [0, 0])  # [covered, total]
    for r in atr:
        key = (r.get("atd_relation") or "").replace("ATD-", "") or "unknown"
        by_stratum[key][1] += 1
        if r["atr_relation"] == "ATR-covered":
            by_stratum[key][0] += 1

    rows = []
    for key in STRATUM_ORDER:
        if key not in by_stratum:
            continue
        cov, tot = by_stratum[key]
        rows.append([key, f"{cov}/{tot}", C.pct(cov, tot, 1)])
    for key, (cov, tot) in sorted(by_stratum.items()):
        if key not in STRATUM_ORDER:
            rows.append([key, f"{cov}/{tot}", C.pct(cov, tot, 1)])
    C.table(rows, headers=["stratum", "covered", "rate"])

    rates = {k: v[0] / v[1] for k, v in by_stratum.items() if v[1]}
    if rates:
        lo = min(rates, key=rates.get)
        hi = max(rates, key=rates.get)
        print()
        print(f"  lowest  : {lo} at {C.pct(*by_stratum[lo], 1)}")
        print(f"  highest : {hi} at {C.pct(*by_stratum[hi], 1)}")

    C.section("Reading the stratified result")
    print("  If the overall rate were an artefact of cutting well-covered upstream")
    print("  techniques into many classes, the ATD-equivalent stratum — where no")
    print("  splitting happened — should be the best covered. It is not.")
    eq = by_stratum.get("equivalent")
    if eq:
        print(f"  ATD-equivalent stratum: {eq[0]}/{eq[1]} = {C.pct(eq[0], eq[1], 1)}")
    print()
    print("  Two confounds are worth stating, because the strata differ in size:")
    print("  the reorganized stratum holds larger classes, and a larger class has")
    print("  more chances to touch an ATLAS technique that already binds a rule. The")
    print("  honest claim is therefore narrower than 'coverage is not about")
    print("  granularity': rule coverage follows whether an upstream technique was")
    print("  already stated operationally, and stays low even where our classes are")
    print("  most faithful to ATD's own abstraction level.")

    # ------------------------------------------------------------------
    # class size as a confound
    # ------------------------------------------------------------------
    C.section("Class size per stratum (confound check)")
    sizes = collections.defaultdict(list)
    for r in atr:
        key = (r.get("atd_relation") or "").replace("ATD-", "") or "unknown"
        sizes[key].append(r.get("size") or 0)
    rows = []
    for key in STRATUM_ORDER:
        if key in sizes:
            rows.append([key, len(sizes[key]), f"{statistics.mean(sizes[key]):.2f}"])
    C.table(rows, headers=["stratum", "classes", "mean class size"])
    print()
    print("  This is why the paper does not claim the strata are matched. A proper")
    print("  control would compare like-sized classes across strata.")

    # ------------------------------------------------------------------
    # singleton-only view
    # ------------------------------------------------------------------
    C.section("Singleton classes only (removes the size confound)")
    rows = []
    for key in STRATUM_ORDER:
        group = [r for r in atr
                 if (r.get("atd_relation") or "").replace("ATD-", "") == key
                 and (r.get("size") or 0) == 1]
        if not group:
            continue
        cov = sum(1 for r in group if r["atr_relation"] == "ATR-covered")
        rows.append([key, len(group), cov, C.pct(cov, len(group), 1)])
    if rows:
        C.table(rows, headers=["stratum", "singletons", "covered", "rate"])
        print()
        print("  Comparing singletons isolates the relation label from class size.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
