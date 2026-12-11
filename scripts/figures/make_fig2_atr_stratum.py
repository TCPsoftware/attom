#!/usr/bin/env python3
"""Fig. 2 — ATR rule coverage, overall and by ATD-relation stratum.

The figure the paper uses for its stratified control. Coverage is lowest in the
stratum most faithful to ATD's own abstraction level, which is what makes the
19.0% headline hard to explain away as an artefact of a finer partition.

Counts are computed from ``data/atr_coverage.jsonl``, not hard-coded.

Run:
    python figures/make_fig2_atr_stratum.py [--out DIR]

Writes ``fig2_atr_coverage_by_stratum.pdf`` and ``.png``.
"""

from __future__ import annotations

import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import _common as C  # noqa: E402

ORDER = ["equivalent", "refined", "extended", "reorganized"]
LABEL = {
    "equivalent": "ATD-\nequivalent",
    "refined": "Refined",
    "extended": "Extended",
    "reorganized": "Reorga-\nnized",
}


def tally() -> dict[str, tuple[int, int]]:
    rows = C.read_jsonl(C.require(C.DATA_DIR / "atr_coverage.jsonl"))
    out: dict[str, list[int]] = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        key = (r.get("atd_relation") or "").replace("ATD-", "") or "unknown"
        out[key][1] += 1
        if r["atr_relation"] == "ATR-covered":
            out[key][0] += 1
    return {k: (v[0], v[1]) for k, v in out.items()}


def plot(tally_map: dict[str, tuple[int, int]], out_dir: Path) -> list[Path]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
    except ImportError:
        raise SystemExit("matplotlib is required: pip install -r requirements.txt")

    blue, verm = "#0072B2", "#D55E00"
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
        "xtick.labelsize": 6.5, "ytick.labelsize": 7,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })

    total_cov = sum(v[0] for v in tally_map.values())
    total_all = sum(v[1] for v in tally_map.values())
    overall = 100.0 * total_cov / total_all

    labels = ["All\nclasses"] + [LABEL[k] for k in ORDER if k in tally_map]
    rates = [overall] + [100.0 * tally_map[k][0] / tally_map[k][1] for k in ORDER if k in tally_map]
    fraction = [f"{total_cov}/{total_all}"] + [
        f"{tally_map[k][0]}/{tally_map[k][1]}" for k in ORDER if k in tally_map
    ]

    fig, ax = plt.subplots(figsize=(3.5, 2.45))
    xs = np.arange(len(labels))
    colours = ["0.45"] + [blue] * (len(labels) - 1)
    # highlight the lowest bar, which is the finding
    lo = min(range(1, len(rates)), key=lambda i: rates[i]) if len(rates) > 1 else 0
    colours[lo] = verm
    bars = ax.bar(xs, rates, width=0.62, color=colours, zorder=3)

    for bar, rate, frac in zip(bars, rates, fraction):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.2,
                f"{rate:.1f}%", ha="center", va="bottom", fontsize=6.8, color="0.2")
        ax.text(bar.get_x() + bar.get_width() / 2, 1.2,
                frac, ha="center", va="bottom", fontsize=6.0, color="white")

    ax.set_xticks(xs)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Classes covered by ATR rules (%)")
    ax.set_ylim(0, max(rates) * 1.18)
    # the axis label already says "(%)", so tick marks stay bare numbers
    ax.set_yticks([0, 10, 20, 30, 40, 50])
    ax.yaxis.grid(True, lw=0.4, color="0.88", zorder=0)
    ax.set_axisbelow(True)

    ax.set_title("Coverage is lowest where classes are most faithful to ATD",
                 pad=4, fontsize=7.2)

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in (".pdf", ".png"):
        path = out_dir / ("fig2_atr_coverage_by_stratum" + suffix)
        fig.savefig(path, dpi=300 if suffix == ".png" else None)
        written.append(path)
    plt.close(fig)
    return written


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", metavar="DIR", default=None,
                    help="Output directory (default: scripts/_out/figures)")
    args = ap.parse_args(argv)

    out_dir = Path(args.out) if args.out else C.default_output("figures")
    t = tally()

    C.section("Fig. 2 inputs")
    print(f"  {'stratum':<14s}{'covered':>10s}{'rate':>9s}")
    for k in ORDER:
        if k in t:
            cov, tot = t[k]
            print(f"  {k:<14s}{cov:>4d}/{tot:<5d}{C.pct(cov, tot):>9s}")
    cov = sum(v[0] for v in t.values())
    tot = sum(v[1] for v in t.values())
    print(f"  {'overall':<14s}{cov:>4d}/{tot:<5d}{C.pct(cov, tot):>9s}")

    written = plot(t, out_dir)
    C.section("Written")
    for path in written:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
