#!/usr/bin/env python3
"""§VI-D — ATD relation judgement — model-dependent stage.

Each of the 163 classes is judged against the 81 ATD techniques: is the class
equivalent to an ATD technique, a refinement of one, an extension of one, or a
reorganisation spanning several? Five models vote per class and a majority
decides. This is the stage behind ``data/atd_relation.jsonl`` and behind every
number in §VI-D.

The four relations
------------------
``ATD-equivalent``   one ATD technique already spans the class; no semantics are
                     added by the class
``ATD-refined``      an ATD technique covers the class, but the class is more
                     specific within the same mechanism and surface
``ATD-extended``     no ATD technique's scope reaches the class's core; the class
                     adds something ATD does not have
``ATD-reorganized``  the class is the union of ATD techniques across a boundary
                     that ATD itself keeps separate, producing a meaning no
                     single technique has

The two rules that made the judgement stable
--------------------------------------------
An earlier pass, with the four options defined only by their labels, left 24 of
163 classes undecided. Two disambiguation rules were then written into the
criteria and the pass repeated, leaving 6. They are encoded in the prompt below:

* **B-1** A class that is the union of independent atomic ATD techniques, with no
  semantics beyond ATD, is ``equivalent``. Only a class that crosses ATD's own
  mechanism or surface grouping and thereby produces a unified meaning absent
  from any single group is ``reorganized``.
* **B-2** ``extended`` requires that no ATD technique's scope touches the class's
  core. Incomplete coverage, and the need to combine several techniques, are not
  grounds for ``extended``.

Without them the label distribution moves substantially; ``../analysis/C_relationship_to_atd_atr.md``
documents both passes and why the second is the reported one.

Run:
    python s7b_atd_relation.py --classes PATH --atd PATH --output PATH --allow-llm

Input
-----
``--classes``  JSON Lines of class semantics (cluster_id, class_name,
                class_description, phi, member_evidence_ids).
``--atd``      JSON of ATD techniques: either the upstream ``atd-techniques.json``
                (with a ``techniques`` array) or a JSON Lines file of the same
                records. Each needs an id, a title and a description.

Output
------
JSON Lines, one class per line: ``cluster_id``, ``atd_relation``, the vote
counts, and the per-model rationales. Defaults to
``scripts/_out/atd_relation.rerun.jsonl``; writing over
``data/atd_relation.jsonl`` is refused.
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

RELATIONS = ["ATD-equivalent", "ATD-refined", "ATD-extended", "ATD-reorganized"]

SYSTEM = """You judge whether one agent-attack class is already covered by an ATD technique.

You are given the class (its name, definition and the observation key it was
clustered on) and a set of candidate ATD techniques. Choose one relation.

## The four relations

`ATD-equivalent`
  One ATD technique already spans the class. The class adds no semantics beyond
  what that technique states. A class that is the union of independent atomic ATD
  techniques, with no meaning beyond ATD, counts as equivalent.

`ATD-refined`
  An ATD technique covers the class, but the class is a more specific case within
  the same mechanism and the same attack surface. Narrowing is what makes it
  refined, not a different subject matter.

`ATD-extended`
  No ATD technique's scope reaches the class's core: the class has a mechanism,
  surface or effect that ATD does not express, so ATD would have to grow to
  include it.

`ATD-reorganized`
  The class crosses a boundary that ATD keeps separate, joining techniques from
  different mechanism or surface groups into a meaning no single group has.

## Two rules that decide most hard cases

**B-1 (equivalent vs reorganized).** Incomplete coverage is not extension and a
union is not reorganisation. Ask whether the class produces a *unified meaning*
absent from every one of its parts. If it is merely the sum of atomic techniques,
it is `equivalent`. Only if crossing ATD's own grouping creates that unified
meaning is it `reorganized`.

**B-2 (extended vs refined).** `extended` requires that no ATD technique's scope
touches the class's core. Having to combine several techniques, or finding that
coverage is incomplete, does not make a class extended. Only a genuine semantic
addition does.

## How to answer

1. Read the class definition and identify its core: what must be true of a real
   attack for this class to apply.
2. Scan the candidates for any whose scope contains that core.
3. If one does, decide equivalent or refined by whether the class narrows it.
4. If none does, decide extended (a new kind of thing) or reorganized (a
   combination across ATD's own grouping).
5. If the class is genuinely ambiguous between two relations, pick the one the
   criteria above support and say why in the rationale. Do not refuse to judge.

Answer with a single JSON object and nothing else:

{
  "cluster_id": "<id you were given>",
  "relation": "ATD-equivalent | ATD-refined | ATD-extended | ATD-reorganized",
  "technique_ids": ["<the ATD techniques you relied on>"],
  "rationale": "<two or three sentences: which technique covers what, and what
                 the class adds or narrows>",
  "confidence": 0.0
}

`confidence` is your own 0 to 1 estimate, not a probability over the four labels.
"""


def load_atd(path: Path) -> dict[str, dict]:
    """Accept the upstream JSON container or a JSON Lines file."""
    text = path.read_text(encoding="utf-8")
    records: list[dict] = []
    stripped = text.lstrip()
    if stripped.startswith("{"):
        try:
            obj = json.loads(text)
        except json.JSONDecodeError:
            obj = None
        if isinstance(obj, dict):
            for key in ("techniques", "items", "data"):
                if isinstance(obj.get(key), list):
                    records = obj[key]
                    break
            else:
                records = [obj]
        elif isinstance(obj, list):
            records = obj
    if not records:
        records = [json.loads(line) for line in text.splitlines() if line.strip()]

    out = {}
    for rec in records:
        tid = (rec.get("atd_id") or rec.get("id")
               or rec.get("technique_id") or rec.get("external_id"))
        if not tid:
            continue
        out[tid] = {
            "id": tid,
            "name": (rec.get("title") or rec.get("name") or "").strip(),
            "description": (rec.get("description") or rec.get("definition") or "").strip(),
            "tactic": rec.get("tactic") or "",
        }
    return out


def candidates_for(cls: dict, atd: dict[str, dict]) -> list[dict]:
    """Narrow the technique list before sending it to the models.

    Sending all 81 on every call is wasteful and dilutes attention. Keep the
    techniques a class member maps to directly, plus those sharing its mechanism
    where the record says so; if that leaves nothing, fall back to all of them so
    the model is never shown an empty candidate set.
    """
    member_ids = set(cls.get("member_evidence_ids") or [])
    direct = [atd[t] for t in atd if t in member_ids]
    if direct:
        return direct
    return list(atd.values())


def render_prompt(cls: dict, cands: list[dict]) -> str:
    phi = cls.get("phi") or {}
    parts = [
        f"cluster_id: {cls.get('cluster_id')}",
        f"class name: {cls.get('class_name')}",
        f"class definition: {cls.get('class_description')}",
        f"observation key: surface={phi.get('surface')}, "
        f"mechanism={phi.get('mechanism')}, "
        f"obspoints={', '.join(phi.get('obspoints') or [])}",
        f"member entries: {', '.join(cls.get('member_evidence_ids') or [])}",
        "",
        f"candidate ATD techniques ({len(cands)}):",
    ]
    for tech in cands:
        desc = tech["description"]
        if len(desc) > 700:
            desc = desc[:700].rstrip() + "..."
        parts.append(f"- {tech['id']} | {tech['name']} | {desc}")
    return "\n".join(parts)


def parse_response(text: str) -> dict | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    relation = (obj.get("relation") or "").strip()
    if relation not in RELATIONS:
        return None
    return obj


def majority(relations: list[str | None]) -> tuple[str | None, dict, bool]:
    """Strict majority over valid votes; ties and pluralities below half fail."""
    present = [r for r in relations if r]
    if not present:
        return None, {}, False
    counts = collections.Counter(present)
    top, n = counts.most_common(1)[0]
    return (top if n * 2 > len(present) else None), dict(counts), n * 2 > len(present)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Re-run the ATD relation judgement (five-model vote).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--classes", metavar="PATH", required=True,
                    help="JSON Lines of class semantics.")
    ap.add_argument("--atd", metavar="PATH", required=True,
                    help="ATD technique records: upstream JSON or JSON Lines.")
    ap.add_argument("--output", metavar="PATH", default=None,
                    help="Where to write the judgements. Defaults to "
                         "scripts/_out/atd_relation.rerun.jsonl. Writing over "
                         "data/atd_relation.jsonl is refused.")
    ap.add_argument("--roles", nargs="*", default=None,
                    help="Model roles to vote (default: every role in config.json5).")
    ap.add_argument("--allow-llm", action="store_true", help="Required.")
    ap.add_argument("--limit", type=int, default=None,
                    help="Only judge the first N classes, for a smoke test.")
    args = ap.parse_args(argv)

    _llm.require_opt_in(args.allow_llm)

    out_path = (Path(args.output).resolve() if args.output
                else C.default_output("atd_relation.rerun.jsonl").resolve())
    shipped = (C.DATA_DIR / "atd_relation.jsonl").resolve()
    if out_path == shipped:
        raise SystemExit(
            "refusing to overwrite data/atd_relation.jsonl.\n"
            "  That file holds the frozen result the paper reports. Omit --output\n"
            "  to write to scripts/_out/ instead."
        )

    classes = C.read_jsonl(Path(args.classes))
    if args.limit:
        classes = classes[: args.limit]
    atd = load_atd(Path(args.atd))
    if not atd:
        raise SystemExit(f"no ATD techniques parsed from {args.atd}")
    print(f"classes to judge: {len(classes)}")
    print(f"ATD techniques  : {len(atd)}")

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
            "  Fill them in and re-run."
        ) from None
    print(f"voting with {len(clients)} role(s): {', '.join(roles)}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    tally = collections.Counter()
    unjudged = 0
    with open(out_path, "w", encoding="utf-8") as fh:
        for idx, cls in enumerate(classes, 1):
            cands = candidates_for(cls, atd)
            prompt = render_prompt(cls, cands)
            votes, rationales = [], []
            for client in clients:
                try:
                    reply = client.chat(SYSTEM, prompt, temperature=0.0, max_tokens=1200)
                    parsed = parse_response(reply)
                except Exception as exc:  # noqa: BLE001 - one bad call must not stop the run
                    print(f"  [{idx}] {client.role}: {exc}")
                    parsed = None
                votes.append(parsed.get("relation") if parsed else None)
                if parsed:
                    rationales.append({
                        "role": client.role,
                        "relation": parsed.get("relation"),
                        "technique_ids": parsed.get("technique_ids") or [],
                        "rationale": parsed.get("rationale") or "",
                        "confidence": parsed.get("confidence"),
                    })

            relation, counts, decided = majority(votes)
            if relation is None:
                unjudged += 1
            else:
                tally[relation] += 1

            record = {
                "cluster_id": cls.get("cluster_id"),
                "atd_relation": relation,
                "atd_relation_pending": relation is None,
                "votes": counts,
                "n_valid_votes": sum(1 for v in votes if v),
                "agreement": ("unanimous" if len(counts) == 1 and decided
                              else "majority" if decided else "no_majority"),
                "per_model": rationales,
            }
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            fh.flush()
            if idx % 10 == 0:
                print(f"  {idx}/{len(classes)}")

    total = sum(tally.values()) + unjudged
    print()
    print(f"wrote {len(classes)} records to {out_path}")
    print()
    C.section("Relation distribution")
    for rel in RELATIONS:
        n = tally.get(rel, 0)
        print(f"  {rel:<18s} {n:>4d}  ({C.pct(n, total)})")
    print(f"  {'no majority':<18s} {unjudged:>4d}  ({C.pct(unjudged, total)})")
    judged = sum(tally.values())
    if judged:
        non_equiv = judged - tally.get("ATD-equivalent", 0)
        print()
        print(f"  differentiation index: {non_equiv}/{judged} = "
              f"{non_equiv / judged:.3f}")
        print("  (the fraction of judged classes whose relation is not equivalence)")
    print()
    print("A fresh run will not reproduce 50/12/42/59: the voters are sampled")
    print("models. Compare the distribution's shape, not the counts.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
