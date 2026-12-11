#!/usr/bin/env python3
"""§VI-G — Sampling the 100 events for the event study.

The event study asks a different question from the rest of the paper: given one
concrete incident, can it be traced to a class? Answering it needs a sample of
real events drawn from public benchmarks, not from the taxonomy.

How the sample is drawn
-----------------------
Two strata, because the benchmarks differ in how much evidence they carry:

**Tier A — full evidence.** The record has a prompt, a tool call, a tool response
and a trace, so all four dimensions can be read off it. Drawn from MCPTox,
InjecAgent, SafeClawArena and AgentTrap.

**Tier B — text only.** The record is prose describing an attack, so the
dimensions have to be inferred. Drawn from Agent-SafetyBench, the ATR corpus,
AgentHazard, MalSkillBench, AgentHarm, OS-Harm and PhantomSkill.

Tier B exists because tier A alone cannot cover the `Model` surface: 51 of the
163 classes (31.3%) attack the prompt itself and need no tool call, so a
sample drawn only from tool-use benchmarks would have a structural hole.

Deduplication is by scenario, not by row: the same attack reported twice is one
event, or the study would count it twice.

Run:
    python e3/sample_events.py --pool PATH --output PATH --n 100 --seed 42

Input
-----
``--pool``  JSON Lines of candidate events. Each record needs ``event_id``,
            ``source``, ``tier`` (A or B) and ``scenario``; ``text`` and
            ``evidence`` are passed through untouched.

            The benchmark corpora are upstream artefacts and are not shipped
            here. Build this file from them, or start from your own collection.
            ``fetch_data.py`` clones the benchmarks at pinned commits.

Output
------
JSON Lines of the sampled events, plus a sidecar ``<output>.manifest.json``
recording the seed, the pool size, the per-source and per-tier draw, and the
hash of the pool file, so the sample is auditable.

The sample itself is not shipped: the events carry benchmark content and the
annotations that follow carry annotator working notes.
``../analysis/F_event_to_category.md`` reports the results.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import _common as C  # noqa: E402

#: How many events to draw per tier. The paper's sample is 60 A + 40 B.
DEFAULT_SPLIT = {"A": 60, "B": 40}


def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def dedupe_by_scenario(records: list[dict]) -> tuple[list[dict], int]:
    """Keep the first record per scenario; report how many were dropped.

    Sampling rows rather than scenarios would over-weight whichever benchmark
    reports the same incident most often.
    """
    seen = set()
    kept = []
    dropped = 0
    for rec in records:
        key = (rec.get("source"), rec.get("scenario") or rec.get("event_id"))
        if key in seen:
            dropped += 1
            continue
        seen.add(key)
        kept.append(rec)
    return kept, dropped


def draw(records: list[dict], n: int, rng: random.Random) -> list[dict]:
    """Draw n records, spreading the draw across sources by largest remainder.

    Proportional allocation keeps a large benchmark from crowding out a small
    one, which matters because the small ones are the only source of some
    classes.
    """
    by_source = collections.defaultdict(list)
    for rec in records:
        by_source[rec.get("source") or "unknown"].append(rec)
    sources = sorted(by_source)
    total = len(records)
    if n >= total:
        out = list(records)
        rng.shuffle(out)
        return out

    quotas = {src: n * len(by_source[src]) / total for src in sources}
    alloc = {src: int(quotas[src]) for src in sources}
    remainder = n - sum(alloc.values())
    for src in sorted(sources, key=lambda s: -(quotas[s] - int(quotas[s]))):
        if remainder <= 0:
            break
        if alloc[src] < len(by_source[src]):
            alloc[src] += 1
            remainder -= 1

    out = []
    for src in sources:
        pool = by_source[src][:]
        rng.shuffle(pool)
        out.extend(pool[: alloc[src]])
    rng.shuffle(out)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Draw the event-study sample from a candidate pool.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--pool", metavar="PATH", required=True,
                    help="JSON Lines of candidate events.")
    ap.add_argument("--output", metavar="PATH", required=True,
                    help="Where to write the sampled events.")
    ap.add_argument("--n", type=int, default=100, help="Total events to draw (default 100).")
    ap.add_argument("--split", metavar="A:B", default="60:40",
                    help="Tier split, e.g. 60:40 (default).")
    ap.add_argument("--seed", type=int, default=42, help="Random seed (default 42).")
    args = ap.parse_args(argv)

    try:
        n_a, n_b = (int(x) for x in args.split.split(":"))
    except ValueError:
        raise SystemExit(f"--split must look like 60:40, got {args.split!r}") from None
    if n_a + n_b != args.n:
        raise SystemExit(f"--split {args.split} sums to {n_a + n_b}, but --n is {args.n}")

    pool_path = Path(args.pool)
    records = C.read_jsonl(pool_path)
    print(f"pool: {len(records)} candidate events from {pool_path.name}")

    by_tier = collections.defaultdict(list)
    for rec in records:
        by_tier[rec.get("tier") or "?"].append(rec)
    for tier in sorted(by_tier):
        print(f"  tier {tier}: {len(by_tier[tier])}")

    rng = random.Random(args.seed)
    sample: list[dict] = []
    stats = {}
    for tier, want in (("A", n_a), ("B", n_b)):
        pool = by_tier.get(tier) or []
        if not pool:
            print(f"  tier {tier}: no candidates, skipping the {want} drawn from it")
            stats[tier] = {"drawn": 0, "available": 0}
            continue
        deduped, dropped = dedupe_by_scenario(pool)
        picked = draw(deduped, want, rng)
        sample.extend(picked)
        stats[tier] = {
            "available": len(pool),
            "after_scenario_dedupe": len(deduped),
            "duplicates_dropped": dropped,
            "drawn": len(picked),
            "per_source": dict(collections.Counter(r.get("source") for r in picked)),
        }
        print(f"  tier {tier}: drew {len(picked)} of {len(deduped)} "
              f"(deduped {dropped} duplicate scenario(s))")

    if len(sample) < args.n:
        print()
        print(f"warning: only {len(sample)} events drawn, {args.n} requested.")
        print("  A shortfall means the pool lacks candidates in one tier. Check the")
        print("  tier assignment before reading the resulting rates as comparable.")

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        for rec in sample:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    manifest = {
        "seed": args.seed,
        "requested": args.n,
        "split": {"A": n_a, "B": n_b},
        "drawn": len(sample),
        "pool_path": pool_path.name,
        "pool_sha256": sha256_of(pool_path),
        "pool_size": len(records),
        "per_tier": stats,
        "per_source_overall": dict(collections.Counter(r.get("source") for r in sample)),
    }
    man_path = out_path.with_suffix(out_path.suffix + ".manifest.json")
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")

    print()
    print(f"wrote {len(sample)} events to {out_path}")
    print(f"manifest: {man_path.name}")
    print()
    print("The sample is a draw, so a different seed gives a different set. The seed")
    print("and the pool hash in the manifest are what make a reported rate traceable")
    print("to the sample it was computed on.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
