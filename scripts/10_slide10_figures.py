"""Figures for slide 10 (robustness and community structure) of the presentation.

    python scripts/10_slide10_figures.py

writes
  results/figures/s10_robustness.png   the two robustness curves of figure 18, from results/robustness.csv (real data),
                                       in a minimal style: hubs-first removal in red, random removal in grey
  results/figures/s10_communities.png  an illustrative example (NOT data) of three link communities around a hub each
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wikinav import data, plots  # noqa: E402

RED, GREY, INK, INK2 = plots.C[7], "#8a8a8a", "#1a1a1a", "#444444"


def robustness(df: pd.DataFrame):
    plt.rcParams.update({"font.size": 11, "axes.grid": False})
    fig, axes = plt.subplots(1, 2, figsize=(5.75, 2.6))
    hub, rnd = df[df.how == "best-connected first"], df[df.how == "random"]
    panels = [(axes[0], "connected_pairs_among_remaining", 100, "Pairs still connected (%)", "{:.0f}%"),
              (axes[1], "mean_shortest_path", 1, "Mean shortest path (clicks)", "{:.1f}")]
    for ax, col, scale, title, fmt in panels:
        for d, color, lab in [(rnd, GREY, "Random"), (hub, RED, "Hubs first")]:
            x, y = d.removed * 100, d[col] * scale
            ax.plot(x, y, "-o", color=color, lw=2.2, ms=4)
            ax.text(x.iloc[-1] + 0.8, y.iloc[-1], lab, color=color, fontsize=10.5, fontweight="bold", va="center")
        ax.set_title(title, loc="left", fontsize=11.5, fontweight="bold", color=INK)
        ax.set_xticks([0, 5, 10, 20]); ax.set_xticklabels(["0", "5", "10", "20%"])
        ax.set_xlabel("articles removed", fontsize=10.5, color=INK2)
        ax.set_xlim(-0.8, 27)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=10)
    # the three numbers the slide quotes, marked on the path-length panel
    ax = axes[1]
    for d, pct, color, dy in [(rnd, 0.05, GREY, -0.32), (hub, 0.05, RED, 0.28), (hub, 0.20, RED, 0.0)]:
        v = float(d[np.isclose(d.removed, pct)].mean_shortest_path.iloc[0])
        ax.scatter([pct * 100], [v], s=55, color=color, edgecolors="white", linewidths=1.2, zorder=4)
        ax.text(pct * 100 + (0 if pct < 0.2 else -1.0), v + dy, f"{v:.1f}", color=color, fontsize=10.5, fontweight="bold",
                ha="center" if pct < 0.2 else "right", va="center")
    axes[0].set_ylim(68, 90); axes[1].set_ylim(2.8, 6.0)
    fig.tight_layout(w_pad=1.8)
    fig.savefig(data.FIGURES / "s10_robustness.png", dpi=220)
    plt.close(fig)


def communities():
    rng = np.random.default_rng(11)
    groups = [("United States", (0.0, 0.0), plots.C[0]), ("India", (4.2, 0.0), plots.C[1]), ("Earth", (8.4, 0.0), plots.C[2])]
    plt.rcParams.update({"font.size": 11})
    fig, ax = plt.subplots(figsize=(5.6, 2.2))
    hubs, members = [], []
    for name, (cx, cy), col in groups:
        pts = [(cx + 1.25 * np.cos(a) * rng.uniform(0.75, 1.05), cy + 1.0 * np.sin(a) * rng.uniform(0.75, 1.05))
               for a in np.linspace(0, 2 * np.pi, 9, endpoint=False) + rng.uniform(-0.2, 0.2, 9)]
        for i, (px_, py_) in enumerate(pts):
            ax.plot([cx, px_], [cy, py_], color=col, lw=1.0, alpha=0.55, zorder=1)
            for qx, qy in pts[i + 1:i + 3]:
                ax.plot([px_, qx], [py_, qy], color=col, lw=0.8, alpha=0.35, zorder=1)
        ax.scatter(*np.array(pts).T, s=38, color=col, edgecolors="white", linewidths=0.8, zorder=2)
        ax.scatter([cx], [cy], s=260, color=col, edgecolors="white", linewidths=1.5, zorder=3)
        ax.text(cx, cy - 1.55, name, ha="center", va="top", fontsize=11.5, fontweight="bold", color=col)
        hubs.append((cx, cy)); members.append(pts)
    for a, b in [(members[0][0], members[1][4]), (members[1][0], members[2][4]), (members[0][2], members[2][2])]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#b0b0b0", lw=1.0, ls=(0, (3, 3)), zorder=0)
    ax.set_xlim(-1.8, 10.2); ax.set_ylim(-1.95, 1.45); ax.set_aspect("equal"); ax.set_axis_off()
    fig.text(0.5, 0.02, "Illustrative example, not real data: three link communities, each around a hub.",
             ha="center", fontsize=9.5, style="italic", color=INK2)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(data.FIGURES / "s10_communities.png", dpi=220)
    plt.close(fig)


def main() -> None:
    plots.style()
    df = pd.read_csv(data.RESULTS / "robustness.csv")
    robustness(df)
    communities()
    g = lambda how, p: float(df[(df.how == how) & np.isclose(df.removed, p)].mean_shortest_path.iloc[0])  # noqa: E731
    print(f"random 5%: {g('random', 0.05):.2f}; hubs 5%: {g('best-connected first', 0.05):.2f}; hubs 20%: {g('best-connected first', 0.2):.2f}")
    print("wrote results/figures/s10_robustness.png and s10_communities.png")


if __name__ == "__main__":
    main()
