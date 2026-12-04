"""Structure of the Wikispeedia link graph: degrees, components and paths, clustering,
communities and robustness. Needs only the link graph (no embeddings), so it runs in a
minute or two on a laptop:

    python scripts/05_network_structure.py

writes results/network_structure.json, results/communities.csv, results/robustness.csv
and figures 16 to 18 in results/figures/.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.sparse import csgraph

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from wikinav import data, plots  # noqa: E402

SEED = 0


def adjacency(ws) -> sparse.csr_matrix:
    rows = np.concatenate([np.full(len(a), u) for u, a in enumerate(ws.out_adj)])
    cols = np.concatenate(ws.out_adj)
    return sparse.csr_matrix((np.ones(len(rows), dtype=np.int8), (rows, cols)), shape=(ws.n, ws.n))


def pair_stats(A: sparse.csr_matrix) -> tuple[float, float, int]:
    """Share of ordered pairs (u != v) with a path, mean and max shortest path over those pairs."""
    n = A.shape[0]
    d = csgraph.shortest_path(A, method="D", unweighted=True, directed=True)
    np.fill_diagonal(d, np.inf)
    ok = np.isfinite(d)
    return float(ok.sum() / (n * (n - 1))), float(d[ok].mean()), int(d[ok].max())


def ccdf(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    v = np.sort(values[values > 0])
    x = np.unique(v)
    return x, (len(v) - np.searchsorted(v, x, side="left")) / len(values)     # share of ALL articles with degree >= k


def nmi(a: list, b: list) -> float:
    """Normalised mutual information (arithmetic mean normalisation), no sklearn needed."""
    ct = pd.crosstab(pd.Series(a), pd.Series(b)).to_numpy().astype(float)
    n = ct.sum(); pij = ct / n; pi = pij.sum(1); pj = pij.sum(0)
    nz = pij > 0
    mi = float((pij[nz] * np.log(pij[nz] / np.outer(pi, pj)[nz])).sum())
    h = lambda p: float(-(p[p > 0] * np.log(p[p > 0])).sum())  # noqa: E731
    return mi / ((h(pi) + h(pj)) / 2)


def main() -> None:
    plots.style()
    ws = data.load()
    n = ws.n
    A = adjacency(ws)
    m = int(A.nnz)
    out_deg = np.asarray(A.sum(1)).ravel()
    in_deg = np.asarray(A.sum(0)).ravel()
    G = nx.from_scipy_sparse_array(A, create_using=nx.DiGraph)
    U = G.to_undirected()
    res: dict = {"nodes": n, "edges": m, "mean_out_degree": m / n, "density": m / (n * (n - 1))}

    # ---- degrees
    res["reciprocity"] = float(nx.reciprocity(G))
    for name, deg, adj in [("in", in_deg, "in"), ("out", out_deg, "out")]:
        top = int(deg.argmax())
        res[f"{name}_degree"] = {"median": float(np.median(deg)), "max": int(deg.max()), "max_article": ws.names[top],
                                 "zero": int((deg == 0).sum())}
    k = max(1, int(round(0.01 * n)))
    res["share_of_links_into_top_1pct"] = float(np.sort(in_deg)[::-1][:k].sum() / m)
    res["share_of_links_out_of_top_1pct"] = float(np.sort(out_deg)[::-1][:k].sum() / m)
    res["top_in_degree"] = [[ws.names[i], int(in_deg[i])] for i in np.argsort(-in_deg)[:8]]

    # ---- components and paths, against a random graph with the same number of nodes and links
    n_scc, lab = csgraph.connected_components(A, directed=True, connection="strong")
    res["strong_components"] = int(n_scc)
    res["largest_scc"] = int(np.bincount(lab).max())
    n_wcc, _ = csgraph.connected_components(A, directed=True, connection="weak")
    res["weak_components"] = int(n_wcc)
    conn, mean_d, diam = pair_stats(A)
    res.update(connected_pairs=conn, mean_shortest_path=mean_d, diameter=diam)
    R = nx.gnm_random_graph(n, m, seed=SEED, directed=True)
    Ra = nx.to_scipy_sparse_array(R, format="csr")
    rconn, rmean, rdiam = pair_stats(Ra)
    res["random_graph"] = {"connected_pairs": rconn, "mean_shortest_path": rmean, "diameter": rdiam,
                           "clustering": float(nx.average_clustering(R.to_undirected()))}
    res["clustering"] = float(nx.average_clustering(U))
    res["degree_assortativity_undirected"] = float(nx.degree_assortativity_coefficient(U))

    # ---- communities (Louvain on the undirected graph) against Wikipedia's own top-level categories
    comms = nx.community.louvain_communities(U, seed=SEED)
    comms = sorted(comms, key=len, reverse=True)
    res["communities"] = len(comms)
    res["modularity"] = float(nx.community.modularity(U, comms))
    cid = np.empty(n, dtype=int)
    for j, c in enumerate(comms):
        cid[list(c)] = j
    res["nmi_with_top_category"] = nmi(list(cid), ws.top_category)
    rows = []
    for j, c in enumerate(comms[:8]):
        cats = pd.Series([ws.top_category[u] for u in c]).value_counts(normalize=True)
        hub = max(c, key=lambda u: in_deg[u])
        rows.append({"community": j + 1, "articles": len(c), "top_category": cats.index[0],
                     "top_share": round(float(cats.iloc[0]), 3), "second_category": cats.index[1] if len(cats) > 1 else "",
                     "second_share": round(float(cats.iloc[1]), 3) if len(cats) > 1 else 0.0,
                     "best_linked_article": ws.names[hub]})
    comm_df = pd.DataFrame(rows)
    comm_df.to_csv(data.RESULTS / "communities.csv", index=False)

    # ---- robustness: remove the best-connected articles, or random ones
    total = in_deg + out_deg
    order_hub = np.argsort(-total, kind="stable")
    order_rnd = np.random.default_rng(SEED).permutation(n)
    rob = []
    for frac in [0.0, 0.01, 0.02, 0.05, 0.10, 0.20]:
        for how, order in [("best-connected first", order_hub), ("random", order_rnd)]:
            keep = np.ones(n, bool); keep[order[: int(round(frac * n))]] = False
            Ak = A[keep][:, keep]
            _, labk = csgraph.connected_components(Ak, directed=True, connection="strong")
            c_, md_, _ = pair_stats(Ak)
            rob.append({"removed": frac, "how": how, "largest_scc_share_of_all": np.bincount(labk).max() / n,
                        "connected_pairs_among_remaining": c_, "mean_shortest_path": md_, "remaining": int(keep.sum())})
    rob_df = pd.DataFrame(rob)
    rob_df.to_csv(data.RESULTS / "robustness.csv", index=False)
    r5h = rob_df[(rob_df.removed == 0.05) & (rob_df.how == "best-connected first")].iloc[0]
    r5r = rob_df[(rob_df.removed == 0.05) & (rob_df.how == "random")].iloc[0]
    res["remove_5pct_hubs"] = {"connected_pairs": float(r5h.connected_pairs_among_remaining), "mean_shortest_path": float(r5h.mean_shortest_path)}
    res["remove_5pct_random"] = {"connected_pairs": float(r5r.connected_pairs_among_remaining), "mean_shortest_path": float(r5r.mean_shortest_path)}

    (data.RESULTS / "network_structure.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")

    # ---- figure 16: degree distributions against a random graph of the same size
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    rin = np.asarray(Ra.sum(0)).ravel()
    for ax, deg, title in [(axes[0], in_deg, "links INTO an article (in-degree)"), (axes[1], out_deg, "links OUT of an article (out-degree)")]:
        x, y = ccdf(deg)
        ax.loglog(x, y, "o", ms=3, color=plots.C[0], label="Wikipedia")
        xr, yr = ccdf(rin)
        ax.loglog(xr, yr, "-", color=plots.MUTED, label="random graph, same size")
        ax.set_title(title)
        ax.set_xlabel("degree k"); ax.set_ylabel("share of articles with degree ≥ k")
        ax.legend(fontsize=9)
    top = res["in_degree"]
    axes[0].annotate(f"{top['max_article']}: {top['max']}", xy=(top["max"], 1 / n), xytext=(top["max"] / 12, 3 / n),
                     fontsize=9, color=plots.INK2, arrowprops=dict(arrowstyle="-", color=plots.MUTED))
    fig.suptitle("Degree distributions: a few articles collect a large share of the links", x=0.01, ha="left",
                 fontweight="bold", fontsize=11)
    fig.tight_layout()
    plots._done(fig, "16_degree_distribution")

    # ---- figure 17: communities against categories
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    labels = [f"{r.community}: {r.best_linked_article}" for r in comm_df.itertuples()]
    ax.barh(labels[::-1], comm_df.articles[::-1], color=plots.C[0])
    for y, r in enumerate(list(comm_df.itertuples())[::-1]):
        ax.text(r.articles + 8, y, f"{r.top_category} {r.top_share:.0%}", va="center", fontsize=9, color=plots.INK2)
    ax.set_xlabel("articles in the community")
    ax.set_title(f"Louvain communities ({res['communities']}, modularity {res['modularity']:.2f}): "
                 f"largest eight, named by their best-linked article")
    ax.set_xlim(0, comm_df.articles.max() * 1.45)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    plots._done(fig, "17_communities")

    # ---- figure 18: robustness
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
    for how, color in [("best-connected first", plots.C[7]), ("random", plots.MUTED)]:
        d = rob_df[rob_df.how == how]
        axes[0].plot(d.removed * 100, d.connected_pairs_among_remaining * 100, "o-", color=color, label=f"remove {how}")
        axes[1].plot(d.removed * 100, d.mean_shortest_path, "o-", color=color, label=f"remove {how}")
    axes[0].set_ylabel("% of ordered pairs still connected"); axes[1].set_ylabel("mean shortest path (clicks)")
    for ax in axes:
        ax.set_xlabel("% of articles removed"); ax.legend(fontsize=9)
    axes[0].set_title("Connectivity"); axes[1].set_title("Path length")
    fig.suptitle("Robustness: the network survives random failures, not the loss of its hubs", x=0.01, ha="left",
                 fontweight="bold", fontsize=11)
    fig.tight_layout()
    plots._done(fig, "18_robustness")

    print(json.dumps(res, indent=1, ensure_ascii=False))
    print(comm_df.to_string(index=False))
    print(rob_df.to_string(index=False))


if __name__ == "__main__":
    main()
