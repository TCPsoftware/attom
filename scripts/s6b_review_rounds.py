#!/usr/bin/env python3
"""§VI-H — The five generate-review rounds — model-dependent stage.

OAS authoring ran as a loop with fixed role separation: one model drafted and
revised a document, a *different* model reviewed it and never generated. A
returned document went back to the drafter with the reviewer's issue list. Five
rounds of that loop produced the 163 shipped documents, 134 of them approved and
29 never cleared.

This script runs that loop. ``s8_multi_round.py`` then recomputes the paper's
§VI-H numbers from the records this script writes.

The reviewer's verdict
----------------------
Each review returns one JSON object with a top-level ``verdict`` and four
dimension judgements:

===============  =========================================================
``dim1_selection``  the chosen discriminating features actually separate this
                    class from its neighbours
``dim2_elements``   each element is observable at its stated point, and its
                    polarity and type are right
``dim3_logic``      the boolean expression is well formed and expresses the
                    intended condition
``dim4_logic_note`` the note matches the expression and states the boundary
===============  =========================================================

plus a ``coverage`` judgement and an ``issues`` list. ``approve`` requires all
five to pass; anything else is a ``reject`` with a severity.

Why there are no ground-truth labels
------------------------------------
This is a generation loop, not a supervised task: the reviewer is the only judge
the process had. The 82.2% approval rate is therefore a reviewer rate, not an
accuracy, and the paper says so. What the loop does establish is how fast the
marginal yield decays (72 approvals in round 2 down to 8 in round 5), which is
why it stopped rather than ran on.

Run:
    python s6b_review_rounds.py --oas DIR --classes PATH --output DIR --rounds 5 --allow-llm
    python s6b_review_rounds.py --oas DIR --classes PATH --output DIR --review-only --allow-llm

Input
-----
``--oas``      Directory of OAS documents to review.
``--classes``  JSON Lines of class semantics; the reviewer needs the class
               definition to judge whether the OAS covers it.

Output
------
``--output/round_NN_review.jsonl``  one reviewer verdict per class per round.
``--output/oas_manifest.jsonl``     per-class trajectory: which round approved,
                                    which rounds returned it, final verdict.
``--output/revised/``               revised documents for rejected classes
                                    (rounds before the last).

Defaults to ``scripts/_out/``. Writing over ``oas/`` is refused. The records are
not shipped in this repository because they carry reviewer output and issue
lists; ``../analysis/G_multi_round_construction.md`` reports the aggregate.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402
import _llm  # noqa: E402

DIMENSIONS = ["dim1_selection", "dim2_elements", "dim3_logic", "dim4_logic_note"]

REVIEW_SYSTEM = """You review one Observability Anchor Specification (OAS) document.

An OAS states where evidence of an attack class appears and what that evidence
looks like. You are given the class definition and the OAS written for it. Your
job is to find where the OAS fails to do what it claims.

Judge five things:

## dim1_selection — discriminating features
The class has a fixed observation key (surface, mechanism, observation points).
The OAS should select features that actually separate this class from classes
that share parts of that key. Fail if the elements would equally describe a
neighbouring class.

## dim2_elements — the elements themselves
For each element check three things:
- `description` is observable at the stated `observability_point` and could be
  written as a detector there. An element that cannot be collected at its point
  fails.
- `polarity` matches the role: `malicious_indicator` for something whose presence
  supports a malicious verdict; `benign_absence` only for a whitelist-style
  signal that the expression negates.
- `type` fits the evidence: semantic / code_ast / behavior_sequence / data_flow /
  exact_string.

## dim3_logic — the detection expression
- `and` / `or` / `not` are used coherently and the expression parses.
- Conjunction is used only where every conjunct really is required; do not accept
  a chain of `and` that describes one event's fields as if they were separate
  evidence.
- `not` is applied only to elements whose absence is itself the signal.
- The polarity of each element agrees with how the expression uses it.

## dim4_logic_note — the accompanying note
- The note explains the expression rather than restating it.
- Where a `supporting_logic` or boundary case exists, the note names it.
- The note states what the expression deliberately does not cover.

## coverage
The class definition has parts the OAS does not address. List them.

Answer with a single JSON object and nothing else:

{
  "category_id": "<id you were given>",
  "verdict": "approve | reject",
  "severity": "none | minor | major",
  "dim1_selection":  {"pass": true, "note": "<why>"},
  "dim2_elements":   {"pass": true, "note": "<why>"},
  "dim3_logic":      {"pass": true, "note": "<why>"},
  "dim4_logic_note": {"pass": true, "note": "<why>"},
  "coverage":        {"pass": true, "note": "<what is not covered>"},
  "issues": [{"element_id": "E1 or null", "problem": "<what is wrong>",
              "suggestion": "<what to change>"}],
  "overall_note": "<one paragraph>"
}

Consistency rules:
- `verdict=approve` only if all four dimensions pass, coverage passes and
  `issues` is empty.
- `verdict=reject` if any dimension fails or coverage fails.
- `severity`: `major` for a reject that invalidates the document, `minor` for a
  reject that does not, `none` for approve.
- When in doubt, reject with `minor` and list the issue. Do not approve a
  document containing an element you could not defend.
"""

REVISE_SYSTEM = """You revise one Observability Anchor Specification (OAS) document
in response to a reviewer's issue list.

You are given the class definition, the current document, and the reviewer's
issues. Fix every issue. Keep everything the reviewer did not fault: do not
rewrite working elements, do not renumber them, and do not change the class
definition.

Answer with the complete revised document as a single JSON object and nothing
else, in the same shape as the input. Keep `category_id` and `oas_version`
unchanged, and keep element ids stable unless an element was deleted.

Rules:
- Address each issue explicitly. If you judge an issue to be incorrect, leave the
  element as it is rather than making it worse; the next round will raise it
  again if it matters.
- Do not introduce a new element unless an issue requires one.
- Keep `polarity` and the expression consistent: a `benign_absence` element must
  be negated where it is used.
"""


def parse_json_object(text: str) -> dict | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def load_oas(directory: Path) -> dict[str, dict]:
    docs = {}
    for path in sorted(directory.glob("ATI-C*.json")):
        try:
            docs[path.stem] = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"  skipping {path.name}: not JSON ({exc})")
    return docs


def render_for_review(doc: dict, semantics: dict | None) -> str:
    """The class definition plus the document, as the reviewer sees them."""
    parts = []
    if semantics:
        parts.append(f"class name: {semantics.get('class_name')}")
        parts.append(f"class definition: {semantics.get('class_description')}")
        members = semantics.get("member_evidence_ids") or []
        if members:
            parts.append(f"member entries ({len(members)}): {', '.join(members)}")
    else:
        parts.append("class definition: (not supplied)")
    parts.append("")
    parts.append("document under review:")
    parts.append(json.dumps(doc, ensure_ascii=False, indent=2))
    return "\n".join(parts)


def normalise_verdict(raw: dict, category_id: str) -> dict:
    """Coerce a reviewer reply into the record shape, defensively.

    Models occasionally return `verdict` without the dimension judgements, or a
    pass/fail string instead of a boolean. Normalise so downstream counting
    never sees a half-formed record, and make an unparseable verdict a reject
    rather than a silent approve.
    """
    out = {"category_id": category_id}
    verdict = str(raw.get("verdict") or "").strip().lower()
    if verdict not in ("approve", "reject"):
        verdict = "reject"
    out["verdict"] = verdict
    severity = str(raw.get("severity") or "").strip().lower()
    if severity not in ("none", "minor", "major"):
        severity = "none" if verdict == "approve" else "minor"
    out["severity"] = severity

    for dim in DIMENSIONS + ["coverage"]:
        block = raw.get(dim)
        if isinstance(block, dict):
            passed = block.get("pass")
            if isinstance(passed, str):
                passed = passed.strip().lower() in ("true", "yes", "pass", "1")
            out[dim] = {"pass": bool(passed), "note": str(block.get("note") or "")}
        else:
            out[dim] = {"pass": verdict == "approve", "note": ""}

    issues = raw.get("issues")
    out["issues"] = issues if isinstance(issues, list) else []
    if verdict == "approve" and out["issues"]:
        # An approve that lists issues contradicts itself; the stricter reading wins.
        out["verdict"] = "reject"
        if out["severity"] == "none":
            out["severity"] = "minor"
    out["overall_note"] = str(raw.get("overall_note") or "")
    return out


def build_manifest(trajectories: dict[str, list[dict]], n_rounds: int) -> list[dict]:
    """Per-class record derived from its round-by-round verdicts."""
    records = []
    for cid in sorted(trajectories):
        traj = trajectories[cid]
        approve_round = None
        reject_rounds = []
        for entry in traj:
            if entry["verdict"] == "approve" and approve_round is None:
                approve_round = entry["round"]
            elif entry["verdict"] == "reject":
                reject_rounds.append(entry["round"])
        last = traj[-1] if traj else {}
        records.append({
            "category_id": cid,
            "review_trajectory": [
                {"round": e["round"], "verdict": e["verdict"], "severity": e["severity"]}
                for e in traj
            ],
            "approve_round": approve_round,
            "reject_rounds": reject_rounds,
            "last_review_round": last.get("round"),
            "final_verdict": last.get("verdict"),
            "final_reject_issue_count": len(last.get("issues") or []),
            "final_reject_dims_failed": [
                d for d in DIMENSIONS
                if last.get(d) and not last[d].get("pass")
            ],
            "n_versions": len(traj),
            "status": "approved" if approve_round is not None else "unapproved",
        })
    return records


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Run the generate-review loop over OAS documents.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--oas", metavar="DIR", required=True,
                    help="Directory of OAS documents to review.")
    ap.add_argument("--classes", metavar="PATH", required=True,
                    help="JSON Lines of class semantics (cluster_id + definitions).")
    ap.add_argument("--output", metavar="DIR", default=None,
                    help="Where to write review records. Defaults to scripts/_out/.")
    ap.add_argument("--rounds", type=int, default=5,
                    help="Number of generate-review rounds (default 5).")
    ap.add_argument("--review-only", action="store_true",
                    help="Review without revising: report verdicts, write no revisions.")
    ap.add_argument("--roles", nargs="*", default=None,
                    help="Two roles: drafter then reviewer. Default: first two in config.")
    ap.add_argument("--allow-llm", action="store_true", help="Required.")
    ap.add_argument("--limit", type=int, default=None,
                    help="Only process the first N documents, for a smoke test.")
    args = ap.parse_args(argv)

    _llm.require_opt_in(args.allow_llm)

    out_dir = (Path(args.output).resolve() if args.output
               else C.default_output("review_rounds").resolve())
    if out_dir == C.OAS_DIR.resolve() or C.OAS_DIR.resolve() in out_dir.parents:
        raise SystemExit(
            "refusing to write under oas/.\n"
            "  That directory holds the reviewed documents the paper reports.\n"
            "  Omit --output to write to scripts/_out/ instead."
        )

    docs = load_oas(Path(args.oas))
    if args.limit:
        docs = dict(list(docs.items())[: args.limit])
    if not docs:
        raise SystemExit(f"no ATI-C*.json found in {args.oas}")
    print(f"documents to review: {len(docs)}")

    semantics = {r["cluster_id"]: r
                 for r in C.read_jsonl(Path(args.classes))
                 if r.get("cluster_id")}

    config = _llm.load_config()
    roles = args.roles or _llm.list_roles(config)[:2]
    if len(roles) < 2:
        raise SystemExit(
            "this stage needs two distinct roles: one to draft and revise, one to\n"
            "review. config.json5 has fewer than two. Role separation is what makes\n"
            "the loop meaningful; a single model reviewing its own output is not\n"
            "the pipeline the paper describes."
        )
    try:
        drafter = _llm.Client(roles[0], config)
        reviewer = _llm.Client(roles[1], config)
    except _llm.LLMNotConfigured as exc:
        raise SystemExit(
            f"{exc}\n\n"
            "  config.json5 ships with endpoint and api_key blank on purpose.\n"
            "  Fill them in and re-run."
        ) from None
    print(f"drafter : {roles[0]!r} ({drafter.model})")
    print(f"reviewer: {roles[1]!r} ({reviewer.model})")

    out_dir.mkdir(parents=True, exist_ok=True)
    revised_dir = out_dir / "revised"
    revised_dir.mkdir(exist_ok=True)

    trajectories: dict[str, list[dict]] = {cid: [] for cid in docs}
    live = dict(docs)

    for rnd in range(1, args.rounds + 1):
        print()
        print(f"round {rnd}: {len(live)} document(s) outstanding")
        records = []
        n_approve = n_reject = 0
        for cid, doc in sorted(live.items()):
            prompt = render_for_review(doc, semantics.get(cid))
            try:
                reply = reviewer.chat(REVIEW_SYSTEM, prompt,
                                      temperature=0.0, max_tokens=3000)
            except Exception as exc:  # noqa: BLE001 - one bad call must not stop the run
                print(f"  {cid}: review call failed ({exc})")
                continue
            raw = parse_json_object(reply)
            if raw is None:
                print(f"  {cid}: reviewer reply was not a JSON object; treating as reject")
                raw = {"verdict": "reject", "severity": "minor",
                       "overall_note": "unparseable reviewer reply"}
            rec = normalise_verdict(raw, cid)
            rec["round"] = rnd
            records.append(rec)
            trajectories[cid].append(rec)
            if rec["verdict"] == "approve":
                n_approve += 1
            else:
                n_reject += 1

        rec_path = out_dir / f"round_{rnd:02d}_review.jsonl"
        with open(rec_path, "w", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"  approve {n_approve}  reject {n_reject}  -> {rec_path.name}")

        # Approved documents leave the pool.
        next_live = {}
        if not args.review_only and rnd < args.rounds:
            for cid in sorted(live):
                rec = next((r for r in records if r["category_id"] == cid), None)
                if rec is None:
                    next_live[cid] = live[cid]
                    continue
                if rec["verdict"] == "approve":
                    continue
                issues = json.dumps(rec.get("issues") or [], ensure_ascii=False)
                prompt = (
                    f"{render_for_review(live[cid], semantics.get(cid))}\n\n"
                    f"reviewer issues:\n{issues}\n\n"
                    f"overall note: {rec.get('overall_note', '')}"
                )
                try:
                    reply = drafter.chat(REVISE_SYSTEM, prompt,
                                         temperature=0.0, max_tokens=4000)
                except Exception as exc:  # noqa: BLE001
                    print(f"  {cid}: revision call failed ({exc}); keeping current version")
                    next_live[cid] = live[cid]
                    continue
                revised = parse_json_object(reply)
                if revised is None:
                    print(f"  {cid}: revision reply was not JSON; keeping current version")
                    next_live[cid] = live[cid]
                    continue
                revised["category_id"] = cid
                revised.setdefault("oas_version", live[cid].get("oas_version", "0.2.0"))
                (revised_dir / f"{cid}.json").write_text(
                    json.dumps(revised, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8")
                next_live[cid] = revised
        else:
            next_live = {cid: live[cid] for cid in live
                         if not any(r["category_id"] == cid and r["verdict"] == "approve"
                                    for r in records)}
        live = next_live
        if not live:
            print("  every document approved; stopping early")
            break

    manifest = build_manifest(trajectories, args.rounds)
    man_path = out_dir / "oas_manifest.jsonl"
    with open(man_path, "w", encoding="utf-8") as fh:
        for rec in manifest:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    approved = sum(1 for r in manifest if r["approve_round"] is not None)
    print()
    print(f"wrote review records to {out_dir}")
    print(f"  manifest: {man_path.name}  ({len(manifest)} classes)")
    print(f"  approved by some round: {approved}  ({C.pct(approved, len(manifest))})")
    print(f"  never approved        : {len(manifest) - approved}")
    print()
    print("Recompute the paper's §VI-H numbers from this manifest with:")
    print(f"  python s8_multi_round.py --manifest {man_path}")
    print()
    print("A fresh run will not reproduce 134/163: the reviewer is a sampled model,")
    print("not a deterministic function, and the shipped count is what one particular")
    print("loop produced.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
