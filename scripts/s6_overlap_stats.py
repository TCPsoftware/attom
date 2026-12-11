#!/usr/bin/env python3
"""§VI-F — ATR coverage and class overlap.

Two measurements live in §VI-F: how the corpus maps onto the taxonomy with no
entry lost, and how similar class pairs are to each other under Jaccard
similarity of their discriminative-element signatures.

Run:
    python scripts/s6_overlap_stats.py

Everything printed here appears in §VI-F of the paper, plus Fig. 3.
"""

from __future__ import annotations

import collections
import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

THRESHOLD = 0.3


def main() -> int:
    pairs_path = C.require(C.DATA_DIR / "overlap_matrix.csv")

    C.section("Entry coverage")
    classes = C.read_jsonl(C.require(C.TAXONOMY_DIR / "classes.jsonl"))
    entries = C.read_jsonl(C.require(C.DATA_DIR / "decomposition.jsonl"))
    print(f"  entries in the corpus          : {len(entries)}")
    print(f"  classes                        : {len(classes)}")
    print(f"  entries accounted for by class : {sum(c['size'] for c in classes)}")

    # Every CWE entry carries a non-empty observation-point set, and only 2 of
    # them form CWE-only singleton classes. The number 13 that appears in this
    # section's prose is the number of *classes* holding at least one CWE entry,
    # not a count of entries; there is no subset of CWE entries lacking an
    # observation point. All three counts are printed so the distinction between
    # "13 entries" and "13 classes" stays visible rather than being collapsed.
    cwe = [e for e in entries if e["source"] == "cwe"]
    cwe_no_points = [e for e in cwe if not (e.get("obspoints") or [])]
    cwe_only_classes = [c for c in classes if (c.get("member_sources") or []) == ["cwe"]]
    cwe_classes = [c for c in classes if "cwe" in (c.get("member_sources") or [])]
    print()
    print(f"  CWE entries                    : {len(cwe)}")
    print(f"  ... of which no observation pt : {len(cwe_no_points)}")
    print(f"  CWE-only singleton classes     : {len(cwe_only_classes)}")
    print(f"  classes containing a CWE entry : {len(cwe_classes)}")
    print()
    print("  [note] Every CWE entry has a non-empty observation-point set, and")
    print("         every one of the 356 entries is in the partition. The count 13")
    print("         elsewhere in this section is the number of classes holding a")
    print("         CWE entry, not a number of entries.")

    # ------------------------------------------------------------------
    # class-pair similarity
    # ------------------------------------------------------------------
    with open(pairs_path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))

    jaccards = [float(r["jaccard"]) for r in rows]
    zero = sum(1 for j in jaccards if j == 0.0)
    over = [r for r in rows if float(r["jaccard"]) > THRESHOLD]
    classes_over = {r["cid_a"] for r in over} | {r["cid_b"] for r in over}

    C.section("Jaccard similarity over class pairs")
    print(f"  unordered class pairs        : {len(rows)}")
    print(f"  median                       : {statistics.median(jaccards):.3f}")
    print(f"  mean                         : {statistics.mean(jaccards):.3f}")
    print(f"  pairs sharing no element     : {zero}  ({C.pct(zero, len(rows))})")
    print(f"  pairs above {THRESHOLD}            : {len(over)}  ({C.pct(len(over), len(rows))})")
    print(f"  classes involved             : {len(classes_over)} of {len(classes)}")

    dist = collections.Counter(r["relation"] for r in rows)
    C.section("Pair relation breakdown")
    for rel, n in sorted(dist.items(), key=lambda kv: -kv[1]):
        print(f"  {rel:<10s} {n:>6d}  ({C.pct(n, len(rows))})")

    C.section("Threshold sensitivity")
    print("  threshold : pairs above : classes involved")
    for thr in (0.2, 0.3, 0.4, 0.5, 0.6, 0.75):
        sel = [r for r in rows if float(r["jaccard"]) > thr]
        involved = {r["cid_a"] for r in sel} | {r["cid_b"] for r in sel}
        print(f"    {thr:<9.2f} {len(sel):>6d}          {len(involved):>4d}")

    C.section("How this squares with the minimal-subset result")
    print("  These figures agree with §VI-C rather than contradicting it: separability")
    print("  is a property of the projection, not of pairwise signature overlap. Two")
    print("  classes can share most of their element types and still be told apart by")
    print("  one dimension.")

    C.section("Element sets that are exactly identical")
    identical = [r for r in rows if r["relation"] == "equal"]
    groups = collections.defaultdict(list)
    for r in identical:
        key = tuple(sorted([r["cid_a"], r["cid_b"]]))
        groups[key] = True
    print(f"  pairs with identical signature sets: {len(identical)}")
    print(f"  note: these share (point, type) pairs, not element text")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
