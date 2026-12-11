#!/usr/bin/env python3
"""Shared helpers for the reproduction scripts in this directory.

Everything here is deliberately small and dependency-free: the scripts in this
repository recompute the paper's numbers from the shipped data, so the fewer
moving parts the better.

Two conventions hold throughout:

* **No absolute paths.** Every path is resolved relative to the repository root,
  which is discovered from this file's location. External data (upstream
  sources, rule indexes, benchmark corpora) is never assumed to be anywhere in
  particular; callers receive its location from the command line.
* **No network, no models.** These scripts are arithmetic over files. Anything
  that needs a model or a download is out of scope here and lives in
  ``fetch_data.py``.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Iterable, Iterator

# --------------------------------------------------------------------------
# repository layout
# --------------------------------------------------------------------------

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent

DATA_DIR = REPO_ROOT / "data"
OAS_DIR = REPO_ROOT / "oas"
TAXONOMY_DIR = REPO_ROOT / "taxonomy"
RULES_DIR = REPO_ROOT / "rules"

#: Scratch root for anything a script materialises. Ignored by version control
#: (see ../.gitignore). Nothing shipped in this repository is ever written here,
#: and nothing here is written over a shipped file.
OUT_DIR = SCRIPTS_DIR / "_out"


def default_output(name: str) -> Path:
    """Where a re-run should write its result when the caller gives no path.

    Deliberately *not* inside ``data/``: that directory holds the frozen result
    the paper reports, and a fresh model run would silently disagree with it.
    """
    return OUT_DIR / name


def require(path: Path, hint: str = "") -> Path:
    """Fail loudly with an actionable message rather than raising FileNotFoundError."""
    if not path.exists():
        msg = f"required path not found: {path}"
        if hint:
            msg += f"\n  {hint}"
        raise SystemExit(msg)
    return path


# --------------------------------------------------------------------------
# loading
# --------------------------------------------------------------------------

def read_jsonl(path: Path) -> list[dict]:
    """Read a JSON Lines file, skipping blank lines."""
    out = []
    with open(path, encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{lineno}: invalid JSON ({exc})") from exc
    return out


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def iter_json_dir(directory: Path, pattern: str = "*.json") -> Iterator[dict]:
    """Yield each JSON document in a directory, in sorted filename order."""
    for path in sorted(directory.glob(pattern)):
        yield read_json(path)


# --------------------------------------------------------------------------
# the four dimensions
# --------------------------------------------------------------------------

#: The eleven observation points, in the canonical order used by the paper.
OBS_POINTS = [
    "prompt",
    "tool_description",
    "skill_code",
    "tool_call",
    "tool_response",
    "inter_agent_message",
    "memory_write",
    "trace",
    "data_flow",
    "screen_state",
    "payment_mandate",
]

#: The five element types carried by every discriminative element.
ELEMENT_TYPES = [
    "semantic",
    "behavior_sequence",
    "data_flow",
    "exact_string",
    "code_ast",
]

#: The four dimensions. ``obspoints`` is set-valued; the other three are scalar.
DIMENSIONS = ["surface", "mechanism", "effect", "obspoints"]

#: The three dimensions that form the observation key used for clustering.
KEY_DIMENSIONS = ["surface", "mechanism", "obspoints"]


def observation_key(phi: dict) -> tuple:
    """Hashable observation key of an entry or class: (surface, mechanism, obspoints)."""
    pts = phi.get("obspoints") or []
    return (phi.get("surface"), phi.get("mechanism"), tuple(sorted(pts)))


# --------------------------------------------------------------------------
# hashing
# --------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def file_tree_fingerprint(directory: Path, skip_dirs: Iterable[str] = ("__pycache__",)) -> str:
    """Stable fingerprint of a directory's contents.

    Files are listed by relative path in sorted order, hashed individually, then
    the ``<path>:<sha256>`` lines are hashed together. Use this to detect whether
    a copy of a dataset has changed when no commit hash is available.
    """
    skip = set(skip_dirs) | {".git"}
    lines = []
    for path in sorted(p for p in directory.rglob("*") if p.is_file()):
        if any(part in skip for part in path.relative_to(directory).parts):
            continue
        rel = path.relative_to(directory).as_posix()
        lines.append(f"{rel}:{sha256_file(path)}")
    blob = "\n".join(lines).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


# --------------------------------------------------------------------------
# reporting
# --------------------------------------------------------------------------

def section(title: str) -> None:
    print()
    print(title)
    print("-" * len(title))


def table(rows: Iterable[Iterable], headers: Iterable[str] | None = None) -> None:
    """Print a simple aligned table."""
    rows = [[str(c) for c in row] for row in rows]
    if headers:
        rows = [[str(h) for h in headers]] + rows
    if not rows:
        return
    widths = [max(len(row[i]) for row in rows) for i in range(len(rows[0]))]
    for idx, row in enumerate(rows):
        line = "  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row))
        print(line)
        if headers and idx == 0:
            print("  ".join("-" * w for w in widths))


def pct(numerator: int, denominator: int, digits: int = 1) -> str:
    if denominator == 0:
        return "n/a"
    return f"{100.0 * numerator / denominator:.{digits}f}%"


def write_output(name: str, payload) -> Path:
    """Write a result to ``scripts/_out/<name>`` for inspection."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    if isinstance(payload, (dict, list)):
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        path.write_text(str(payload), encoding="utf-8")
    return path
