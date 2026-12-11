#!/usr/bin/env python3
"""§VI-C — Minimal discriminating dimension subsets.

For each class, find the smallest subset of the four dimensions on which the
class is separable from every other class. The paper reports how many classes
need at most two dimensions.

The comparison is **set-valued on both sides**. A class occupies a *set* of
values on the chosen dimensions, one per member entry; two classes are separable
on that subset when their value sets are **disjoint**. Comparing single projected
tuples instead would over-count separability, because a class with members
spanning several values would look like it occupies only one of them.

Note the naive formulation — intersecting set differences against all other
classes — performs no minimisation here: distinct classes are already disjoint on
the observation key by construction, so the intersection just returns each
class's own features. The search below is therefore exhaustive over the fifteen
non-empty subsets of the four dimensions.

Run:
    python scripts/s3_minimal_subsets.py

Everything printed here appears in §VI-C of the paper.
"""

from __future__ import annotations

import collections
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402


def proj(entry: dict, dims: tuple[str, ...]) -> tuple:
    """Project one entry onto ``dims``, in a hashable form."""
    values = []
    for dim in dims:
        if dim == "obspoints":
            values.append(tuple(sorted(entry.get("obspoints") or [])))
        else:
            values.append(entry.get(dim))
    return tuple(values)


def value_set(members: list[dict], dims: tuple[str, ...]) -> frozenset:
    """The set of values a class occupies on ``dims``, one per member entry."""
    return frozenset(proj(m, dims) for m in members)


def main() -> int:
    classes = C.read_jsonl(C.require(C.TAXONOMY_DIR / "classes.jsonl"))
    entries = C.read_jsonl(C.require(C.DATA_DIR / "decomposition.jsonl"))

    # map each class to its member entries. Class membership is recorded as
    # upstream ids (``source_id``, e.g. ATD-T0029), not as the composite entry
    # key (``sample_id``, e.g. atd::ATD-T0029), so index by source_id.
    entry_by_source = {e["source_id"]: e for e in entries}
    by_class = {}
    for c in classes:
        cid = c["cluster_id"]
        found = [entry_by_source[sid] for sid in (c.get("member_ids") or [])
                 if sid in entry_by_source]
        if len(found) != c["size"]:
            raise SystemExit(
                f"{cid}: {len(found)} member entries recoverable, expected {c['size']}"
            )
        by_class[cid] = found

    ids = [c["cluster_id"] for c in classes]
    members = by_class

    # every non-empty subset of the four dimensions, smallest first
    subsets = []
    for r in range(1, len(C.DIMENSIONS) + 1):
        subsets.extend(itertools.combinations(C.DIMENSIONS, r))

    C.section("Search space")
    print(f"  dimensions                   : {', '.join(C.DIMENSIONS)}")
    print(f"  non-empty subsets of a 4-set : {len(subsets)}")
    print(f"  classes                      : {len(ids)}")
    print(f"  entries                      : {len(entries)}")

    # precompute every class's value set on every subset
    V = {cid: {dims: value_set(members[cid], dims) for dims in subsets} for cid in ids}

    minimal: dict[str, tuple | None] = {}
    for cid in ids:
        for dims in subsets:
            mine = V[cid][dims]
            if all(not (mine & V[other][dims]) for other in ids if other != cid):
                minimal[cid] = dims
                break
        else:
            minimal[cid] = None

    unresolved = [cid for cid, d in minimal.items() if d is None]
    if unresolved:
        print()
        print(f"  [warn] {len(unresolved)} class(es) not separable by any subset: {unresolved[:5]}")

    C.section("Minimal subset sizes")
    sizes = collections.Counter(len(d) for d in minimal.values() if d)
    for k in sorted(sizes):
        print(f"  {k} dimension(s): {sizes[k]:>3d} classes  ({C.pct(sizes[k], len(ids))})")

    at_most_two = sum(n for k, n in sizes.items() if k <= 2)
    print()
    print(f"  at most two dimensions: {at_most_two}/{len(ids)} = {C.pct(at_most_two, len(ids))}")

    C.section("Why the bound is 3, not 4")
    print("  The observation key (surface, mechanism, obspoints) separates by construction,")
    print("  and it has three dimensions, so every class has a minimum of at most three.")
    print("  The informative quantity is how small a minimum can be, not whether one exists.")
    over_three = [cid for cid, d in minimal.items() if d and len(d) > 3]
    print(f"  classes needing more than three dimensions: {len(over_three)}")

    C.section("Which dimension carries the separation")
    first_dim = collections.Counter(minimal[cid][0] for cid in ids if minimal[cid])
    for dim in C.DIMENSIONS:
        print(f"  {dim:<12s} {first_dim.get(dim, 0):>3d}")

    C.section("Worked example")
    example = ids[0]
    print(f"  {example}: {len(members[example])} member entry/entries")
    print(f"  minimal subset: {minimal[example]}")
    for dims in [minimal[example]]:
        print(f"  value set on {dims}: {sorted(map(str, V[example][dims]))}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
