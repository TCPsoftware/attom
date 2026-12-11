#!/usr/bin/env python3
"""Fig. 3 — Jaccard similarity of class signatures.

Histogram of pairwise Jaccard similarity over all unordered class pairs, with the
cumulative distribution on a second axis. The horizontal read is the one the
paper makes: most pairs share little, but a fifth sit above the 0.3 threshold the
admission protocol uses to flag a pair for review.

Reads ``data/overlap_matrix.csv``; computes the median, mean, zero-share and
threshold counts itself rather than hard-coding them.

Run:
    python figures/make_fig3_jaccard.py [--out DIR]

Writes ``fig3_jaccard_hist_ecdf.pdf`` and ``.png``. If matplotlib is missing the
script says so and exits non-zero rather than producing a partial file.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import _common as C  # noqa: E402

THRESHOLD = 0.3


def load_pairs() -> list[float]:
    path = C.require(C.DATA_DIR / "overlap_matrix.csv")
    with open(path, newline="", encoding="utf-8-sig") as fh:
        return [float(row["jaccard"]) for row in csv.DictReader(fh)]


def plot(jaccards: list[float], out_dir: Path) -> list[Path]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        from matplotlib.ticker import PercentFormatter
    except ImportError:
        raise SystemExit(
            "matplotlib is required for figures: pip install -r requirements.txt"
        )

    # Okabe-Ito, colour-blind safe; two colours only, since there are two series.
    blue, verm = "#0072B2", "#D55E00"
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
        "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })

    j = np.array(jaccards)
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    ax.hist(j, bins=np.linspace(0, 1, 41), color=blue, edgecolor="white",
            lw=0.35, zorder=2)
    ax.set_xlabel("Jaccard similarity of discriminative-element signatures")
    ax.set_ylabel("Class pairs", color="0.25")
    ax.set_xlim(0, 1)
    ax.yaxis.grid(True, lw=0.4, color="0.88", zorder=0)
    ax.set_axisbelow(True)

    ax2 = ax.twinx()
    xs = np.sort(j)
    ax2.plot(xs, np.arange(1, len(xs) + 1) / len(xs), color=verm, lw=1.2, zorder=4)
    ax2.set_ylabel("Cumulative share", color=verm, fontsize=7.5)
    ax2.tick_params(axis="y", labelcolor=verm, labelsize=6.5)
    ax2.set_ylim(0, 1.02)
    ax2.yaxis.set_major_formatter(PercentFormatter(1.0, decimals=0))
    ax2.spines["right"].set_visible(True)
    ax2.spines["right"].set_color(verm)
    ax2.spines["right"].set_linewidth(0.6)

    ax.axvline(THRESHOLD, color="0.35", lw=0.8, ls=(0, (3, 2)), zorder=5)

    over = int((j > THRESHOLD).sum())
    zero = int((j == 0.0).sum())
    ymax = ax.get_ylim()[1]
    ax.annotate(f"threshold {THRESHOLD}\n{over:,} pairs ({C.pct(over, len(j))})",
                xy=(THRESHOLD, ymax * 0.28), xytext=(0.455, ymax * 0.28),
                fontsize=6.3, color="0.25", linespacing=1.2, va="center", ha="left",
                arrowprops=dict(arrowstyle="-", lw=0.5, color="0.5"))
    ax.text(0.42, ymax * 0.62,
            f"{C.pct(zero, len(j))} of all pairs share\nno signature element (at $J=0$)",
            fontsize=6.3, color="0.25", linespacing=1.2, va="top", ha="left")
    ax.set_title(
        f"Median {statistics.median(j):.3f}, mean {statistics.mean(j):.3f} "
        f"over {len(j):,} pairs",
        pad=4, fontsize=7.5,
    )

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in (".pdf", ".png"):
        path = out_dir / ("fig3_jaccard_hist_ecdf" + suffix)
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
    jaccards = load_pairs()

    C.section("Fig. 3 inputs")
    print(f"  pairs     : {len(jaccards):,}")
    print(f"  median    : {statistics.median(jaccards):.3f}")
    print(f"  mean      : {statistics.mean(jaccards):.3f}")
    print(f"  above {THRESHOLD} : {sum(1 for x in jaccards if x > THRESHOLD):,}")

    written = plot(jaccards, out_dir)
    C.section("Written")
    for path in written:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
