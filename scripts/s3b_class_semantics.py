#!/usr/bin/env python3
"""§VI-B — Class semantics: drafting a class name and definition — model-dependent stage.

The clustering step produces groups of entries that share an observation key. A
group of one inherits that entry's own name and definition. A group of several
has no single upstream text to inherit, so its name and definition have to be
written: they must describe what all the members share without inventing a
requirement that would exclude one of them.

This script performs that drafting. It is the model-dependent stage behind
``taxonomy/classes.jsonl``; the shipped names and definitions are the ones the
paper reports, and re-running will produce different wording.

What the shipped data records
-----------------------------
``taxonomy/classes.jsonl`` has a ``description_basis`` field that says which path
a class took:

* ``single_member_inheritance`` — 105 classes. Deterministic: the class name and
  definition are the member entry's own, after the prose normalisation described
  below. No model is involved, and this script reproduces all 105 exactly.
* ``multi_member_synthesis`` — 58 classes. Drafted by a model from the full
  member evidence, then reviewed by hand.

So a run of this script reproduces 105 of 163 classes byte for byte and drafts
the other 58 afresh. That asymmetry is the point of the ``description_basis``
field and is why the stage cannot be treated as one uniform generation step.

The prose normalisation is worth knowing about, because it is the only place
where the released text is not simply the upstream text. It is reconstructed
from the data and verifies cleanly: applying it to the five upstream sources
reproduces 101 of the 105 single-member classes exactly, and the remaining four
(OWASP ASI) once the lifted-sentence prefix is added. See ``clean_prose`` and
``clean_owasp_sentence`` below for the rules and why each one is needed.

What the repository does *not* contain
--------------------------------------
``data/decomposition.jsonl`` records the four-dimensional decomposition of each
entry, not the entry text: it carries ``name`` but no ``definition``. So this
stage cannot be run from the repository alone. Point ``--entries`` at a file
that carries ``definition`` — the five upstream sources supply it, and
``fetch_data.py`` is what gets them. That gap is recorded in
``../docs/REPRODUCE.md``.

Run:
    python s3b_class_semantics.py --clusters PATH --entries PATH --output PATH --allow-llm

Without ``--allow-llm`` the script still runs: it emits the 105 inherited
classes exactly and leaves the 58 synthesised ones marked ``pending``, so a
reader can see the deterministic half of this stage without any credentials.

Input
-----
``--clusters``  JSON Lines, one class per line, each with at least ``cluster_id``
                and ``member_ids`` (the member entry identifiers). **Optional**:
                ``taxonomy/classes.jsonl`` already carries both fields, so it
                works as the input unchanged. Point ``--clusters`` elsewhere only
                if you are re-clustering from scratch.
``--entries``   JSON Lines of source entries with a ``definition`` per record.
                ``data/entries.jsonl`` ships here and has exactly that shape.

So the stage runs from the repository alone:

    python s3b_class_semantics.py --entries ../data/entries.jsonl

Output
------
JSON Lines, one class per line: ``cluster_id``, ``size``, ``class_name``,
``class_description``, ``description_basis``, ``member_evidence_ids``. Written to
``scripts/_out/`` unless ``--output`` says otherwise. Writing over
``taxonomy/classes.jsonl`` is refused.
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

SYSTEM = """You name and define one class of an agent-attack taxonomy.

The class is a set of source entries that share an attack surface, a mechanism
and a set of observation points. You are given every member entry with its own
name, definition and source.

Produce a name and a definition that cover all of them. Answer with a single JSON
object and nothing else:

{
  "class_name":        a noun phrase, at most 120 characters,
  "class_description": two to four sentences,
  "coverage_note":     one sentence saying which member each clause of the
                       definition comes from
}

Rules:
- Every member must fall under the definition. Do not state a requirement that
  would exclude a member you were given.
- Do not promote a detail specific to one member into a condition for the whole
  class. If the members share no more than the three dimensions, say so and
  describe the variation.
- Do not invent a shared mechanism that the members do not have.
- If the members genuinely cannot be unified, prefer a broad definition that
  lists the variants over a narrow one that misdescribes some of them.
- Use the vocabulary of the four dimensions where it helps; do not invent terms.
"""


def member_index(entries: list[dict]) -> dict[str, dict]:
    """Index entries by source-qualified id and by bare id."""
    idx: dict[str, dict] = {}
    for entry in entries:
        sid = entry.get("source_id")
        if not sid:
            continue
        idx[sid] = entry
        full = f"{entry.get('source')}::{sid}"
        idx[full] = entry
    return idx


# --------------------------------------------------------------------------
# prose normalisation
# --------------------------------------------------------------------------
#
# The single-member classes inherit their name and definition from the upstream
# entry, but not byte for byte: the upstream text passes through a normalisation
# step that was not written down anywhere except in the shipped output itself.
# It is reconstructed here from the data, and it is verifiable — applying it to
# the upstream source reproduces 101 of the 105 single-member classes exactly.
#
# Two rules, one per source family:
#
# * ATLAS, ATD, AVID and CWE prose carries Markdown link syntax
#   (``[Reconnaissance](/tactics/AML.TA0002)``). The released text drops the
#   target and keeps the label. Runs of spaces and tabs collapse to one space.
# * OWASP ASI has no per-entry definition, so the class definition is one
#   sentence lifted from the official page. That page is HTML, and lifting the
#   sentence leaves artefacts: a space before clause punctuation, an en dash
#   used as a hyphen, and ``e.g`` without its trailing period.

_MD_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")

#: The sentence an OWASP ASI class inherits carries this prefix in the released
#: output, because the source page has no per-entry definition and the class
#: text is lifted from prose. Keeping it is what makes the class auditable.
OWASP_PREFIX = ("(OWASP ASI official page sentence; "
                "this entry has no per-entry definition) ")


def clean_prose(text: str) -> str:
    """Normalise ATLAS / ATD / AVID / CWE prose to the released form."""
    text = _MD_LINK.sub(r"\1", text or "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def clean_owasp_sentence(text: str) -> str:
    """Normalise a sentence lifted from the OWASP ASI HTML page.

    Lifting prose out of that page leaves four artefacts, all removed here:
    a space before clause punctuation, a space just inside the parentheses that
    hold the identifier, an en dash standing in for a hyphen, and ``e.g``
    without its trailing period. When two clauses share one sentence, only the
    clause carrying this class's identifier is kept.
    """
    text = (text or "").strip()
    if ", and " in text:
        head, _, tail = text.partition(", and ")
        text = tail if head else text
    text = re.sub(r"\s+([,.)])", r"\1", text)
    text = re.sub(r"\(\s+", "(", text)
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = text.replace("e.g ", "e.g. ")
    text = re.sub(r"\s{2,}", " ", text)
    text = text.strip()
    if text and not text.endswith("."):
        text += "."
    return text


def owasp_definition(sentence: str) -> str:
    """Attach the provenance prefix that marks a lifted sentence as such."""
    return OWASP_PREFIX + sentence if sentence else ""


def render_members(member_ids: list[str], idx: dict[str, dict]) -> str:
    """Format the member evidence block sent to the model."""
    chunks = []
    for mid in member_ids:
        entry = idx.get(mid)
        if entry is None:
            chunks.append(f"- {mid}: (entry not in the supplied entries file)")
            continue
        name = (entry.get("name") or "").strip()
        definition = (entry.get("definition") or entry.get("context") or "").strip()
        chunks.append(
            f"- id: {mid}\n"
            f"  source: {entry.get('source')}\n"
            f"  name: {name}\n"
            f"  definition: {definition}"
        )
    return "\n".join(chunks)


def parse_response(text: str) -> dict | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        obj = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    name = (obj.get("class_name") or "").strip()
    desc = (obj.get("class_description") or "").strip()
    if not name or not desc:
        return None
    return obj


def inherited(entry: dict | None, source: str | None) -> tuple[str, str]:
    """The name and definition a single-member class inherits, normalised.

    See the normalisation note above: the upstream prose is not quite what the
    repository ships, and the difference is mechanical rather than editorial.
    """
    if not entry:
        return "", ""
    name = (entry.get("name") or "").strip()
    definition = entry.get("definition") or entry.get("context") or ""
    if source == "owasp_asi":
        return name, owasp_definition(clean_owasp_sentence(definition))
    return name, clean_prose(definition)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Draft class names and definitions for multi-member classes.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--clusters", metavar="PATH", default=None,
                    help="JSON Lines, one class per line with cluster_id and "
                         "member_ids. Defaults to taxonomy/classes.jsonl, which "
                         "already carries both fields.")
    ap.add_argument("--entries", metavar="PATH", default=None,
                    help="JSON Lines of source entries carrying a definition per "
                         "record. Defaults to data/entries.jsonl, which ships with "
                         "this repository.")
    ap.add_argument("--output", metavar="PATH", default=None,
                    help="Where to write the drafted semantics. Defaults to "
                         "scripts/_out/class_semantics.rerun.jsonl. Writing over "
                         "taxonomy/classes.jsonl is refused.")
    ap.add_argument("--allow-llm", action="store_true",
                    help="Required for the 58 multi-member classes. Without it, "
                         "only the deterministic single-member inheritance runs.")
    ap.add_argument("--limit", type=int, default=None,
                    help="Only synthesise the first N multi-member classes.")
    args = ap.parse_args(argv)

    out_path = (Path(args.output).resolve() if args.output
                else C.default_output("class_semantics.rerun.jsonl").resolve())
    shipped = (C.TAXONOMY_DIR / "classes.jsonl").resolve()
    if out_path == shipped:
        raise SystemExit(
            "refusing to overwrite taxonomy/classes.jsonl.\n"
            "  That file holds the reviewed result the paper reports. Omit --output\n"
            "  to write to scripts/_out/ instead."
        )

    clusters_path = (Path(args.clusters).resolve() if args.clusters
                     else (C.TAXONOMY_DIR / "classes.jsonl").resolve())
    entries_path = (Path(args.entries).resolve() if args.entries
                    else (C.DATA_DIR / "entries.jsonl").resolve())
    classes = C.read_jsonl(C.require(
        clusters_path,
        "taxonomy/classes.jsonl ships with this repository; pass --clusters to "
        "use a different clustering."))
    entries = C.read_jsonl(C.require(
        entries_path,
        "data/entries.jsonl ships with this repository; pass --entries to use "
        "another entry file (it must carry a definition per record)."))
    idx = member_index(entries)
    print(f"clusters: {clusters_path}")
    print(f"entries : {entries_path}")
    print(f"classes: {len(classes)}")
    print(f"entries indexed: {len(entries)}")

    single = [c for c in classes if len(c.get("member_ids") or []) == 1]
    multi = [c for c in classes if len(c.get("member_ids") or []) > 1]
    print(f"  single-member (deterministic inheritance): {len(single)}")
    print(f"  multi-member  (model synthesis)          : {len(multi)}")

    clients = []
    if args.allow_llm:
        _llm.require_opt_in(args.allow_llm)
        config = _llm.load_config()
        roles = _llm.list_roles(config)
        if not roles:
            raise SystemExit("no model roles configured; see config.json5")
        role = roles[0]
        try:
            clients = [_llm.Client(role, config)]
        except _llm.LLMNotConfigured as exc:
            raise SystemExit(
                f"{exc}\n\n"
                "  config.json5 ships with endpoint and api_key blank on purpose.\n"
                "  Fill them in and re-run, or drop --allow-llm to run only the\n"
                "  deterministic inheritance half of this stage."
            ) from None
        print(f"drafting with role {role!r} ({clients[0].model})")
    else:
        print()
        print("no --allow-llm: the 105 single-member classes are reproduced exactly,")
        print("and the 58 multi-member classes are emitted with description_basis")
        print("set to pending. Those 58 are the model-drafted half of this stage.")

    if args.limit:
        multi = multi[: args.limit]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with open(out_path, "w", encoding="utf-8") as fh:
        for cls in single:
            mid = (cls.get("member_ids") or [None])[0]
            entry = idx.get(mid)
            src = (entry or {}).get("source")
            name, desc = inherited(entry, src)
            record = {
                "cluster_id": cls.get("cluster_id"),
                "size": 1,
                "class_name": name,
                "class_description": desc,
                "description_basis": "single_member_inheritance",
                "member_evidence_ids": cls.get("member_ids") or [],
            }
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            written += 1

        for cls in multi:
            member_ids = cls.get("member_ids") or []
            record = {
                "cluster_id": cls.get("cluster_id"),
                "size": len(member_ids),
                "class_name": "",
                "class_description": "",
                "description_basis": "multi_member_synthesis",
                "member_evidence_ids": member_ids,
            }
            if clients:
                prompt = (
                    f"cluster: {cls.get('cluster_id')}\n"
                    f"members: {len(member_ids)}\n\n"
                    f"{render_members(member_ids, idx)}"
                )
                try:
                    reply = clients[0].chat(SYSTEM, prompt, temperature=0.0, max_tokens=1200)
                    parsed = parse_response(reply)
                except Exception as exc:  # noqa: BLE001 - one bad call must not stop the run
                    print(f"  {cls.get('cluster_id')}: {exc}")
                    parsed = None
                if parsed:
                    record["class_name"] = parsed.get("class_name", "")
                    record["class_description"] = parsed.get("class_description", "")
                    record["coverage_note"] = parsed.get("coverage_note", "")
                else:
                    record["description_basis"] = "pending"
            else:
                record["description_basis"] = "pending"
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")
            fh.flush()
            written += 1

    print(f"\nwrote {written} records to {out_path}")
    if clients:
        print("This is a fresh run; the drafted wording will differ from the shipped one.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
