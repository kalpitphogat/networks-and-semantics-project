"""Figures. One function per figure; each returns the matplotlib Figure and,
if ``save`` is given, writes ``results/figures/<save>.png``."""
from __future__ import annotations

import logging

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from .data import FIGURES

# categorical slots (fixed order), ink and chrome
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
INK, INK2, MUTED, GRID, AXIS, SURFACE = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7", "#fcfcfb"
SEQ = LinearSegmentedColormap.from_list("seq_blue", ["#eef4fd", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"])

NAV_COLOR = {
    "Greedy: text": C[0], "Greedy: links (node2vec)": C[1], "Greedy: category": C[2],
    "Greedy: ensemble": C[6], "Greedy: text + hubs": C[4], "Random walk": MUTED,
    "Humans": C[7], "Shortest path": INK,
}


def style():
    # "Segoe UI" is missing outside Windows; matplotlib then falls back to DejaVu Sans
    # but logs a findfont warning for every text element. Keep the fallback, drop the noise.
    logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "font.family": ["Segoe UI", "DejaVu Sans", "sans-serif"], "font.size": 10,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
        "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
        "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2,
        "legend.frameon": False, "lines.linewidth": 2, "lines.markersize": 5, "figure.dpi": 110,
        "savefig.dpi": 160, "savefig.bbox": "tight",
    })


def _done(fig, save):
    if save:
        FIGURES.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURES / f"{save}.png")
    return fig


def _end_label(ax, x, y, text, color, dy=0):
    ax.annotate(text, (x, y), xytext=(6, dy), textcoords="offset points", va="center", fontsize=9, color=INK2)


# --------------------------------------------------------------- warm-up ----
def kleinberg(rows, exps, save=None):
    style()
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.3), gridspec_kw={"width_ratios": [1.25, 1]})
    sizes = sorted({r["n"] for r in rows})
    shades = SEQ(np.linspace(0.35, 1.0, len(sizes)))
    for n, col in zip(sizes, shades):
        pts = sorted((r["alpha"], r["mean_steps"]) for r in rows if r["n"] == n)
        xs, ys = zip(*pts)
        a.plot(xs, ys, color=col, marker="o", markersize=3.5)
        k = int(np.argmin(ys))
        a.plot(xs[k], ys[k], "o", color=C[1], markersize=7, markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=5)
        _end_label(a, xs[-1], ys[-1], f"n = {n:,}", col)
    a.axvline(2, color=MUTED, linestyle=":", linewidth=1.2)
    a.set_yscale("log")
    a.set_xlim(right=max(r["alpha"] for r in rows) + 0.75)
    a.set_xlabel("clustering exponent α   (long-range link:  P ∝ d^-α)")
    a.set_ylabel("mean greedy steps (log scale)")
    a.set_title("Greedy routing on an n × n lattice: fastest near α = 2\n"
                "orange dot = best α for that lattice size", fontsize=10.5)

    al = [e["alpha"] for e in exps]
    b.plot(al, [e["theory_lower_bound"] for e in exps], color=INK, linewidth=1.5, label="Kleinberg's bound")
    b.plot(al, [e["fitted_exponent"] for e in exps], "o", color=C[0], markersize=6, label="measured")
    b.axvline(2, color=MUTED, linestyle=":", linewidth=1.2)
    b.set_xlabel("clustering exponent α")
    b.set_ylabel("growth exponent β   (steps ∝ n^β)")
    b.set_title("How fast delivery time grows with n", fontsize=10.5)
    b.legend(loc="upper center")
    fig.tight_layout()
    return _done(fig, save)


# ---------------------------------------------------------- path lengths ----
def navigator_bars(table, title, save=None, human_row=None):
    """Success rate and median clicks, one bar per approach."""
    style()
    names = [n for n in table.index if not n.startswith("Shortest")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 0.45 * len(names) + 1.9), sharey=True)
    y = np.arange(len(names))[::-1]
    cols = [NAV_COLOR.get(n, NAV_COLOR["Humans"] if n.startswith("Humans") else MUTED) for n in names]
    sr = table.loc[names, "success_rate"].astype(float).to_numpy()
    a.barh(y, np.nan_to_num(sr) * 100, color=cols, height=0.62)
    for yi, v in zip(y, sr):
        a.text(1 if np.isnan(v) else v * 100 + 1, yi, "see text" if np.isnan(v) else f"{v * 100:.1f}%",
               va="center", fontsize=9, color=INK2)
    a.set_yticks(y, [n.split(" (")[0] if n.startswith("Humans") else n for n in names])
    a.set_xlim(0, 112)
    a.set_xlabel("target reached within 100 clicks (%)")
    a.grid(axis="y", visible=False)
    med = table.loc[names, "mean_clicks"].astype(float).to_numpy()
    b.barh(y, med, color=cols, height=0.62)
    for yi, v in zip(y, med):
        b.text(v + 0.15, yi, f"{v:.2f}", va="center", fontsize=9, color=INK2)
    sp = float(table.loc[[n for n in table.index if n.startswith("Shortest")][0], "mean_clicks"])
    b.axvline(sp, color=INK, linewidth=1.3, linestyle="--")
    b.text(sp + 0.15, y.max() + 0.62, f"shortest path {sp:.2f}", fontsize=9, color=INK, va="bottom")
    b.set_xlabel("mean clicks, successful routes only")
    b.grid(axis="y", visible=False)
    fig.suptitle(title, x=0.01, ha="left", fontsize=11.5, fontweight="bold", color=INK)
    fig.tight_layout()
    return _done(fig, save)


def click_cdf(series: dict, title, save=None, xmax=20):
    """Cumulative share of pairs solved within x clicks. series: name -> array of
    clicks with np.nan for failures."""
    style()
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    xs = np.arange(0, xmax + 1)
    ends = []
    for name, vals in series.items():
        v = np.asarray(vals, dtype=float)
        ys = [(v <= x).sum() / len(v) * 100 for x in xs]       # nan (failure) never counts
        key = "Humans" if name.startswith("Humans") else "Shortest path" if name.startswith("Shortest") else name
        ax.plot(xs, ys, color=NAV_COLOR.get(key, MUTED), label=name,
                linestyle="--" if key == "Shortest path" else "-")
        ends.append((ys[-1], name, NAV_COLOR.get(key, MUTED)))
    ax.set_xlabel("clicks")
    ax.set_ylabel("pairs solved within that many clicks (%)")
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, 102)
    ax.set_xticks(range(0, xmax + 1, 2))
    ax.set_title(title)
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    return _done(fig, save)


# --------------------------------------------------------------- overlay ----
def overlay(df, metric="mean_clicks_all", ylabel="mean clicks (failure = 100)", title="", save=None):
    style()
    modes = [m for m in ("rank", "hops") if m in set(df["mode"])]
    labels = {"rank": "overlay by semantic rank:  P ∝ rank^-α", "hops": "overlay by click distance:  P ∝ d^-α"}
    fig, axes = plt.subplots(1, len(modes), figsize=(5.6 * len(modes), 4.3), sharey=True, squeeze=False)
    base = float(df[df["mode"] == "none"][metric].iloc[0])
    ks = sorted(set(df.k) - {0})
    shades = SEQ(np.linspace(0.35, 1.0, len(ks)))
    for ax, mode in zip(axes[0], modes):
        sub = df[df["mode"] == mode]
        for k, col in zip(ks, shades):
            g = sub[sub.k == k].groupby("alpha")[metric].agg(["mean", "std"])
            ax.errorbar(g.index, g["mean"], yerr=g["std"].fillna(0), color=col, marker="o", capsize=2,
                        markersize=4, elinewidth=1)
            _end_label(ax, g.index[-1], g["mean"].iloc[-1], f"k = {k}", col)
        ax.axhline(base, color=INK, linestyle="--", linewidth=1.3)
        ax.text(0.03, 0.04, "dashed line = no overlay", transform=ax.transAxes, fontsize=9, color=INK)
        ax.set_xlim(-0.15, max(df.alpha.dropna()) + 0.55)
        ax.set_xlabel("α   (0 = uniformly random overlay links)")
        ax.set_title(labels[mode], fontsize=10.5)
    axes[0][0].set_ylabel(ylabel)
    if title:
        fig.suptitle(title, x=0.01, ha="left", fontsize=11.5, fontweight="bold", color=INK)
    fig.tight_layout()
    return _done(fig, save)


def semantic_lattice(df, save=None):
    """Mean clicks against alpha, one line per number of local links m."""
    style()
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ms = sorted(set(df.m))
    for m, col in zip(ms, C):
        sub = df[(df.m == m) & (df.k == 1)]
        g = sub.groupby("alpha").mean_clicks_all.agg(["mean", "sem"])
        ax.errorbar(g.index, g["mean"], yerr=g["sem"].fillna(0), color=col, marker="o", capsize=2, elinewidth=1)
        best = g["mean"].idxmin()
        ax.plot(best, g.loc[best, "mean"], "o", color=INK, markersize=9, markerfacecolor="none", markeredgewidth=1.6, zorder=5)
        base = float(df[(df.m == m) & (df.k == 0)].mean_clicks_all.iloc[0])
        _end_label(ax, g.index[-1], g["mean"].iloc[-1], f"m = {m} local links  (local only: {base:.0f})", col)
    ax.axvline(1, color=MUTED, linestyle=":", linewidth=1.2)
    ax.set_yscale("log")
    ax.set_yticks([10, 20, 50, 100], ["10", "20", "50", "100"])
    ax.set_xlim(-0.1, df.alpha.max() + 1.75)
    ax.set_xticks([0, 0.5, 1, 1.5, 2, 3])
    ax.set_xlabel("α   (one long-range link per article:  P ∝ rank^-α)")
    ax.set_ylabel("mean clicks to deliver (log scale)")
    ax.set_title("Kleinberg's model rebuilt in meaning-space: fastest near α = 1\n"
                 "ring = best α;  bars = standard error over 8 overlays", fontsize=10.5)
    fig.tight_layout()
    return _done(fig, save)


# ------------------------------------------------------------------ hubs ----
def hubs(df, save=None, n_labels=14):
    style()
    fig, ax = plt.subplots(figsize=(8.4, 6.2))
    x, y = df.expected_share * 100, df.human_share * 100
    m = (x > 0) & (y > 0)
    ax.scatter(x[m], y[m], s=9, color=C[0], alpha=0.35, linewidths=0)
    lo, hi = 0.002, max(x.max(), y.max()) * 1.6
    ax.plot([lo, hi], [lo, hi], color=INK, linestyle="--", linewidth=1.2)
    ax.text(hi * 0.5, hi * 0.72, "people = shortest paths", rotation=38, fontsize=9, color=INK, ha="right")
    pick = list(df.nlargest(4, "human_traffic").index) + list(df[df.expected_share > 0.004].nlargest(4, "over_use").index)
    under = df[df.expected_share > 0.004].nsmallest(5, "over_use").index
    chosen = sorted(dict.fromkeys(pick + list(under)), key=lambda i: -y[i])
    for rank, i in enumerate(chosen):
        # labels alternate right / left of the dot so that neighbours do not collide
        right = rank % 2 == 0
        ax.annotate(df.article[i], (x[i], y[i]), xytext=(6 if right else -4, -5 if right else 8), textcoords="offset points",
                    ha="left" if right else "right", va="center", fontsize=8.5, color=INK)
        ax.scatter([x[i]], [y[i]], s=22, color=C[1], zorder=4, edgecolors=SURFACE, linewidths=0.8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("expected: % of the same games passing through, if players took shortest paths")
    ax.set_ylabel("observed: % of completed human games passing through")
    ax.set_title("Hubs people route through vs hubs of the shortest paths (one dot per article)")
    fig.tight_layout()
    return _done(fig, save)


# ----------------------------------------------------------------- drift ----
def drift(profiles: dict, length: int, save=None):
    """profiles: name -> drift_profile DataFrame. One panel per quantity, for
    paths of exactly ``length`` clicks."""
    style()
    panels = [("sim_to_target", "similarity to the TARGET"), ("sim_to_start", "similarity to the START"),
              ("out_degree", "links on the page (median out-degree)")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
    for ax, (col, lab) in zip(axes, panels):
        for name, df in profiles.items():
            d = df[df.length == length]
            key = "Humans" if name.startswith("Humans") else "Shortest path" if name.startswith("Shortest") else name
            ax.plot(d.step, d[col], marker="o", color=NAV_COLOR.get(key, MUTED), label=name,
                    linestyle="--" if key == "Shortest path" else "-")
        ax.set_xticks(range(length + 1), ["start"] + [str(i) for i in range(1, length)] + ["target"])
        ax.set_title(lab, fontsize=10.5)
        ax.set_xlabel("click")
    axes[2].legend(fontsize=9)
    fig.suptitle(f"Topic drift along paths of {length} clicks", x=0.01, ha="left", fontsize=11.5,
                 fontweight="bold", color=INK)
    fig.tight_layout()
    return _done(fig, save)


def drift_by_length(df, save=None):
    style()
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
    lengths = sorted(set(df.length))
    shades = SEQ(np.linspace(0.35, 1.0, len(lengths)))
    for ax, (col, lab) in zip(axes, [("sim_to_target", "similarity to the TARGET"),
                                     ("sim_to_start", "similarity to the START"),
                                     ("out_degree", "links on the page (median out-degree)")]):
        for L, c in zip(lengths, shades):
            d = df[df.length == L]
            ax.plot(d.step / L, d[col], marker="o", markersize=3.5, color=c, label=f"{L} clicks")
        ax.set_xticks([0, 0.5, 1], ["start", "half-way", "target"])
        ax.set_title(lab, fontsize=10.5)
    axes[2].legend(fontsize=9, title="human path length")
    fig.suptitle("Human paths: out to a general article first, then in towards the target", x=0.01, ha="left",
                 fontsize=11.5, fontweight="bold", color=INK)
    fig.tight_layout()
    return _done(fig, save)


# ------------------------------------------------- surprising / diameter ----
def similarity_by_distance(df, save=None):
    style()
    fig, ax = plt.subplots(figsize=(7.2, 4))
    x = np.arange(len(df))
    ax.bar(x, df.mean_similarity, color=C[0], width=0.62)
    ax.vlines(x, df.p10, df.p90, color=INK, linewidth=1.2)
    for xi, v, n in zip(x, df.mean_similarity, df.n_pairs):
        ax.text(xi, -0.075, f"{n:,}", ha="center", fontsize=8, color=MUTED)
    ax.set_xticks(x, [str(c) for c in df.clicks])
    ax.set_ylim(-0.1, None)
    ax.set_xlabel("shortest path between the two articles (clicks);  grey = number of ordered pairs")
    ax.set_ylabel("text similarity (mean, 10th–90th percentile)")
    ax.set_title("Meaning and click distance agree only for the first step or two")
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return _done(fig, save)


def heatmap(names, mat, title, fmt="{:d}", save=None, cbar_label=""):
    style()
    fig, ax = plt.subplots(figsize=(9.6, 7.6))
    im = ax.imshow(mat, cmap=SEQ)
    ax.set_xticks(range(len(names)), names, rotation=45, ha="right")
    ax.set_yticks(range(len(names)), names)
    ax.grid(False)
    thresh = mat.min() + 0.6 * (mat.max() - mat.min())
    for i in range(len(names)):
        for j in range(len(names)):
            ax.text(j, i, fmt.format(mat[i, j]), ha="center", va="center", fontsize=8,
                    color="#ffffff" if mat[i, j] > thresh else INK)
    ax.set_xlabel("to an article in ...")
    ax.set_ylabel("from an article in ...")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02, label=cbar_label)
    fig.tight_layout()
    return _done(fig, save)


# ------------------------------------------------------------- abandoned ----
def completion(df, machine_cols, save=None):
    style()
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    d = df[df.games >= 30]
    ax.plot(d.index, d.human_completion * 100, marker="o", color=NAV_COLOR["Humans"], label="Humans: games completed")
    for c in machine_cols:
        ax.plot(d.index, d[c] * 100, marker="o", color=NAV_COLOR.get(c, MUTED), label=f"{c}: routes delivered")
    ax.set_xticks(list(d.index))
    ax.set_ylim(0, 103)
    ax.set_xlabel("shortest path of the assigned pair (clicks)")
    ax.set_ylabel("%")
    ax.set_title("Harder pairs: people give up far more often than the navigator fails")
    ax.legend(fontsize=9, loc="lower left")
    fig.tight_layout()
    return _done(fig, save)


def semantic_map(xy, top_category, paths: dict | None = None, names=None, save=None):
    """The t-SNE map of all articles, coloured by top-level category (largest
    seven + other), optionally with routes drawn on top."""
    style()
    cats, counts = np.unique(top_category, return_counts=True)
    main = [c for c in cats[np.argsort(-counts)][:7]]
    fig, ax = plt.subplots(figsize=(8.6, 7.2))
    tc = np.array(top_category)
    other = ~np.isin(tc, main)
    ax.scatter(xy[other, 0], xy[other, 1], s=5, color=AXIS, linewidths=0, label="other categories")
    for c, col in zip(main, C):
        m = tc == c
        ax.scatter(xy[m, 0], xy[m, 1], s=5, color=col, linewidths=0, label=c, alpha=0.8)
    if paths:
        for (name, p), col in zip(paths.items(), [INK, C[7], C[0], C[4]]):
            ax.plot(xy[p, 0], xy[p, 1], color=col, linewidth=1.8, marker="o", markersize=4, label=name, zorder=5)
        first = next(iter(paths.values()))
        for i in (first[0], first[-1]):
            ax.annotate(names[i], xy[i], xytext=(6, 6), textcoords="offset points", fontsize=9.5, fontweight="bold",
                        color=INK, zorder=6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(fontsize=8.5, markerscale=2.2, loc="center left", bbox_to_anchor=(1.0, 0.5))
    ax.set_title("4,604 articles placed by the meaning of their text (t-SNE of the embeddings)")
    fig.tight_layout()
    return _done(fig, save)
