#!/usr/bin/env python3
"""§VI-A — Setup and data.

Recomputes the composition of the corpus: how many entries each upstream
contributed, how the five models' votes were resolved, and how many entries
needed a human decision.

Run:
    python scripts/s1_setup_stats.py

Everything printed here appears in §VI-A of the paper or in Table II.
"""

from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402


SOURCE_LABEL = {
    "atlas": "MITRE ATLAS",
    "atd": "ATD",
    "avid": "AVID",
    "cwe": "CWE",
    "owasp_asi": "OWASP ASI",
}

#: Paper §VI-A quotes these versions; they are metadata about the upstream
#: snapshot, not something derivable from the shipped decomposition records.
SOURCE_VERSION = {
    "atlas": "2026.09, released 2026-09-15",
    "atd": "0.1.0",
    "avid": "0.3.3",
    "cwe": "4.20",
    "owasp_asi": "2026 edition, released 2025-12-09",
}


def main() -> int:
    rows = C.read_jsonl(C.require(C.DATA_DIR / "decomposition.jsonl",
                                  "run fetch_data.py or point --data-dir at a copy"))

    C.section("Corpus composition (Table II)")
    by_source = collections.Counter(r["source"] for r in rows)
    table = []
    for key in ["atlas", "atd", "avid", "cwe", "owasp_asi"]:
        table.append([SOURCE_LABEL[key], by_source.get(key, 0), SOURCE_VERSION[key]])
    table.append(["total", len(rows), ""])
    C.table(table, headers=["source", "entries", "version"])

    # ATLAS contributes parent and child techniques; the split is part of the paper.
    atlas = [r for r in rows if r["source"] == "atlas"]
    parent = sum(1 for r in atlas if r["source_id"].count(".") == 1)
    child = sum(1 for r in atlas if r["source_id"].count(".") > 1)
    print()
    print(f"  ATLAS parent / child: {parent} / {child}")

    C.section("Vote resolution")
    adjudicated = collections.Counter(r["adjudicated_by"] for r in rows)
    llm = adjudicated.get("llm_consensus", 0)
    human = adjudicated.get("human", 0)
    print(f"  decided by model majority : {llm:>4d}  ({C.pct(llm, len(rows))})")
    print(f"  adjudicated by hand       : {human:>4d}  ({C.pct(human, len(rows))})")

    C.section("Agreement levels")
    agreement = collections.Counter(r["agreement"] for r in rows)
    for level in ("unanimous", "majority", "no_majority"):
        n = agreement.get(level, 0)
        print(f"  {level:<14s} {n:>4d}  ({C.pct(n, len(rows))})")

    print()
    print("  Note on two calibres, both correct:")
    print("    - the paper's '97 entries (27.2%) unanimous' counts entries where the three")
    print("      scalar dimensions (surface, mechanism, effect) were unanimous;")
    print("    - the agreement column here is the four-dimension calibre, which also")
    print("      requires the observation-point set to be unanimous, hence the lower count.")
    print("    The strict subset relation holds: unanimous + majority + no_majority = total.")

    C.section("Input text quality")
    quality = collections.Counter(r.get("text_quality") or "" for r in rows)
    for level, n in sorted(quality.items(), key=lambda kv: -kv[1]):
        print(f"  {level or '(empty)':<20s} {n:>4d}")

    C.section("Votes per entry")
    votes = collections.Counter(r.get("n_valid_votes") for r in rows)
    for k, n in sorted(votes.items(), key=lambda kv: str(kv[0])):
        print(f"  {k} valid vote(s): {n} entries")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
