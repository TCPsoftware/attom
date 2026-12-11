#!/usr/bin/env python3
"""Fetch the upstream data sources this repository depends on.

Reads ``data_sources.json`` (next to this script) and obtains each source into a
target directory, verifying every artifact against the hash or commit recorded
there. Three mechanisms are supported, matching how each upstream actually
publishes:

``git``
    Clone at a full commit SHA (not a tag -- tags can be moved upstream). After
    checkout the resolved HEAD is compared character-by-character with the
    recorded commit.

``hf_dataset_git``
    Same as ``git`` but for a HuggingFace dataset repository. Honours
    ``HF_ENDPOINT`` so a mirror works.

``release_asset`` / ``http_files``
    Download each recorded URL and verify the sha256. Used for upstreams that
    publish files rather than repositories.

Nothing is downloaded unless ``--allow-download`` is given. Without it the
script only inspects what is already on disk, which is the default because a
user who already has the data should not pay for a network round trip.

No absolute path is hard-coded anywhere: the target directory is always taken
from ``--data-dir`` (or per-source overrides), and a missing directory is a
hard error with instructions rather than a silent fallback.

Usage
-----
    # What do I already have?
    python fetch_data.py --data-dir ./data --status

    # Verify existing files only; never touches the network.
    python fetch_data.py --data-dir ./data --verify-only

    # Fetch everything (explicit opt-in to network access).
    python fetch_data.py --data-dir ./data --all --allow-download

    # Fetch one source.
    python fetch_data.py --data-dir ./data --source mitre_atlas --allow-download

    # Use a copy you already have elsewhere; no download, no copying.
    python fetch_data.py --data-dir /path/to/existing --status
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SPEC = HERE / "data_sources.json"

OK = "ok"
MISSING = "missing"
HASH_MISMATCH = "hash_mismatch"
NOT_PINNED = "not_pinned"


# --------------------------------------------------------------------------
# hashing helpers
# --------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(path: Path) -> str:
    """Git object hash for a file's contents.

    Note this is *not* sha1(content): git prefixes the header ``blob <len>\\0``.
    Working-tree files can also differ from the committed blob when
    ``core.autocrlf`` rewrites line endings, so prefer ``git hash-object`` /
    ``git ls-tree`` over recomputing from the working tree.
    """
    data = path.read_bytes()
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(data))
    h.update(data)
    return h.hexdigest()


# --------------------------------------------------------------------------
# subprocess helpers
# --------------------------------------------------------------------------

def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(cmd)}\n"
            f"stdout: {proc.stdout.strip()}\nstderr: {proc.stderr.strip()}"
        )
    return proc


def git_available() -> bool:
    return shutil.which("git") is not None


# --------------------------------------------------------------------------
# status reporting
# --------------------------------------------------------------------------

class Report:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def add(self, source: str, status: str, detail: str) -> None:
        self.rows.append((source, status, detail))

    def print(self) -> None:
        if not self.rows:
            print("nothing checked")
            return
        width = max(len(r[0]) for r in self.rows) + 2
        bad = 0
        for source, status, detail in self.rows:
            print(f"{source:<{width}}{status:<14}{detail}")
            if status in (MISSING, HASH_MISMATCH):
                bad += 1
        print()
        print(f"{len(self.rows)} source(s) checked, {bad} needing attention")


# --------------------------------------------------------------------------
# per-kind checks
# --------------------------------------------------------------------------

def check_git(spec: dict, target: Path) -> tuple[str, str]:
    commit = spec.get("commit")
    if not commit:
        return NOT_PINNED, "no commit recorded; cannot verify"
    if not (target / ".git").exists():
        return MISSING, f"not cloned at {target}"
    if not git_available():
        return NOT_PINNED, "git not on PATH; cannot verify commit"
    proc = run(["git", "-C", str(target), "rev-parse", "HEAD"], check=False)
    if proc.returncode != 0:
        return MISSING, "not a git checkout"
    head = proc.stdout.strip()
    if head == commit:
        return OK, f"HEAD {head[:12]}"
    return HASH_MISMATCH, f"HEAD {head[:12]} != pinned {commit[:12]}"


def check_files(spec: dict, target: Path) -> tuple[str, str]:
    files = spec.get("files") or []
    if not files:
        return MISSING, "no files listed in spec"
    good = bad = absent = 0
    for f in files:
        path = target / f["name"]
        if not path.exists():
            absent += 1
            continue
        if sha256_file(path) == f["sha256"]:
            good += 1
        else:
            bad += 1
    if absent and not good and not bad:
        return MISSING, f"0/{len(files)} present"
    if bad:
        return HASH_MISMATCH, f"{good} ok, {bad} hash mismatch, {absent} absent"
    if absent:
        return MISSING, f"{good} ok, {absent} absent"
    return OK, f"{good}/{len(files)} verified"


def check_tree(spec: dict, target: Path) -> tuple[str, str]:
    """Verify a non-git working tree against recorded git blob hashes.

    Some upstreams ship as plain zip archives, so the local copy has no ``.git``
    and ``rev-parse`` is impossible. When the spec records probe blobs (the git
    object hash of a few files at the pinned commit) the tree can still be tied
    to that commit offline: recompute the blob hash of each probe file.

    This is weaker than a full clone -- it proves the probed files match the
    commit, not every file -- so the caller is told which mode was used.
    """
    probes = (spec.get("verified_by") or {}).get("blobs") or {}
    if not probes:
        return NOT_PINNED, "not a git checkout and no probe blobs recorded"
    matched = 0
    failed = []
    absent = []
    for rel, want in probes.items():
        path = target / rel
        if not path.exists():
            absent.append(rel)
            continue
        if git_blob_sha1(path) == want:
            matched += 1
        else:
            failed.append(rel)
    if failed:
        return HASH_MISMATCH, f"{matched} ok, {len(failed)} mismatch ({', '.join(failed[:2])})"
    if absent:
        return MISSING, f"{matched} ok, {len(absent)} probe file(s) absent"
    return OK, f"{matched} probe blob(s) match commit"


def check_source(name: str, spec: dict, target: Path) -> tuple[str, str]:
    if name == "event_benchmarks" or ("kind" not in spec and isinstance(spec, dict)):
        # composite container: check each child against its own resolved directory
        parts = []
        worst = OK
        root = target.parent if target.name == "event_benchmarks" else target
        for sub, sub_spec in spec.items():
            if not isinstance(sub_spec, dict):
                continue
            sub_target = resolve_target(root, sub, sub_spec)
            status, _detail = check_source(sub, sub_spec, sub_target)
            parts.append(f"{sub}:{status}")
            if status != OK:
                worst = MISSING
        if worst == OK:
            return OK, f"{len(parts)} benchmark(s) ok"
        return worst, ", ".join(p for p in parts if not p.endswith(":" + OK))

    kind = spec.get("kind")
    if kind in ("git", "hf_dataset_git"):
        status, detail = check_git(spec, target)
        if status == MISSING and target.exists():
            # upstream shipped as a plain archive rather than a repo checkout
            tree_status, tree_detail = check_tree(spec, target)
            if tree_status != NOT_PINNED:
                return tree_status, f"(plain tree) {tree_detail}"
        return status, detail
    if kind in ("release_asset", "http_files"):
        return check_files(spec, target)
    if kind == "http_zip":
        pinning = spec.get("pinning")
        zip_path = target / (name + ".zip")
        if not zip_path.exists():
            return MISSING, "zip not present"
        if pinning == "none_upstream_changed":
            upstream = (spec.get("upstream_state") or {}).get("current_upstream", {})
            want = upstream.get("zip_sha256")
            if not want:
                return NOT_PINNED, "upstream changed and no hash recorded"
            got = sha256_file(zip_path)
            if got == want:
                return OK, "matches current upstream (author snapshot differs)"
            return HASH_MISMATCH, f"{got[:12]} != current upstream {want[:12]}"
        want = spec.get("sha256")
        if not want:
            return NOT_PINNED, "no hash recorded"
        return (OK, "sha256 ok") if sha256_file(zip_path) == want else (HASH_MISMATCH, "sha256 differs")
    return NOT_PINNED, f"unknown kind {kind!r}"


# --------------------------------------------------------------------------
# per-kind fetches
# --------------------------------------------------------------------------

def fetch_git(name: str, spec: dict, target: Path, log) -> None:
    commit = spec.get("commit")
    repo = spec.get("repo")
    if not commit or not repo:
        raise RuntimeError(f"{name}: spec needs both 'repo' and 'commit'")
    if target.exists():
        status, detail = check_git(spec, target)
        if status == OK:
            log(f"{name}: already at {commit[:12]}, skipping clone")
            return
        log(f"{name}: existing checkout is {detail}; removing and re-cloning")
        shutil.rmtree(target)

    target.parent.mkdir(parents=True, exist_ok=True)
    log(f"{name}: cloning {repo} (blob-filtered) ...")
    run(["git", "clone", "--filter=blob:none", "--no-checkout", repo, str(target)])

    sparse = spec.get("sparse_paths")
    if sparse:
        log(f"{name}: restricting to {sparse}")
        run(["git", "-C", str(target), "sparse-checkout", "init", "--cone"])
        run(["git", "-C", str(target), "sparse-checkout", "set", *sparse])

    log(f"{name}: checking out {commit[:12]} ...")
    run(["git", "-C", str(target), "checkout", "--quiet", commit])

    head = run(["git", "-C", str(target), "rev-parse", "HEAD"]).stdout.strip()
    if head != commit:
        raise RuntimeError(f"{name}: HEAD {head} != pinned commit {commit}")
    log(f"{name}: verified HEAD == {commit[:12]}")


def fetch_hf(name: str, spec: dict, target: Path, log) -> None:
    endpoint = os.environ.get("HF_ENDPOINT", "https://huggingface.co").rstrip("/")
    repo = spec.get("repo", "")
    # turn https://huggingface.co/datasets/org/name into endpoint-relative form
    rel = repo.split("huggingface.co/", 1)[-1].lstrip("/")
    clone_url = f"{endpoint}/{rel}"
    commit = spec.get("commit")
    if target.exists():
        status, detail = check_git(spec, target)
        if status == OK:
            log(f"{name}: already at {commit[:12]}, skipping clone")
            return
        shutil.rmtree(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    log(f"{name}: cloning {clone_url} via HF_ENDPOINT")
    run(["git", "clone", "--filter=blob:none", "--no-checkout", clone_url, str(target)])
    run(["git", "-C", str(target), "checkout", "--quiet", commit])
    head = run(["git", "-C", str(target), "rev-parse", "HEAD"]).stdout.strip()
    if head != commit:
        raise RuntimeError(f"{name}: HEAD {head} != pinned commit {commit}")
    log(f"{name}: verified HEAD == {commit[:12]}")


def download(url: str, dest: Path) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "attom-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as out:
        shutil.copyfileobj(resp, out)
    tmp.replace(dest)
    return sha256_file(dest)


def fetch_files(name: str, spec: dict, target: Path, log) -> None:
    for f in spec.get("files") or []:
        dest = target / f["name"]
        if dest.exists() and sha256_file(dest) == f["sha256"]:
            log(f"{name}: {f['name']} already verified, skipping")
            continue
        log(f"{name}: downloading {f['name']} ...")
        got = download(f["url"], dest)
        if got != f["sha256"]:
            rolling = "ROLLING url" in str(spec.get("warning", ""))
            hint = (
                " The upstream url is rolling, so a mismatch means the upstream "
                "version has moved on -- decide whether to bump the baseline "
                "in data_sources.json rather than accepting it."
                if rolling else ""
            )
            raise RuntimeError(
                f"{name}: {f['name']} sha256 mismatch\n  expected {f['sha256']}\n  got      {got}{hint}"
            )
        log(f"{name}: {f['name']} verified")


def fetch_zip(name: str, spec: dict, target: Path, log) -> None:
    url = spec.get("url")
    if not url:
        raise RuntimeError(f"{name}: no url in spec")
    dest = target / (name + ".zip")

    upstream = (spec.get("upstream_state") or {}).get("current_upstream") or {}
    want = upstream.get("zip_sha256") or spec.get("sha256")

    if dest.exists():
        got = sha256_file(dest)
        if want and got == want:
            log(f"{name}: zip already present and verified")
            return

    if spec.get("pinning") == "none_upstream_changed":
        st = spec.get("upstream_state") or {}
        a = st.get("author_snapshot", {})
        c = st.get("current_upstream", {})
        print()
        print(f"[warn] {name}: upstream has changed since the author's snapshot.")
        print(f"       author  : {a.get('n_files'):>6} files, zip sha256 {str(a.get('zip_sha256'))[:12]}")
        print(f"       current : {c.get('n_files'):>6} files, zip sha256 {str(c.get('zip_sha256'))[:12]}"
              f"  (strict subset, "
              f"{(a.get('n_files') or 0) - (c.get('n_files') or 0)} files removed)")
        print("       There is no way to retrieve the author's original snapshot; the upstream")
        print("       provides no git history and the author has no local copy to redistribute.")
        print(f"       {st.get('paper_impact','')}")
        print()

    log(f"{name}: downloading zip ...")
    got = download(url, dest)
    if want and got != want:
        raise RuntimeError(
            f"{name}: zip sha256 mismatch\n  expected {want}\n  got      {got}"
        )
    log(f"{name}: zip verified")


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def load_spec(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"spec not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def source_items(spec: dict):
    skip = {"schema_version", "generated", "generated_from", "notes"}
    for name, value in spec.items():
        if name in skip:
            continue
        yield name, value


def flatten(items, prefix=""):
    """Yield (dotted_name, spec) for every addressable source.

    ``event_benchmarks`` is a container whose children are themselves sources;
    callers can address either the container or one child by dotted name.
    """
    for name, value in items:
        full = f"{prefix}{name}"
        if name == "event_benchmarks" and isinstance(value, dict):
            yield full, value  # container itself is addressable
            for sub, sub_spec in flatten(value.items(), prefix=""):
                yield f"{full}.{sub}", sub_spec
        else:
            yield full, value


def select(items, wanted: list[str]):
    """Resolve --source selections (top-level names or dotted child names)."""
    flat = dict(flatten(items))
    unknown = [w for w in wanted if w not in flat]
    if unknown:
        raise SystemExit(
            f"unknown source(s): {sorted(unknown)}\n"
            f"available: {sorted(flat)}"
        )
    return [(w, flat[w]) for w in wanted]


def resolve_target(data_dir: Path, name: str, spec: dict) -> Path:
    """Pick the directory holding this source.

    ``--data-dir`` is allowed to be either of two layouts:

    * a managed root this script created, where each source lives at its dotted
      name (``<root>/event_benchmarks/MCPTox``);
    * a directory the user already had, where sources may sit at the top level
      under their upstream folder name (``<root>/MCPTox-Benchmark(git)``).

    The second form is what makes "reuse the copy I already have" work without
    asking the user to rearrange anything. ``local_dirs`` in the spec lists the
    directory names a source is known to appear under.
    """
    dotted = data_dir / name.replace(".", os.sep)
    if dotted.exists():
        return dotted

    leaf = name.split(".")[-1]
    candidates = list(spec.get("local_dirs") or [])
    if not candidates:
        candidates = [leaf]

    for parent in (data_dir, data_dir / "event_benchmarks"):
        for cand in candidates:
            probe = parent / cand
            if probe.exists():
                return probe
    return dotted


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Fetch and verify the upstream data sources used by this repository.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("--data-dir", metavar="PATH",
                    help="Directory to place sources in, or an existing directory to reuse. Required.")
    ap.add_argument("--spec", metavar="PATH", default=str(DEFAULT_SPEC),
                    help=f"Pinning manifest (default: {DEFAULT_SPEC.name})")
    ap.add_argument("--source", action="append", metavar="NAME",
                    help="Only handle this source (repeatable).")
    ap.add_argument("--all", action="store_true", help="Handle every source in the spec.")
    ap.add_argument("--status", action="store_true", help="Report what is present. Default action.")
    ap.add_argument("--verify-only", action="store_true",
                    help="Verify what is on disk and never touch the network.")
    ap.add_argument("--allow-download", action="store_true",
                    help="Permit network access. Without this, missing sources are reported, not fetched.")
    ap.add_argument("--quiet", action="store_true", help="Only print the final report.")
    args = ap.parse_args(argv)

    if not args.data_dir:
        ap.error("--data-dir is required; this script never assumes a default location")

    data_dir = Path(args.data_dir).expanduser().resolve()
    spec = load_spec(Path(args.spec))

    items = list(source_items(spec))

    if args.source:
        chosen = select(items, args.source)
    else:
        chosen = [(n, v) for n, v in items]

    log = (lambda msg: None) if args.quiet else (lambda msg: print(msg))

    report = Report()

    if args.verify_only or args.status or not args.allow_download:
        for name, src_spec in chosen:
            target = resolve_target(data_dir, name, src_spec)
            status, detail = check_source(name.split(".")[-1], src_spec, target)
            report.add(name, status, detail)
        report.print()

        pending = [r for r in report.rows if r[1] != OK]
        if pending and not args.allow_download and not args.verify_only:
            print()
            print("Some sources are not available locally. To download them, re-run with")
            print("--allow-download. To reuse a copy you already have, pass --data-dir")
            print("pointing at it. To only check, use --verify-only.")
        return 0 if not pending else 1

    # fetch mode
    for name, src_spec in chosen:
        target = resolve_target(data_dir, name, src_spec)
        kind = src_spec.get("kind")
        leaf = name.split(".")[-1]
        try:
            if kind == "git":
                fetch_git(leaf, src_spec, target, log)
            elif kind == "hf_dataset_git":
                fetch_hf(leaf, src_spec, target, log)
            elif kind in ("release_asset", "http_files"):
                fetch_files(leaf, src_spec, target, log)
            elif kind == "http_zip":
                fetch_zip(leaf, src_spec, target, log)
            else:
                report.add(name, NOT_PINNED, f"unsupported kind {kind!r}")
                continue
        except Exception as exc:  # noqa: BLE001 - report and continue
            report.add(name, MISSING, str(exc).splitlines()[0])
            continue
        status, detail = check_source(leaf, src_spec, target)
        report.add(name, status, detail)

    print()
    report.print()
    return 0 if all(r[1] == OK for r in report.rows) else 1


if __name__ == "__main__":
    sys.exit(main())
