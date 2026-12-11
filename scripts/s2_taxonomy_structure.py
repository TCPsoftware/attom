#!/usr/bin/env python3
"""§VI-B — Taxonomy structure.

Recomputes the shape of the partition: class sizes, how many classes are
singletons, how much of the corpus the multi-member classes absorb, and how the
discriminative elements distribute over observation points and element types.

Run:
    python scripts/s2_taxonomy_structure.py

Everything printed here appears in §VI-B of the paper.
"""

from __future__ import annotations

import collections
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402


def load_oas_elements() -> list[dict]:
    """Every element of every OAS document, flattened."""
    C.require(C.OAS_DIR, "the oas/ directory ships with this repository")
    out = []
    for doc in C.iter_json_dir(C.OAS_DIR, "ATI-C*.json"):
        for el in doc.get("elements") or []:
            out.append(el)
    return out


def main() -> int:
    classes = C.read_jsonl(C.require(C.TAXONOMY_DIR / "classes.jsonl"))

    C.section("Class size distribution")
    sizes = sorted(c["size"] for c in classes)
    buckets = collections.Counter(sizes)
    singletons = sum(1 for s in sizes if s == 1)
    multi = [s for s in sizes if s > 1]
    print(f"  classes            : {len(classes)}")
    print(f"  mean size          : {statistics.mean(sizes):.2f}")
    print(f"  max size           : {max(sizes)}")
    print(f"  singletons         : {singletons}")
    print(f"  multi-member       : {len(multi)}")
    print(f"  entries absorbed   : {sum(multi)}  ({C.pct(sum(multi), sum(sizes))})")
    print()
    print("  size : classes")
    for size in sorted(buckets):
        print(f"    {size:>2d} : {buckets[size]}")


    C.section("Cross-source classes")
    cross = [c for c in classes if (c.get("n_source") or 0) >= 2]
    cross_entries = sum(c["size"] for c in cross)
    print(f"  classes drawing on two or more sources : {len(cross)}")
    print(f"  entries they hold                      : {cross_entries}")

    C.section("Discriminative elements")
    elements = load_oas_elements()
    per_class = collections.Counter()
    for doc in C.iter_json_dir(C.OAS_DIR, "ATI-C*.json"):
        per_class[doc["category_id"]] = len(doc.get("elements") or [])
    counts = list(per_class.values())
    print(f"  total elements        : {len(elements)}")
    print(f"  per class             : {min(counts)} to {max(counts)}"
          f" (mean {statistics.mean(counts):.2f})")

    pairs = {(el.get("observability_point"), el.get("type")) for el in elements}
    possible = len(C.OBS_POINTS) * len(C.ELEMENT_TYPES)
    print(f"  distinct (point,type) : {len(pairs)} of {possible} possible combinations")

    # the paper also quotes 554 as the number of distinct (point, type) *pairs*
    # counted over classes rather than over the flat element list, i.e. the sum
    # of each class's own distinct pairs. Both readings are useful; print both.
    per_class_pairs = 0
    for doc in C.iter_json_dir(C.OAS_DIR, "ATI-C*.json"):
        local = {(el.get("observability_point"), el.get("type"))
                 for el in (doc.get("elements") or [])}
        per_class_pairs += len(local)
    print(f"  summed over classes   : {per_class_pairs} pairs")

    C.section("Element type distribution")
    types = collections.Counter(el.get("type") for el in elements)
    for tname in C.ELEMENT_TYPES:
        n = types.get(tname, 0)
        print(f"  {tname:<18s} {n:>4d}  ({C.pct(n, len(elements))})")

    C.section("Polarity distribution")
    polarity = collections.Counter(el.get("polarity") for el in elements)
    for pname, n in sorted(polarity.items(), key=lambda kv: -kv[1]):
        print(f"  {pname:<22s} {n:>4d}  ({C.pct(n, len(elements))})")

    C.section("Observation-point usage")
    points = collections.Counter(el.get("observability_point") for el in elements)
    for pname in C.OBS_POINTS:
        n = points.get(pname, 0)
        print(f"  {pname:<22s} {n:>4d}")

    unused = [p for p in C.OBS_POINTS if points.get(p, 0) == 0]
    if unused:
        print()
        print(f"  points with no elements: {', '.join(unused)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
