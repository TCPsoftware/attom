#!/usr/bin/env python3
"""Fig. 1 — Overview of ATTOM.

A two-panel schematic, not a data plot: panel (a) shows the pipeline from source
entries through decomposition and clustering to classes; panel (b) shows one
class's OAS and how its boolean expression becomes a rule skeleton.

Because it is a diagram there is nothing to recompute. The counts annotated on it
are read from the shipped data so the figure cannot drift away from the tables.

Run:
    python figures/make_fig1_overview.py [--out DIR]

Writes ``fig1_attom_overview.pdf`` and ``.png``. The caption in the paper
describes it as an overview; nothing here is derived from a model.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import _common as C  # noqa: E402


def counts() -> dict[str, int]:
    """The three numbers annotated on the figure, read from shipped data."""
    classes = C.read_jsonl(C.TAXONOMY_DIR / "classes.jsonl")
    entries = C.read_jsonl(C.DATA_DIR / "decomposition.jsonl")
    oas = list(C.iter_json_dir(C.OAS_DIR, "ATI-C*.json"))
    return {"entries": len(entries), "classes": len(classes), "oas": len(oas)}


def plot(n: dict[str, int], out_dir: Path) -> list[Path]:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
    except ImportError:
        raise SystemExit("matplotlib is required: pip install -r requirements.txt")

    blue, verm, green = "#0072B2", "#D55E00", "#009E73"
    grey = "#666666"
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["Times New Roman", "STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "font.size": 7.5,
        "figure.dpi": 120,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })

    fig, (ax_a, ax_b) = plt.subplots(1, 2, figsize=(7.16, 2.35),
                                     gridspec_kw={"width_ratios": [1.15, 1]})

    def box(ax, x, y, w, h, text, edge=blue, face="white", size=6.6):
        ax.add_patch(FancyBboxPatch((x, y), w, h,
                                    boxstyle="round,pad=0.012,rounding_size=0.02",
                                    linewidth=0.7, edgecolor=edge, facecolor=face,
                                    zorder=3))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=size, zorder=4, linespacing=1.3)

    def arrow(ax, x0, y0, x1, y1, colour=grey):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>",
                                     mutation_scale=6, lw=0.65, color=colour, zorder=2))

    # ---------------- panel (a): construction ----------------
    ax_a.set_xlim(0, 1)
    ax_a.set_ylim(0, 1)
    ax_a.axis("off")
    ax_a.set_title("(a) taxonomy construction", fontsize=7.2, pad=3, loc="left")

    box(ax_a, 0.02, 0.60, 0.30, 0.24,
        f"five sources\n{n['entries']} entries")
    box(ax_a, 0.40, 0.60, 0.24, 0.24, "four-dimensional\ndecomposition")
    box(ax_a, 0.72, 0.60, 0.26, 0.24, "mechanism-\nequivalence\nclustering")
    arrow(ax_a, 0.32, 0.72, 0.40, 0.72)
    arrow(ax_a, 0.64, 0.72, 0.72, 0.72)

    box(ax_a, 0.40, 0.20, 0.58, 0.22,
        f"{n['classes']} classes, effect kept as an attribute", edge=green)
    arrow(ax_a, 0.85, 0.60, 0.85, 0.42)
    ax_a.text(0.50, 0.06,
              "surface, mechanism, effect, observation points",
              ha="center", fontsize=6.2, color="0.35", style="italic")

    # ---------------- panel (b): OAS -> rule ----------------
    ax_b.set_xlim(0, 1)
    ax_b.set_ylim(0, 1)
    ax_b.axis("off")
    ax_b.set_title("(b) per-class OAS and compilation", fontsize=7.2, pad=3, loc="left")

    box(ax_b, 0.02, 0.42, 0.44, 0.44,
        "OAS\n\n" + f"{n['oas']} documents\n" +
        "observation points\n+ elements (polarity)\n+ boolean expression",
        edge=verm, size=6.3)
    box(ax_b, 0.54, 0.42, 0.44, 0.44,
        "rule skeleton\n\nboolean expression\n-> rule condition\n\ndetection values\nleft as placeholders",
        edge=grey, size=6.3)
    arrow(ax_b, 0.46, 0.64, 0.54, 0.64, colour=verm)
    ax_b.text(0.50, 0.30,
              "compilation proves the structure transfers,\nnot that a class is detectable",
              ha="center", fontsize=6.0, color="0.35", style="italic", linespacing=1.35)

    fig.subplots_adjust(wspace=0.06)

    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in (".pdf", ".png"):
        path = out_dir / ("fig1_attom_overview" + suffix)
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
    n = counts()

    C.section("Fig. 1 annotations")
    for k, v in n.items():
        print(f"  {k:<10s} {v}")

    written = plot(n, out_dir)
    C.section("Written")
    for path in written:
        print(f"  {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
