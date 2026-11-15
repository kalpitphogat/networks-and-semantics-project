"""Graph utilities: all-pairs BFS distances, betweenness (Brandes), sampling
shortest paths, PageRank."""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import shortest_path

from .data import CACHE, Wikispeedia

UNREACHABLE = -1


def adjacency(ws: Wikispeedia) -> sparse.csr_matrix:
    rows = np.concatenate([np.full(len(a), u, dtype=np.int32) for u, a in enumerate(ws.out_adj)])
    cols = np.concatenate(ws.out_adj)
    return sparse.csr_matrix((np.ones(len(rows), dtype=np.float64), (rows, cols)), shape=(ws.n, ws.n))


def all_pairs_distances(ws: Wikispeedia, use_cache: bool = True) -> np.ndarray:
    """dist[u, v] = number of clicks on a shortest path u -> v, or -1."""
    path = CACHE / "dist.npy"
    if use_cache and path.exists():
        return np.load(path)
    d = shortest_path(adjacency(ws), method="D", directed=True, unweighted=True)
    out = np.where(np.isinf(d), UNREACHABLE, d).astype(np.int8)
    CACHE.mkdir(exist_ok=True)
    np.save(path, out)
    return out


def snap_distance_matrix(ws: Wikispeedia) -> np.ndarray:
    """The distance matrix shipped with the dataset (used only as a check)."""
    from .data import GRAPH_DIR
    rows = []
    with open(GRAPH_DIR / "shortest-path-distance-matrix.txt") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#"):
                rows.append([UNREACHABLE if c == "_" else int(c) for c in line])
    return np.array(rows, dtype=np.int8)


def betweenness(A: sparse.csr_matrix, dist: np.ndarray, target_weights=None,
                sources=None) -> np.ndarray:
    """Brandes betweenness for a directed unweighted graph, vectorised by BFS level.

    Returns, for each node v, the (weighted) number of source-target pairs whose
    shortest paths pass through v, counting fractional shares when a pair has
    several shortest paths. End points are excluded.

    ``target_weights`` (callable s -> weight vector over targets, or None for
    all-ones) lets us compute betweenness for a *specific set of games* instead
    of all pairs: weight[t] = number of games played from s to t.
    """
    n = A.shape[0]
    AT = A.T.tocsr()
    bc = np.zeros(n)
    for s in (range(n) if sources is None else sources):
        d = dist[s]
        maxd = int(d.max())
        if maxd <= 0:
            continue
        w = np.ones(n) if target_weights is None else target_weights(s)
        w = np.where(d > 0, w, 0.0)                # only reachable targets, not s itself
        masks = [d == k for k in range(maxd + 1)]
        sigma = np.zeros(n)
        sigma[s] = 1.0
        for k in range(maxd):                       # forward: count shortest paths
            sigma += (AT @ (sigma * masks[k])) * masks[k + 1]
        delta = np.zeros(n)
        safe = np.where(sigma > 0, sigma, 1.0)
        for k in range(maxd - 1, 0, -1):            # backward: accumulate dependencies
            coeff = (w + delta) / safe * masks[k + 1]
            delta += sigma * (A @ coeff) * masks[k]
        bc += delta
    return bc


def pagerank(A: sparse.csr_matrix, damping: float = 0.85, tol: float = 1e-10) -> np.ndarray:
    n = A.shape[0]
    outdeg = np.asarray(A.sum(axis=1)).ravel()
    dangling = outdeg == 0
    P = sparse.diags(1.0 / np.where(dangling, 1.0, outdeg)) @ A
    r = np.full(n, 1.0 / n)
    for _ in range(200):
        new = damping * (P.T @ r + r[dangling].sum() / n) + (1 - damping) / n
        if np.abs(new - r).sum() < tol:
            return new
        r = new
    return r


def random_shortest_path(out_adj, dist: np.ndarray, s: int, t: int, rng) -> list[int] | None:
    """One shortest path s -> t (a uniformly random next hop at every step)."""
    if dist[s, t] < 0:
        return None
    path = [s]
    u = s
    while u != t:
        nbrs = out_adj[u]
        good = nbrs[dist[nbrs, t] == dist[u, t] - 1]
        u = int(rng.choice(good))
        path.append(u)
    return path
