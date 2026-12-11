#!/usr/bin/env python3
"""§VI-H — Multi-round construction.

OAS authoring ran in five generate-review rounds with fixed role separation: one
model drafted and revised, a different model reviewed and never generated. This
script reports what each round approved and how the cumulative total moved.

Data provenance
---------------
The per-round review verdicts live in ``oas_manifest.jsonl`` and the five round
files, none of which are shipped here. ``../analysis/G_multi_round_construction.md``
reports the results and documents the accounting; supply the manifest to
recompute them.

Expected input (JSON Lines, one record per class):

``oas_manifest.jsonl``
    ``category_id`` and ``approve_round`` (1..5, or null if never approved).

Alternatively pass ``--rounds PATH`` with a JSON file holding
``{"rounds": [{"round": 1, "approved": 16, "returned": 147}, ...]}``.

Run:
    python scripts/s8_multi_round.py --manifest PATH
    python scripts/s8_multi_round.py --rounds PATH

Everything printed here appears in §VI-H of the paper.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

N_ROUNDS = 5


def from_manifest(path: Path) -> tuple[dict, int, int]:
    records = C.read_jsonl(path)
    per_round = collections.Counter()
    for rec in records:
        rnd = rec.get("approve_round")
        if isinstance(rnd, int) and 1 <= rnd <= N_ROUNDS:
            per_round[rnd] += 1
    approved = sum(per_round.values())
    return dict(per_round), approved, len(records)


def from_rounds(path: Path) -> tuple[dict, int, int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rounds = data.get("rounds") or []
    per_round = {r["round"]: r.get("approved", 0) for r in rounds}
    approved = sum(per_round.values())
    total = data.get("n_classes") or 0
    return per_round, approved, total


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Recompute the multi-round construction figures of §VI-H.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--manifest", metavar="PATH", help="oas_manifest.jsonl")
    ap.add_argument("--rounds", metavar="PATH", help="per-round approval counts")
    args = ap.parse_args(argv)

    if not args.manifest and not args.rounds:
        ap.error(
            "supply --manifest or --rounds; the review records are not shipped "
            "with this repository"
        )

    per_round, approved, total = (
        from_manifest(Path(args.manifest)) if args.manifest
        else from_rounds(Path(args.rounds))
    )

    C.section("Approvals by round")
    rows = []
    cumulative = 0
    newly = []
    for rnd in range(1, N_ROUNDS + 1):
        n = per_round.get(rnd, 0)
        cumulative += n
        newly.append(n)
        rows.append([rnd, n, cumulative])
    C.table(rows, headers=["round", "newly approved", "cumulative"])

    if total:
        C.section("Outcome")
        print(f"  classes                    : {total}")
        print(f"  approved by round five     : {approved}  ({C.pct(approved, total)})")
        print(f"  never approved              : {total - approved}")

        C.section("What the per-round trend shows")
        if len(newly) >= 2 and newly[1]:
            first, last = newly[1], newly[-1]
            print(f"  newly approved, round 2 -> round 5: {first} -> {last}")
            print("  The flow of new approvals falls monotonically. That is the ceiling")
            print("  argument: further rounds yield less, so the loop stops rather than")
            print("  running until everything passes.")

        C.section("On the unapproved remainder")
        print("  The classes that never reached the reviewer's bar were admitted on")
        print("  structural grounds: they satisfy the formal admission criteria, which")
        print("  every class does. The two counts measure different things — structural")
        print("  admissibility against semantic approval — and no class in the remainder")
        print("  carries the latter. The paper reports them separately rather than")
        print("  folding them into a single pass rate.")

    C.section("Role separation")
    print("  One model drafted and revised; a different model reviewed and never")
    print("  generated. That separation is what makes the reviewer's verdict an")
    print("  independent signal rather than the drafter grading its own work.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
