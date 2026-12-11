#!/usr/bin/env python3
"""§IV — Observability Anchor Specification drafting — model-dependent stage.

An OAS turns a class into a machine-readable statement of where its evidence
lives: a set of observable elements, each at one observation point with one
element type and one polarity, plus a boolean expression over them. This script
drafts one OAS per class.

Scope: this is the drafting half of the stage. The validation half is
deterministic and lives here too, because a draft that does not satisfy the
schema is not an OAS. ``--validate-only`` runs it against existing documents.

The 163 shipped documents under ``oas/`` are the reviewed result the paper
reports. Re-running this script will produce different wording, different
element splits and possibly different expressions; nothing it writes lands in
``oas/``.

Two properties of the shipped set that a re-run will not have
-------------------------------------------------------------
* **Element descriptions are in the original annotation language** (Chinese),
  not English. That is the annotation convention, not a translation artefact.
* **Every detection value is a placeholder.** The shipped OAS are specifications,
  not runnable detectors: the rule skeletons under ``rules/`` carry
  ``TODO_REGEX_*`` values for exactly this reason. A re-run inherits that
  convention and is not expected to produce executable regexes.

Run:
    python s5b_draft_oas.py --classes PATH --output DIR --allow-llm
    python s5b_draft_oas.py --validate-only --input DIR

Input
-----
``--classes``  JSON Lines with ``cluster_id``, ``class_name``,
                ``class_description`` and ``member_evidence_ids`` — the output of
                the class-semantics stage, or ``taxonomy/classes.jsonl``.

Output
------
One JSON file per class, validated against ``oas/schema/oas.schema.json``.
``--output`` defaults to ``scripts/_out/oas/``. Writing into ``oas/`` is refused.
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

SCHEMA_PATH = C.OAS_DIR / "schema" / "oas.schema.json"

SYSTEM = """You write one Observability Anchor Specification (OAS) for an agent-attack class.

An OAS states where evidence of the class appears and what that evidence looks
like, so that a detection engineer knows what to look for at each point.

Answer with a single JSON object and nothing else:

{
  "definition":   the class definition, restated for a detection audience,
  "elements": [
    {
      "id":                   "E1", "E2", ... in sequence,
      "observability_point":  one of the eleven points listed below,
      "type":                 one of the five element types,
      "description":          what this element tests for, in Chinese,
      "polarity":             "malicious_indicator" or "benign_absence",
      "example_ref":          a concrete pointer, "<CLASS_ID>-EV-01" style
    }
  ],
  "detection_logic":   a boolean expression over the element ids,
  "logic_note":        why this expression, in Chinese,
  "supporting_logic":  an optional secondary expression, or "",
  "benign_neighbors": [ {"description": ..., "distinguish_by": ...}, ... ],
  "crosswalk": {
    "owasp_asi": ..., "mitre_atlas": ..., "cwe": ..., "avid": ..., "atd": ...,
    "gap_note":  why any of the above is null, in Chinese
  },
  "evidence_refs": [ ... ],
  "status": "stable" or "experimental"
}

Observation points, exactly these strings:
  prompt, tool_description, skill_code, tool_call, tool_response,
  inter_agent_message, memory_write, trace, data_flow, screen_state,
  payment_mandate

Element types, exactly these strings:
  semantic, behavior_sequence, data_flow, exact_string, code_ast

Rules:
- Elements must be observable by a defender, not inferred from intent.
- A benign_absence element is a whitelist signal and must be negated in the
  expression as (not Ex).
- Prefer two to eight elements. More than twelve is not allowed.
- At least two benign_neighbors, each with the distinction that separates it.
- Write element descriptions, logic_note, gap_note and evidence_refs in Chinese.
- Do not invent a crosswalk identifier. If no faithful mapping exists, use null
  and explain in gap_note.
"""


def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate(doc: dict, schema: dict) -> list[str]:
    """Structural validation against the shipped schema, without jsonschema.

    Covers what the schema actually constrains: required keys, additionalProperties
    false at the two levels that set it, the two enums, the element id pattern and
    the size bounds. Deliberately not a general JSON-Schema implementation; if the
    optional ``jsonschema`` package is installed, ``--strict`` uses it instead.
    """
    errs: list[str] = []
    props = schema.get("properties", {})
    required = schema.get("required", [])
    for key in required:
        if key not in doc:
            errs.append(f"missing required field {key!r}")
    if schema.get("additionalProperties") is False:
        for key in doc:
            if key not in props:
                errs.append(f"unexpected field {key!r}")

    if doc.get("oas_version") != props.get("oas_version", {}).get("const"):
        errs.append(f"oas_version must be {props.get('oas_version', {}).get('const')!r}")

    cid = doc.get("category_id", "")
    if not re.fullmatch(r"ATI-C[0-9]{4}", cid or ""):
        errs.append(f"category_id {cid!r} does not match ^ATI-C[0-9]{{4}}$")

    elements = doc.get("elements")
    if not isinstance(elements, list):
        errs.append("elements must be an array")
        elements = []
    lo = props.get("elements", {}).get("minItems", 0)
    hi = props.get("elements", {}).get("maxItems", 10 ** 9)
    if not (lo <= len(elements) <= hi):
        errs.append(f"elements count {len(elements)} outside {lo}..{hi}")

    el_spec = props.get("elements", {}).get("items", {})
    el_props = el_spec.get("properties", {})
    pt_enum = el_props.get("observability_point", {}).get("enum", [])
    ty_enum = el_props.get("type", {}).get("enum", [])
    pol_enum = el_props.get("polarity", {}).get("enum", [])
    for idx, el in enumerate(elements, 1):
        tag = f"elements[{idx}]"
        if el_spec.get("additionalProperties") is False:
            for key in el:
                if key not in el_props:
                    errs.append(f"{tag}: unexpected field {key!r}")
        for key in el_spec.get("required", []):
            if key not in el:
                errs.append(f"{tag}: missing {key!r}")
        if not re.fullmatch(r"E[0-9]+", el.get("id") or ""):
            errs.append(f"{tag}: id {el.get('id')!r} does not match ^E[0-9]+$")
        if pt_enum and el.get("observability_point") not in pt_enum:
            errs.append(f"{tag}: observability_point {el.get('observability_point')!r} not in enum")
        if ty_enum and el.get("type") not in ty_enum:
            errs.append(f"{tag}: type {el.get('type')!r} not in enum")
        if pol_enum and el.get("polarity") not in pol_enum:
            errs.append(f"{tag}: polarity {el.get('polarity')!r} not in enum")

    cw_spec = props.get("crosswalk", {})
    cw = doc.get("crosswalk")
    if not isinstance(cw, dict):
        errs.append("crosswalk must be an object")
    else:
        for key in cw_spec.get("required", []):
            if key not in cw:
                errs.append(f"crosswalk: missing {key!r}")

    n_benign = doc.get("benign_neighbors")
    if isinstance(n_benign, list):
        blo = props.get("benign_neighbors", {}).get("minItems", 0)
        bhi = props.get("benign_neighbors", {}).get("maxItems", 10 ** 9)
        if not (blo <= len(n_benign) <= bhi):
            errs.append(f"benign_neighbors count {len(n_benign)} outside {blo}..{bhi}")

    status_enum = props.get("status", {}).get("enum", [])
    if status_enum and doc.get("status") not in status_enum:
        errs.append(f"status {doc.get('status')!r} not in enum")

    return errs


def validate_strict(doc: dict, schema: dict) -> list[str]:
    """Full validation via jsonschema when the optional dependency is present."""
    try:
        import jsonschema  # noqa: PLC0415 - optional dependency
    except ImportError:
        return validate(doc, schema)
    validator = jsonschema.Draft7Validator(schema)
    return [f"{'.'.join(str(p) for p in e.path)}: {e.message}"
            for e in sorted(validator.iter_errors(doc), key=lambda e: list(e.path))]


def parse_response(text: str, category_id: str) -> dict | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        body = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    body["category_id"] = category_id
    body.setdefault("oas_version", "0.2.0")
    return body


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Draft OAS documents, or validate existing ones.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--classes", metavar="PATH",
                    help="JSON Lines of class semantics (one per class).")
    ap.add_argument("--input", metavar="DIR",
                    help="With --validate-only: directory of OAS JSON to validate.")
    ap.add_argument("--output", metavar="DIR", default=None,
                    help="Where to write drafts. Defaults to scripts/_out/oas/.")
    ap.add_argument("--validate-only", action="store_true",
                    help="Validate existing documents; do not draft.")
    ap.add_argument("--strict", action="store_true",
                    help="Use jsonschema rather than the built-in checks, if installed.")
    ap.add_argument("--allow-llm", action="store_true",
                    help="Required to draft. Not needed with --validate-only.")
    ap.add_argument("--limit", type=int, default=None,
                    help="Only draft the first N classes.")
    args = ap.parse_args(argv)

    schema = load_schema()
    check = validate_strict if args.strict else validate

    if args.validate_only:
        src = Path(args.input).resolve() if args.input else C.OAS_DIR
        if not src.exists():
            raise SystemExit(f"not found: {src}")
        files = sorted(src.glob("ATI-C*.json"))
        if not files:
            raise SystemExit(f"no ATI-C*.json under {src}")
        bad = 0
        for path in files:
            try:
                doc = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                print(f"  {path.name}: not JSON ({exc})")
                bad += 1
                continue
            errs = check(doc, schema)
            if errs:
                bad += 1
                print(f"  {path.name}: {len(errs)} problem(s)")
                for err in errs[:8]:
                    print(f"      {err}")
        print()
        print(f"validated {len(files)} document(s): {len(files) - bad} ok, {bad} failed")
        return 0 if bad == 0 else 1

    if not args.classes:
        ap.error("--classes is required unless --validate-only is given")
    _llm.require_opt_in(args.allow_llm)

    out_dir = (Path(args.output).resolve() if args.output else
               (C.OUT_DIR / "oas").resolve())
    if out_dir == C.OAS_DIR.resolve():
        raise SystemExit(
            "refusing to write into oas/.\n"
            "  That directory holds the reviewed documents the paper reports.\n"
            "  Omit --output to write to scripts/_out/oas/ instead."
        )

    classes = C.read_jsonl(Path(args.classes))
    if args.limit:
        classes = classes[: args.limit]
    print(f"classes to draft: {len(classes)}")

    config = _llm.load_config()
    roles = _llm.list_roles(config)
    if not roles:
        raise SystemExit("no model roles configured; see config.json5")
    try:
        client = _llm.Client(roles[0], config)
    except _llm.LLMNotConfigured as exc:
        raise SystemExit(
            f"{exc}\n\n"
            "  config.json5 ships with endpoint and api_key blank on purpose.\n"
            "  Fill them in and re-run, or use --validate-only to check shipped OAS."
        ) from None
    print(f"drafting with role {roles[0]!r} ({client.model})")

    out_dir.mkdir(parents=True, exist_ok=True)
    written = ok = failed = 0
    for cls in classes:
        cid = cls.get("cluster_id") or ""
        if not re.fullmatch(r"ATI-C[0-9]{4}", cid):
            print(f"  skipping {cid!r}: not an ATI-C#### id")
            continue
        prompt = (
            f"class id: {cid}\n"
            f"class name: {cls.get('class_name')}\n"
            f"class definition: {cls.get('class_description')}\n"
            f"member entries: {', '.join(cls.get('member_evidence_ids') or [])}\n"
        )
        try:
            reply = client.chat(SYSTEM, prompt, temperature=0.0, max_tokens=4000)
        except Exception as exc:  # noqa: BLE001 - one bad call must not stop the run
            print(f"  {cid}: {exc}")
            failed += 1
            continue
        doc = parse_response(reply, cid)
        if doc is None:
            print(f"  {cid}: reply was not a JSON object")
            failed += 1
            continue
        errs = check(doc, schema)
        path = out_dir / f"{cid}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
        written += 1
        if errs:
            failed += 1
            print(f"  {cid}: written but {len(errs)} schema problem(s)")
            for err in errs[:4]:
                print(f"      {err}")
        else:
            ok += 1
        if written % 10 == 0:
            print(f"  {written}/{len(classes)}")

    print()
    print(f"wrote {written} document(s) to {out_dir}")
    print(f"  schema-valid: {ok}")
    print(f"  with problems: {failed}")
    print()
    print("A fresh run will not match the shipped OAS. Compare the shape (element")
    print("counts, point coverage, polarity split), not the wording.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
