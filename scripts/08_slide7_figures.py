"""Figures for slide 7 (small-world structure) of the presentation.

    python scripts/08_slide7_figures.py

writes
  results/figures/s7_small_world_concept.png  a conceptual illustration (NOT data): three densely linked topic
                                              groups with a few shortcuts between them
  results/figures/s7_small_world_bars.png     Wikipedia against the same-size random graph for the two defining
                                              small-world properties, from results/network_structure.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wikinav import data, plots  # noqa: E402

ACCENT, BLUE, GREY, INK, INK2 = "#1f4e79", plots.C[0], "#9a9a9a", "#1a1a1a", "#444444"


def concept_figure():
    rng = np.random.default_rng(7)
    groups = [("Geography", (0.0, 0.0), plots.C[0]), ("Science", (4.6, 0.3), plots.C[2]), ("Technology", (2.3, 3.6), plots.C[1])]
    pos, color, members = [], [], []
    for gi, (_, (cx, cy), col) in enumerate(groups):
        ids = []
        for j in range(7):
            a = 2 * np.pi * j / 7 + rng.uniform(-0.15, 0.15)
            r = 1.0 + rng.uniform(-0.12, 0.12)
            pos.append((cx + r * np.cos(a), cy + r * np.sin(a))); color.append(col); ids.append(len(pos) - 1)
        members.append(ids)
    pos = np.array(pos)
    local = [(a, b) for ids in members for i, a in enumerate(ids) for b in ids[i + 1:] if rng.random() < 0.62]
    shortcuts = [(members[0][1], members[1][3]), (members[1][2], members[2][5]), (members[2][4], members[0][0])]

    plt.rcParams.update({"font.size": 12})
    fig, ax = plt.subplots(figsize=(4.6, 3.3))
    for a, b in local:
        ax.plot(*pos[[a, b]].T, color="#b5b5b5", lw=1.0, zorder=1)
    for a, b in shortcuts:
        ax.plot(*pos[[a, b]].T, color=ACCENT, lw=2.4, ls=(0, (5, 3)), zorder=2)
    ax.scatter(pos[:, 0], pos[:, 1], s=120, c=color, edgecolors="white", linewidths=1.2, zorder=3)
    for name, (cx, cy), col in groups:
        dy = -1.62 if name != "Technology" else 1.42
        ax.text(cx, cy + dy, name, ha="center", va="center", fontsize=16.5, fontweight="bold", color=col)
    sc = shortcuts[0]
    mid = pos[list(sc)].mean(axis=0)
    ax.annotate("Shortcuts between topics", xy=mid, xytext=(mid[0] + 0.1, -3.0), ha="center", va="center", fontsize=15.5,
                color=ACCENT, fontweight="bold", arrowprops=dict(arrowstyle="->", color=ACCENT, lw=1.3))
    ax.annotate("High local\nclustering", xy=(groups[1][1][0] + 0.6, groups[1][1][1] + 0.55), xytext=(6.55, 3.05),
                ha="center", fontsize=15.5, color=INK2, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=INK2, lw=1.2))
    ax.set_xlim(-1.7, 8.0); ax.set_ylim(-3.45, 5.35); ax.set_aspect("equal"); ax.set_axis_off()
    fig.text(0.5, 0.015, "Conceptual illustration, not real data.", ha="center", fontsize=13.5, color=INK2, style="italic")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(data.FIGURES / "s7_small_world_concept.png", dpi=220)
    plt.close(fig)


def bars_figure(r: dict):
    rows = [("Mean shortest path (clicks)", r["mean_shortest_path"], r["random_graph"]["mean_shortest_path"], "{:.2f}"),
            ("Clustering coefficient", r["clustering"], r["random_graph"]["clustering"], "{:.3g}")]
    plt.rcParams.update({"font.size": 11.5})
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 1.35))
    for ax, (title, w, rnd, fmt) in zip(axes, rows):
        ax.barh([1, 0], [w, rnd], color=[BLUE, GREY], height=0.62)
        top = max(w, rnd)
        for y, v in [(1, w), (0, rnd)]:
            ax.text(v + top * 0.03, y, fmt.format(v), va="center", fontsize=11.5, fontweight="bold", color=INK)
        ax.set_yticks([1, 0], ["Wikipedia", "Random graph"])
        ax.set_xlim(0, top * 1.32)
        ax.set_xticks([])
        for sp in ("top", "right", "bottom"):
            ax.spines[sp].set_visible(False)
        ax.grid(False)
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold", color=INK)
        ax.tick_params(axis="y", length=0, labelsize=11.5)
    fig.tight_layout(w_pad=2.0)
    fig.savefig(data.FIGURES / "s7_small_world_bars.png", dpi=220)
    plt.close(fig)


def main() -> None:
    plots.style()
    r = json.loads((data.RESULTS / "network_structure.json").read_text(encoding="utf-8"))
    print(f"path {r['mean_shortest_path']:.2f} vs {r['random_graph']['mean_shortest_path']:.2f}; "
          f"clustering {r['clustering']:.3f} vs {r['random_graph']['clustering']:.4f} "
          f"(x{r['clustering'] / r['random_graph']['clustering']:.1f})")
    concept_figure()
    bars_figure(r)
    print("wrote results/figures/s7_small_world_concept.png and s7_small_world_bars.png")


if __name__ == "__main__":
    main()
