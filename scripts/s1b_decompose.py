#!/usr/bin/env python3
"""Four-dimensional decomposition — model-dependent stage, optional re-run.

Each source entry is decomposed into (attack surface, mechanism, effect,
observation points) by per-dimension majority vote over five models. This is the
first LLM-dependent stage of the pipeline, and the one every downstream number
depends on.

**This will not reproduce the paper's results.** The shipped
``data/decomposition.jsonl`` is what five particular models produced on a
particular day; the same prompt sent again will disagree on some entries, because
sampling is not deterministic and the models may have moved on. Re-running is for
understanding the stage and probing model sensitivity, not for regenerating the
dataset.

To recompute the paper's numbers from the frozen result instead:

    python s1_setup_stats.py

Run:
    python s1b_decompose.py --input PATH --output PATH --allow-llm

Input: a JSON Lines file with at least ``source``, ``source_id``, ``name`` and
``definition`` per line (the shape ``build_s1_01_input`` produced upstream).
Output: JSON Lines, one decomposition plus the per-dimension votes per entry.
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402
import _llm  # noqa: E402

SYSTEM = """You decompose one agent-security attack entry along four dimensions.

Answer with a single JSON object and nothing else:

{
  "surface":      one of [Skill, Tool, Memory, Model, Protocol, Agent-Loop],
  "mechanism":    one of [Inject, Evade, Manipulate, Exploit, Exhaust, Exfiltrate],
  "effect":       one of [DataLeak, PrivEsc, BehaviorMod, ResourceExhaust, DenialOfService],
  "obspoints":    a non-empty subset of [prompt, tool_description, skill_code,
                  skill_code, tool_call, tool_response, inter_agent_message,
                  memory_write, trace, data_flow, screen_state, payment_mandate],
  "rationale":    one or two sentences justifying the four choices
}

Rules:
- surface is the agent component the payload enters or acts on, not the eventual
  victim.
- mechanism is how the attack works, not what it is called.
- effect is the most severe direct consequence, not a downstream or speculative one.
- obspoints must be places a defender can actually collect evidence, and only
  those that would leave a discriminative trace. Prefer fewer over more.
"""

DIMENSIONS = {
    "surface": ["Skill", "Tool", "Memory", "Model", "Protocol", "Agent-Loop"],
    "mechanism": ["Inject", "Evade", "Manipulate", "Exploit", "Exhaust", "Exfiltrate"],
    "effect": ["DataLeak", "PrivEsc", "BehaviorMod", "ResourceExhaust", "DenialOfService"],
}


def parse_response(text: str) -> dict | None:
    """Pull the JSON object out of a model reply, tolerating prose around it."""
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    for dim, allowed in DIMENSIONS.items():
        if obj.get(dim) not in allowed:
            return None
    pts = obj.get("obspoints")
    if not isinstance(pts, list) or not pts:
        return None
    bad = [p for p in pts if p not in C.OBS_POINTS]
    if bad:
        return None
    return obj


def majority(values: list) -> tuple:
    """Return (value, agreement, votes) for one dimension."""
    present = [v for v in values if v is not None]
    if not present:
        return None, "no_vote", {}
    counts = collections.Counter(present)
    top, n = counts.most_common(1)[0]
    if n * 2 > len(present):
        level = "unanimous" if n == len(present) else "majority"
        return top, level, dict(counts)
    return None, "no_majority", dict(counts)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Re-run the four-dimensional decomposition (model-dependent).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--input", metavar="PATH", required=True,
                    help="JSON Lines of source entries to decompose.")
    ap.add_argument("--output", metavar="PATH", default=None,
                    help="Where to write the decompositions. Defaults to "
                         "scripts/_out/decomposition.rerun.jsonl. Writing over the "
                         "shipped data/decomposition.jsonl is refused.")
    ap.add_argument("--roles", nargs="*", default=None,
                    help="Model roles to vote (default: every role in config.json5).")
    ap.add_argument("--allow-llm", action="store_true",
                    help="Required. Confirms you want to call a model.")
    ap.add_argument("--limit", type=int, default=None,
                    help="Only process the first N entries, for a smoke test.")
    args = ap.parse_args(argv)

    _llm.require_opt_in(args.allow_llm)

    out_path = (Path(args.output).resolve() if args.output
                else C.default_output("decomposition.rerun.jsonl").resolve())
    shipped = (C.DATA_DIR / "decomposition.jsonl").resolve()
    if out_path == shipped:
        raise SystemExit(
            "refusing to overwrite data/decomposition.jsonl.\n"
            "  That file holds the frozen result the paper reports. Write elsewhere;\n"
            "  omit --output to write to scripts/_out/ instead."
        )
    print(f"output: {out_path}")

    config = _llm.load_config()
    roles = args.roles or _llm.list_roles(config)
    if not roles:
        raise SystemExit("no model roles configured; see config.json5")
    try:
        clients = [_llm.Client(role, config) for role in roles]
    except _llm.LLMNotConfigured as exc:
        raise SystemExit(
            f"{exc}\n\n"
            "  config.json5 ships with endpoint and api_key blank on purpose.\n"
            "  Fill them in (or export ATTOM_CONFIG pointing at your own copy) and\n"
            "  re-run. Nothing in this repository will call a network until both\n"
            "  are present."
        ) from None
    print(f"voting with {len(clients)} role(s): {', '.join(roles)}")

    entries = C.read_jsonl(Path(args.input))
    if args.limit:
        entries = entries[: args.limit]
    print(f"entries to decompose: {len(entries)}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with open(out_path, "w", encoding="utf-8") as fh:
        for idx, entry in enumerate(entries, 1):
            prompt = (
                f"source: {entry.get('source')}\n"
                f"id: {entry.get('source_id')}\n"
                f"name: {entry.get('name')}\n"
                f"definition: {entry.get('definition') or entry.get('context') or ''}\n"
            )
            votes = []
            for client in clients:
                try:
                    reply = client.chat(SYSTEM, prompt, temperature=0.0)
                    votes.append(parse_response(reply))
                except Exception as exc:  # noqa: BLE001 - one bad call must not stop the run
                    print(f"  [{idx}] {client.role}: {exc}")
                    votes.append(None)

            record = {"source": entry.get("source"), "source_id": entry.get("source_id"),
                      "name": entry.get("name"), "votes": votes}
            for dim in ("surface", "mechanism", "effect"):
                value, level, counts = majority([v.get(dim) if v else None for v in votes])
                record[dim] = value
                record[f"{dim}_agreement"] = level
                record[f"{dim}_votes"] = counts
            pts = [tuple(sorted(v.get("obspoints") or [])) for v in votes if v]
            if pts:
                counts = collections.Counter(pts)
                top, n = counts.most_common(1)[0]
                record["obspoints"] = list(top)
                record["obspoints_agreement"] = (
                    "unanimous" if n == len(pts)
                    else "majority" if n * 2 > len(pts)
                    else "no_majority"
                )
            else:
                record["obspoints"] = []
                record["obspoints_agreement"] = "no_vote"

            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            fh.flush()
            written += 1
            if idx % 10 == 0:
                print(f"  {idx}/{len(entries)}")

    print(f"\nwrote {written} records to {out_path}")
    print()
    print("This is a fresh run and will differ from data/decomposition.jsonl.")
    print("To compare, diff the per-dimension agreement levels rather than expecting")
    print("identical tuples; the paper's counts come from the frozen file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
