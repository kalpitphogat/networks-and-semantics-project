"""Figures for slide 8 (centrality and human navigation) of the presentation.

    python scripts/09_slide8_figures.py

All data come from results/hubs.csv (written by the notebook, section 7).
writes
  results/figures/s8_hubs_scatter.png  figure 08 redrawn from the same data, with plain labels: expected traffic
                                       through shortest paths against observed human traffic, one dot per article
  results/figures/s8_routes.png        an illustrative example (NOT data) of a human route and a shortest path
  results/figures/s8_us_bars.png       United States: observed human traffic against expected shortest-path traffic
  results/figures/s8_corr_bars.png     Spearman correlation of human traffic with five measures
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wikinav import data, plots  # noqa: E402

ACCENT, BLUE, HUMAN, HILITE, GREY, INK, INK2 = "#1f4e79", plots.C[0], plots.C[7], plots.C[1], "#8a8a8a", "#1a1a1a", "#444444"
OUT = data.FIGURES


def scatter(df):
    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(5.45, 4.4))
    x, y = df.expected_share * 100, df.human_share * 100
    m = (x > 0) & (y > 0)
    ax.scatter(x[m], y[m], s=8, color=BLUE, alpha=0.30, linewidths=0)
    lo, hi = 0.002, max(x.max(), y.max()) * 1.6
    ax.plot([lo, hi], [lo, hi], color=INK, ls="--", lw=1.2)
    ax.text(0.03, 0.03, "Observed = Expected", rotation=38, rotation_mode="anchor", fontsize=10.5, color=INK, ha="center",
            va="center", bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.9), zorder=3)
    ax.text(0.0028, 9, "Over-used\nby humans", fontsize=12, fontweight="bold", color=HUMAN, va="top")
    ax.text(5, 0.0032, "Under-used\nby humans", fontsize=12, fontweight="bold", color=GREY, ha="right", va="bottom")
    labels = {"United States": (-10, 2, "right"), "North America": (-10, 9, "right"), "Animal": (-12, -2, "right"),
              "Plant": (-10, -9, "right"), "Argentina": (9, -6, "left")}
    for name, (dx, dy, ha) in labels.items():
        r = df[df.article == name].iloc[0]
        px_, py_ = r.expected_share * 100, r.human_share * 100
        ax.scatter([px_], [py_], s=46, color=HILITE, edgecolors="white", linewidths=1.0, zorder=4)
        ax.annotate(name, (px_, py_), xytext=(dx, dy), textcoords="offset points", ha=ha, va="center",
                    fontsize=11, fontweight="bold", color=INK, zorder=5)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    ticks = [0.01, 0.1, 1, 10]
    for axis in (ax.xaxis, ax.yaxis):
        axis.set_ticks(ticks); axis.set_ticklabels([f"{t:g}%" for t in ticks]); axis.set_minor_formatter(plt.NullFormatter())
    ax.set_xlabel("Expected traffic through shortest paths\n(% of the same games)")
    ax.set_ylabel("Observed human traffic\n(% of completed games)")
    ax.set_title("Each dot is one Wikipedia article (log scales)", fontsize=11, loc="left", color=INK2, fontweight="normal")
    fig.tight_layout()
    fig.savefig(OUT / "s8_hubs_scatter.png", dpi=220)
    plt.close(fig)


def routes():
    plt.rcParams.update({"font.size": 10})
    fig, ax = plt.subplots(figsize=(3.05, 1.45))
    P = {"S": (0.0, 0.5), "B": (0.78, 1.05), "I": (2.22, 1.05), "T": (3.0, 0.5), "X": (1.5, -0.05)}
    for a, b in [("S", "B"), ("B", "I"), ("I", "T")]:
        ax.annotate("", P[b], P[a], arrowprops=dict(arrowstyle="-|>", color=HUMAN, lw=1.8, shrinkA=6, shrinkB=6))
    for a, b in [("S", "X"), ("X", "T")]:
        ax.annotate("", P[b], P[a], arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6, ls="--", shrinkA=6, shrinkB=6))
    for k, (px_, py_) in P.items():
        ax.scatter([px_], [py_], s=70, color=HUMAN if k in "BI" else INK if k == "X" else ACCENT, zorder=3)
    ax.text(-0.14, 0.5, "Source", ha="right", va="center", fontsize=9.5, color=INK)
    ax.text(3.14, 0.5, "Target", ha="left", va="center", fontsize=9.5, color=INK)
    ax.text(0.78, 1.24, "Broad concept", ha="center", va="bottom", fontsize=9.5, color=INK)
    ax.text(2.22, 1.24, "Intermediate", ha="center", va="bottom", fontsize=9.5, color=INK)
    ax.text(1.5, -0.25, "Shortcut article", ha="center", va="top", fontsize=9.5, color=INK)
    ax.text(1.5, 0.74, "Human route", ha="center", va="center", fontsize=9.5, fontweight="bold", color=HUMAN)
    ax.text(1.5, 0.36, "Shortest path", ha="center", va="center", fontsize=9.5, fontweight="bold", color=INK)
    ax.set_xlim(-0.95, 3.95); ax.set_ylim(-0.62, 1.55); ax.set_axis_off()
    fig.text(0.99, 0.01, "Illustrative example", ha="right", fontsize=8.5, style="italic", color=INK2)
    fig.tight_layout(pad=0.1)
    fig.savefig(OUT / "s8_routes.png", dpi=220)
    plt.close(fig)


def us_bars(df):
    r = df[df.article == "United States"].iloc[0]
    obs, exp = r.human_share * 100, r.expected_share * 100
    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(6.1, 0.95))
    ax.barh([1, 0], [obs, exp], color=[HUMAN, GREY], height=0.62)
    for yy, v in [(1, obs), (0, exp)]:
        ax.text(v + 0.3, yy, f"{v:.1f}%", va="center", fontsize=11.5, fontweight="bold", color=INK)
    ax.set_yticks([1, 0], ["Observed (human games)", "Expected (shortest paths)"])
    ax.tick_params(axis="y", length=0, labelsize=11)
    ax.set_xlim(0, obs * 1.25); ax.set_xticks([]); ax.grid(False)
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.set_title(f"United States: used {obs / exp:.2f}× as often as expected", loc="left", fontsize=12, fontweight="bold", color=INK)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "s8_us_bars.png", dpi=220)
    plt.close(fig)
    return obs, exp


def corr_bars(df):
    measures = [("PageRank", "pagerank"), ("Expected traffic", "expected_traffic"), ("In-degree", "in_degree"),
                ("Betweenness", "betweenness"), ("Out-degree", "out_degree")]
    vals = [(lab, spearmanr(df.human_traffic, df[c]).correlation) for lab, c in measures]
    plt.rcParams.update({"font.size": 10.5})
    fig, ax = plt.subplots(figsize=(3.4, 1.75))
    ys = list(range(len(vals)))[::-1]
    ax.barh(ys, [v for _, v in vals], color=[ACCENT] * 4 + [GREY], height=0.62)
    for yy, (_, v) in zip(ys, vals):
        ax.text(v + 0.02, yy, f"{v:.2f}", va="center", fontsize=10.5, fontweight="bold", color=INK)
    ax.set_yticks(ys, [lab for lab, _ in vals]); ax.tick_params(axis="y", length=0, labelsize=10.5)
    ax.set_xlim(0, 1.12); ax.set_xticks([]); ax.grid(False)
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.set_title("Spearman correlation with human traffic", loc="left", fontsize=11, fontweight="bold", color=INK)
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "s8_corr_bars.png", dpi=220)
    plt.close(fig)
    return vals


def main() -> None:
    plots.style()
    df = pd.read_csv(data.RESULTS / "hubs.csv")
    scatter(df)
    routes()
    obs, exp = us_bars(df)
    vals = corr_bars(df)
    print(f"United States {obs:.2f}% vs {exp:.2f}% (x{obs / exp:.2f}); " + ", ".join(f"{k} {v:.3f}" for k, v in vals))
    print("wrote results/figures/s8_hubs_scatter.png, s8_routes.png, s8_us_bars.png, s8_corr_bars.png")


if __name__ == "__main__":
    main()
