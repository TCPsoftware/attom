#!/usr/bin/env python3
"""§VI-E — Compilation.

Every OAS document compiles to an ATR-compatible rule skeleton. This script
checks that claim against the skeletons themselves and reports which detection
fields the compiled conditions actually land on.

The "thirteen detection fields" and the per-field rule counts the paper quotes
are properties of the upstream ATR rule index, which is not redistributed here.
Those numbers are reported from the analysis document and cannot be recomputed
from this repository alone; everything else below is computed from `rules/`.

Run:
    python scripts/s5_compilation_stats.py

Everything printed here appears in §VI-E of the paper.
"""

from __future__ import annotations

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    raise SystemExit("PyYAML is required: pip install -r requirements.txt")


def main() -> int:
    C.require(C.RULES_DIR, "the rules/ directory ships with this repository")
    files = sorted(C.RULES_DIR.glob("*.yaml"))
    docs = []
    for path in files:
        try:
            docs.append((path.name, yaml.safe_load(path.read_text(encoding="utf-8"))))
        except yaml.YAMLError as exc:
            raise SystemExit(f"{path.name}: invalid YAML ({exc})") from exc

    C.section("Compilation rate")
    status = collections.Counter(d.get("compile_status") for _, d in docs)
    print(f"  rule skeletons on disk : {len(docs)}")
    for st, n in sorted(status.items(), key=lambda kv: -kv[1]):
        print(f"  compile_status {st:<12s} {n:>4d}  ({C.pct(n, len(docs))})")

    # every OAS document should have a matching skeleton
    oas_ids = {doc["category_id"] for doc in C.iter_json_dir(C.OAS_DIR, "ATI-C*.json")}
    sources = {d.get("oas_source") for _, d in docs}
    orphan_skeletons = sources - oas_ids
    unmatched_oas = oas_ids - sources
    print()
    print(f"  OAS documents                     : {len(oas_ids)}")
    print(f"  distinct oas_source in skeletons  : {len(sources)}")
    print(f"  skeletons with no matching OAS    : {len(orphan_skeletons)}")
    print(f"  OAS documents with no skeleton    : {len(unmatched_oas)}")
    if orphan_skeletons:
        print(f"    orphans: {sorted(orphan_skeletons)[:5]}")
    if unmatched_oas:
        print(f"    unmatched: {sorted(unmatched_oas)[:5]}")

    C.section("Conditions per skeleton")
    counts = [len((d.get("detection") or {}).get("conditions") or []) for _, d in docs]
    print(f"  total conditions      : {sum(counts)}")
    print(f"  per skeleton          : min {min(counts)}, max {max(counts)}, "
          f"mean {sum(counts) / len(counts):.2f}")

    C.section("Detection fields the conditions land on")
    fields = collections.Counter()
    for _, d in docs:
        for cond in (d.get("detection") or {}).get("conditions") or []:
            field = cond.get("field")
            if field:
                fields[field] += 1
    for field, n in fields.most_common():
        print(f"  {field:<20s} {n:>4d} conditions")

    C.section("Placeholder values (skeletons are not runnable rules)")
    placeholders = 0
    for _, d in docs:
        for cond in (d.get("detection") or {}).get("conditions") or []:
            if str(cond.get("value", "")).startswith("TODO_"):
                placeholders += 1
    print(f"  conditions whose value is a TODO placeholder: {placeholders} of {sum(counts)}")
    print()
    print("  This is the point of the skeleton framing: compilation proves the structure")
    print("  transfers from OAS to rule format, not that any class is detectable.")

    C.section("Why each skeleton still needs a human")
    reasons = collections.Counter()
    for _, d in docs:
        raw = d.get("compile_reasons") or ""
        for part in (x.strip() for x in str(raw).split(";")):
            if part:
                reasons[part] += 1
    for reason, n in reasons.most_common():
        print(f"  {n:>4d} rules  {reason}")

    C.section("Expression shape")
    exprs = [str((d.get("detection") or {}).get("condition_expr") or "") for _, d in docs]
    non_empty = [e for e in exprs if e]
    with_not = sum(1 for e in non_empty if "not" in e)
    lengths = sorted(len(e) for e in non_empty)
    print(f"  skeletons with an expression : {len(non_empty)}")
    print(f"  distinct expressions         : {len(set(non_empty))}")
    print(f"  containing a negation        : {with_not}")
    print(f"  length                       : min {lengths[0]}, median "
          f"{lengths[len(lengths) // 2]}, max {lengths[-1]}")
    print()
    print("  The condition field is a compiler extension: ATR natively supports only")
    print("  any/all, so the boolean expression needs an evaluator that understands it.")

    C.section("What cannot be recomputed from this repository")
    print("  The paper's §VI-E also quotes thirteen detection fields across 829 rules,")
    print("  three of them dominant (content 409, user_input 244, tool_response 184),")
    print("  and notes that trace is reachable only through trace.* subfields used by")
    print("  five rules. Those are properties of the upstream ATR rule index, which is")
    print("  not redistributed here; the full field table is in")
    print("  ../analysis/D_compilation.md. Supply the index to", end=" ")
    print("fetch_data.py")
    print("  if you want to reproduce them locally.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
