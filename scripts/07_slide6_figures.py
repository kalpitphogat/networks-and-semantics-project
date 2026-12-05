"""Figures for slide 6 (degree distribution) of the presentation.

    python scripts/07_slide6_figures.py

writes
  results/figures/16a_degree_ccdf_annotated.png  the in- and out-degree CCDFs of figure 16 (same data, same random
                                                 baseline, seed 0), with large labels and annotations for a slide
  results/figures/16b_hubs_vs_random_concept.png a conceptual illustration (NOT data): a hub-dominated network and a
                                                 random network with the same number of nodes and links
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wikinav import data, plots  # noqa: E402

SEED = 0
BLUE, GREY, INK, INK2 = plots.C[0], "#8a8a8a", "#1a1a1a", "#444444"


def ccdf(values: np.ndarray, n: int):
    v = np.sort(values[values > 0])
    x = np.unique(v)
    return x, (len(v) - np.searchsorted(v, x, side="left")) / n     # share of ALL articles with degree >= k


def degree_figure(in_deg, out_deg, rin, rout, n):
    plt.rcParams.update({"font.size": 12.5, "axes.titlesize": 14, "axes.labelsize": 12.5, "legend.fontsize": 12,
                         "xtick.labelsize": 11.5, "ytick.labelsize": 11.5})
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.6))
    pct = FuncFormatter(lambda y, _: f"{y * 100:g}%")
    for ax, deg, rdeg, title in [(axes[0], in_deg, rin, "Incoming links (in-degree)"),
                                 (axes[1], out_deg, rout, "Outgoing links (out-degree)")]:
        x, y = ccdf(deg, n)
        xr, yr = ccdf(rdeg, n)
        ax.loglog(xr, yr, "-", color=GREY, lw=3, label="Random graph, same size", zorder=2)
        ax.loglog(x, y, "o", ms=3.6, color=BLUE, label="Wikipedia", zorder=3)
        mean = deg.mean()
        ax.axvline(mean, color=INK2, lw=1, ls=":", zorder=1)
        ax.text(mean * 1.08, 1.12, f"mean {mean:.2f}", fontsize=11, color=INK2, va="bottom")
        ax.set_title(title, loc="left")
        ax.set_xlabel("number of links k  (log scale)")
        ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{int(v):,}"))
        ax.xaxis.set_minor_locator(NullLocator())
        ax.yaxis.set_major_locator(FixedLocator([1, 0.1, 0.01, 0.001, 0.0001]))
        ax.yaxis.set_major_formatter(pct)
        ax.yaxis.set_minor_locator(NullLocator())
        ax.set_ylim(1.2e-4, 1.6)
        ax.set_xlim(0.8, 3000)
        ax.grid(True, which="major", color="#e3e3e3", lw=0.8)
    axes[0].set_ylabel("articles with at least k links")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h[::-1], lab[::-1], loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 0.0),
               markerscale=2.0, handlelength=2.2, columnspacing=3.0)

    # annotations: the blue tail (in-degree), United States, and the grey drop (out-degree)
    xi, yi = ccdf(in_deg, n)
    k_tail = xi[np.searchsorted(xi, 250)]
    y_tail = yi[np.searchsorted(xi, 250)]
    axes[0].annotate("Highly connected hubs", xy=(k_tail, y_tail), xytext=(60, 0.25), fontsize=12.5, color=BLUE,
                     fontweight="bold", arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.6))
    top = int(in_deg.argmax())
    axes[0].annotate(f"United States: {int(in_deg[top]):,}", xy=(in_deg[top], 1 / n), xytext=(850, 2.2e-4), va="center", ha="right",
                     fontsize=11.5, color=INK, arrowprops=dict(arrowstyle="->", color=INK2, lw=1.2))
    xr, yr = ccdf(rout, n)
    j = np.searchsorted(yr[::-1], 0.03)                     # a point on the steep part of the grey curve
    k_drop, y_drop = xr[::-1][j], yr[::-1][j]
    axes[1].annotate("Degrees\nconcentrated\naround the mean", xy=(k_drop, y_drop), xytext=(1.0, 0.0011),
                     fontsize=11.5, color=INK2, fontweight="bold", arrowprops=dict(arrowstyle="->", color=GREY, lw=1.6))
    fig.tight_layout(w_pad=2.5, rect=(0, 0.08, 1, 1))
    fig.savefig(data.FIGURES / "16a_degree_ccdf_annotated.png", dpi=220)
    plt.close(fig)


def concept_figure():
    n, m = 20, 36
    # first seeds (deterministic) for which the hub network has clear hubs and the random one has none;
    # Barabasi-Albert with 2 links per new node: 2 * (20 - 2) = 36 links, the same as the random graph
    maxdeg = lambda G: max(d for _, d in G.degree())  # noqa: E731
    hub = next(G for G in (nx.barabasi_albert_graph(n, 2, seed=s) for s in range(500)) if maxdeg(G) >= 10)
    rnd = next(G for G in (nx.gnm_random_graph(n, m, seed=s) for s in range(500)) if maxdeg(G) <= 5 and nx.is_connected(G))
    assert hub.number_of_edges() == rnd.number_of_edges() == m
    plt.rcParams.update({"font.size": 12})
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2))
    for ax, G, title in [(axes[0], hub, "Hub-dominated (like Wikipedia)"), (axes[1], rnd, "Random (similar degrees)")]:
        pos = nx.kamada_kawai_layout(G)
        deg = dict(G.degree())
        mx = max(d for _, d in hub.degree())               # one size scale for both drawings
        sizes = [40 + 520 * (deg[v] / mx) ** 1.6 for v in G]
        colors = [BLUE if deg[v] >= 8 else "#b9cfe9" for v in G]
        nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#9a9a9a", width=1.0)
        nx.draw_networkx_nodes(G, pos, ax=ax, node_size=sizes, node_color=colors, edgecolors="white", linewidths=1.0)
        ax.set_title(title, fontsize=13, loc="center", color=INK)
        ax.set_axis_off()
    fig.text(0.5, 0.02, f"Conceptual illustration, not real data: {n} nodes and {m} links in each; node size = number of links.",
             ha="center", fontsize=10.5, color=INK2, style="italic")
    fig.tight_layout(rect=(0, 0.07, 1, 1), w_pad=2.0)
    fig.savefig(data.FIGURES / "16b_hubs_vs_random_concept.png", dpi=220)
    plt.close(fig)


def main() -> None:
    plots.style()
    ws = data.load()
    n = ws.n
    out_deg = np.array([len(a) for a in ws.out_adj])
    in_deg = np.array([len(a) for a in ws.in_adj])
    R = nx.gnm_random_graph(n, int(out_deg.sum()), seed=SEED, directed=True)   # the baseline of scripts/05
    rin = np.array([d for _, d in R.in_degree()])
    rout = np.array([d for _, d in R.out_degree()])
    print(f"n={n} m={out_deg.sum()} mean={in_deg.mean():.2f} median in={np.median(in_deg):g} out={np.median(out_deg):g} "
          f"max in={in_deg.max()} zero in={(in_deg == 0).sum()} random max in={rin.max()}")
    degree_figure(in_deg, out_deg, rin, rout, n)
    concept_figure()
    print("wrote results/figures/16a_degree_ccdf_annotated.png and 16b_hubs_vs_random_concept.png")


if __name__ == "__main__":
    main()
