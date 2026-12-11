#!/usr/bin/env python3
"""§VI-A — Building the entry file: five sources into one flat list.

This is the first stage of the pipeline. It reads the five upstream sources as
they ship and emits one JSON Lines file with a uniform shape: one record per
source entry, carrying the id, the name and the definition the later stages
consume. The decomposition stage then adds the four dimensions.

Why a separate stage
--------------------
The five sources do not share a delivery format: ATLAS is a YAML release asset,
ATD a JSON specification, AVID forty individual JSON files, CWE an XML-derived
inventory, and OWASP ASI an HTML page with no per-entry definitions. Flattening
them is a real step with real decisions in it, and folding it into the
decomposition stage would hide those decisions inside a model prompt.

Normalisation applied here, and why
-----------------------------------
The released class definitions are not byte-identical to the upstream text. Two
mechanical transformations sit in between, both reconstructed from the data and
both verified: ``scripts/s3b_class_semantics.py`` applies the same two rules and
reproduces all 105 single-member classes exactly from this file.

* **Markdown links.** ATLAS, ATD, AVID and CWE prose carries link syntax such as
  ``[Reconnaissance](/tactics/AML.TA0002)``. The label is kept, the target
  dropped, and runs of spaces collapse to one.
* **Lifted sentences.** OWASP ASI publishes no per-entry definition, so the
  sentence describing each item is lifted from the official page. The lift leaves
  an en dash where a hyphen belongs, ``e.g`` without its period, and a space
  before clause punctuation. Those are fixed here; the provenance prefix that
  marks such a definition as lifted is added later, by the class-semantics stage.

Run:
    python s1a_build_entries.py --sources DIR --output PATH
    python s1a_build_entries.py --sources DIR --output PATH --check data/entries.jsonl

``--check`` compares the freshly built file against a reference and reports the
first difference per source, which is how the normalisation above was verified.

Input
-----
``--sources`` is a directory holding the five sources in the layout
``fetch_data.py`` produces (or one you already have, with the same folder names):

    <sources>/mitre_atlas/parsed/techniques_*.jsonl
    <sources>/atd/raw/atd-techniques.json
    <sources>/avid/raw/vuln_*.json
    <sources>/cwe/parsed/inventory.json
    <sources>/owasp_asi/raw/*.html

Output
------
JSON Lines with ``source``, ``source_id``, ``name`` and ``definition`` per record,
356 records in total. ``data/entries.jsonl`` in this repository **is** that
output, so a reader who cannot fetch the upstreams can start from it.
"""

from __future__ import annotations

import argparse
import glob
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common as C  # noqa: E402

TOTAL_ENTRIES = 356

_MD_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")

#: OWASP ASI has no per-entry definition. These are the ten item titles, which the
#: page states as headings rather than as data. Kept here rather than parsed out of
#: the HTML because the page marks them up as bold spans with no structural cue.
OWASP_TITLES = {
    "ASI01:2026": "Agent Goal Hijack",
    "ASI02:2026": "Tool Misuse & Exploitation",
    "ASI03:2026": "Identity & Privilege Abuse",
    "ASI04:2026": "Agentic Supply Chain Vulnerabilities",
    "ASI05:2026": "Unexpected Code Execution",
    "ASI06:2026": "Memory & Context Poisoning",
    "ASI07:2026": "Insecure Inter-Agent Communication",
    "ASI08:2026": "Cascading Failures",
    "ASI09:2026": "Human-Agent Trust Exploitation",
    "ASI10:2026": "Rogue Agents",
}


# --------------------------------------------------------------------------
# normalisation
# --------------------------------------------------------------------------

def clean_prose(text: str) -> str:
    """ATLAS / ATD / AVID / CWE: drop link targets, collapse runs of spaces."""
    text = _MD_LINK.sub(r"\1", text or "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def clean_owasp_sentence(text: str) -> str:
    """OWASP ASI: repair what lifting a sentence out of HTML leaves behind."""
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


# --------------------------------------------------------------------------
# per-source readers
# --------------------------------------------------------------------------

def read_atlas(root: Path) -> list[dict]:
    """Read the ATLAS techniques file the source declares as current.

    A source tree can hold several version snapshots side by side (this one keeps
    2026.07, 2026.08 and 2026.09), so picking by glob would silently concatenate
    them. ``CURRENT_VERSION.json`` names the file to use; fall back to the
    highest version only when that manifest is absent.
    """
    parsed = root / "parsed"
    manifest = parsed / "CURRENT_VERSION.json"
    path = None
    if manifest.exists():
        try:
            meta = json.loads(manifest.read_text(encoding="utf-8"))
            declared = meta.get("current_techniques_file")
            if declared:
                cand = root / declared
                if cand.exists():
                    path = cand
        except json.JSONDecodeError:
            pass
    if path is None:
        hits = sorted(parsed.glob("techniques*.jsonl"))
        if not hits:
            raise SystemExit(
                f"no ATLAS techniques file under {parsed}\n"
                "  Expected techniques_v<version>.jsonl from fetch_data.py --source mitre_atlas"
            )
        path = hits[-1]

    out = []
    for rec in C.read_jsonl(path):
        out.append({
            "source": "atlas",
            "source_id": rec.get("id"),
            "name": clean_prose(rec.get("name")),
            "definition": clean_prose(rec.get("description")),
        })
    return out


def read_atd(root: Path) -> list[dict]:
    path = root / "raw" / "atd-techniques.json"
    if not path.exists():
        raise SystemExit(f"not found: {path}\n  fetch_data.py --source atd")
    obj = json.loads(path.read_text(encoding="utf-8"))
    techniques = obj.get("techniques") if isinstance(obj, dict) else obj
    if not isinstance(techniques, list):
        raise SystemExit(f"{path}: expected a 'techniques' array")
    return [{
        "source": "atd",
        "source_id": t.get("atd_id") or t.get("id"),
        "name": clean_prose(t.get("title") or t.get("name")),
        "definition": clean_prose(t.get("description")),
    } for t in techniques]


def read_avid(root: Path) -> list[dict]:
    files = sorted(glob.glob(str(root / "raw" / "vuln_*.json")))
    if not files:
        raise SystemExit(f"no vuln_*.json under {root}/raw/\n  fetch_data.py --source avid")
    out = []
    for path in files:
        rec = json.loads(Path(path).read_text(encoding="utf-8"))
        vid = (rec.get("metadata") or {}).get("vuln_id")
        problem = rec.get("problemtype") or {}
        description = problem.get("description") or {}
        name = description.get("value") if isinstance(description, dict) else description
        body = rec.get("description")
        if isinstance(body, dict):
            body = body.get("value")
        out.append({
            "source": "avid",
            "source_id": vid,
            "name": clean_prose(name),
            "definition": clean_prose(body),
        })
    return out


def read_cwe(root: Path) -> list[dict]:
    path = root / "parsed" / "inventory.json"
    if not path.exists():
        raise SystemExit(f"not found: {path}\n  fetch_data.py --source cwe")
    inv = json.loads(path.read_text(encoding="utf-8"))
    items = inv.get("view_1448_items")
    if not items:
        raise SystemExit(
            f"{path}: no 'view_1448_items'.\n"
            "  That key holds the 17 AI/ML view weaknesses this pipeline uses."
        )
    return [{
        "source": "cwe",
        "source_id": it.get("cwe_id"),
        "name": clean_prose(it.get("name")),
        "definition": clean_prose(it.get("description")),
    } for it in items]


def read_owasp(root: Path) -> list[dict]:
    """Lift each item's sentence from the official page.

    The page marks identifiers up inside bold spans, so the text has to be
    stripped of tags before the id can be located; and a sentence can carry two
    items joined by ", and ", in which case only the clause with this item's
    identifier belongs to it. ``clean_owasp_sentence`` handles the second part.
    """
    pages = sorted(root.glob("raw/*.html"))
    if not pages:
        raise SystemExit(f"no *.html under {root}/raw/\n  fetch_data.py --source owasp_asi")
    text = ""
    for path in pages:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        clean = re.sub(r"<[^>]+>", "", raw)
        text += " " + html.unescape(clean)
    text = re.sub(r"\s+", " ", text)

    out = []
    for asi_id, title in OWASP_TITLES.items():
        short = asi_id.split(":")[0]
        idx = text.find(short)
        if idx < 0:
            out.append({"source": "owasp_asi", "source_id": asi_id,
                        "name": title, "definition": ""})
            continue
        start = text.rfind(". ", 0, idx)
        start = 0 if start < 0 else start + 2
        end = text.find(")", idx)
        sentence = text[start:end + 1] if end > 0 else ""
        out.append({
            "source": "owasp_asi",
            "source_id": asi_id,
            "name": title,
            "definition": clean_owasp_sentence(sentence),
        })
    return out


READERS = {
    "mitre_atlas": read_atlas,
    "atd": read_atd,
    "avid": read_avid,
    "cwe": read_cwe,
    "owasp_asi": read_owasp,
}


# --------------------------------------------------------------------------
# entry point
# --------------------------------------------------------------------------

def build(sources: Path) -> list[dict]:
    records: list[dict] = []
    for name, reader in READERS.items():
        root = sources / name
        if not root.is_dir():
            raise SystemExit(
                f"missing source directory: {root}\n"
                f"  Fetch it with: python fetch_data.py --data-dir {sources} "
                f"--source {name} --allow-download\n"
                "  Or start from data/entries.jsonl, which is the output of this "
                "stage and ships with the repository."
            )
        part = reader(root)
        empty = sum(1 for r in part if not r.get("definition"))
        print(f"  {name:<12s} {len(part):>4d} entries"
              + (f"  ({empty} without a definition)" if empty else ""))
        records.extend(part)
    return records


def check(built: list[dict], reference: Path) -> int:
    """Compare a fresh build against a reference file, per source."""
    if not reference.exists():
        raise SystemExit(f"reference not found: {reference}")
    ref = {(r.get("source"), r.get("source_id")): r for r in C.read_jsonl(reference)}
    mine = {(r.get("source"), r.get("source_id")): r for r in built}

    only_ref = sorted(set(ref) - set(mine))
    only_mine = sorted(set(mine) - set(ref))
    differing = []
    for key in sorted(set(ref) & set(mine)):
        for field in ("name", "definition"):
            if (ref[key].get(field) or "") != (mine[key].get(field) or ""):
                differing.append((key, field))
                break

    print()
    print(f"reference : {reference}  ({len(ref)} entries)")
    print(f"rebuilt   : {len(mine)} entries")
    print(f"  identical          : {len(set(ref) & set(mine)) - len(differing)}")
    print(f"  differing          : {len(differing)}")
    print(f"  only in reference  : {len(only_ref)}")
    print(f"  only in rebuild    : {len(only_mine)}")
    for key, field in differing[:10]:
        print(f"    {key[0]}/{key[1]}: {field} differs")
        a = (ref[key].get(field) or "")
        b = (mine.get(key, {}).get(field) or "")
        for i in range(min(len(a), len(b))):
            if a[i] != b[i]:
                print(f"      ref: ...{a[max(0, i - 40):i + 40]!r}")
                print(f"      new: ...{b[max(0, i - 40):i + 40]!r}")
                break
        else:
            print(f"      length {len(a)} vs {len(b)}")
    for key in only_ref[:5]:
        print(f"    only in reference: {key[0]}/{key[1]}")
    for key in only_mine[:5]:
        print(f"    only in rebuild  : {key[0]}/{key[1]}")

    ok = not differing and not only_ref and not only_mine
    print()
    print("RESULT:", "identical to the reference" if ok else "DIFFERS — see above")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Build the flat entry file from the five upstream sources.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--sources", metavar="DIR", required=True,
                    help="Directory holding the five source folders.")
    ap.add_argument("--output", metavar="PATH", default=None,
                    help="Where to write the entries. Defaults to "
                         "scripts/_out/entries.jsonl. Writing over "
                         "data/entries.jsonl is refused unless --force.")
    ap.add_argument("--check", metavar="PATH", default=None,
                    help="Compare the build against a reference file.")
    ap.add_argument("--force", action="store_true",
                    help="Allow writing to data/entries.jsonl.")
    args = ap.parse_args(argv)

    sources = Path(args.sources)
    if not sources.is_dir():
        raise SystemExit(f"not a directory: {sources}")

    print(f"sources: {sources}")
    print("reading:")
    records = build(sources)
    total = len(records)
    print()
    print(f"total: {total} entries")
    if total != TOTAL_ENTRIES:
        print(f"  warning: the paper's corpus is {TOTAL_ENTRIES} entries, got {total}.")
        print("  A mismatch usually means a source is at a different version than the")
        print("  one pinned in data_sources.json. Check with fetch_data.py --status.")

    if args.check:
        return check(records, Path(args.check))

    out_path = (Path(args.output).resolve() if args.output
                else C.default_output("entries.jsonl").resolve())
    shipped = (C.DATA_DIR / "entries.jsonl").resolve()
    if out_path == shipped and not args.force:
        raise SystemExit(
            f"refusing to overwrite {shipped} without --force.\n"
            "  That file is the shipped stage output. Omit --output to write to\n"
            "  scripts/_out/ instead, then compare with --check."
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print()
    print(f"wrote {out_path}  ({out_path.stat().st_size} B)")
    print()
    print("Next: the decomposition stage consumes this file.")
    print("  python s1b_decompose.py --input <this file> --allow-llm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
