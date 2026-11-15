"""Warm-up: Kleinberg's small-world lattice (STOC 2000).

An n x n torus. Every node links to its four grid neighbours and owns ONE
long-range link, to a node at lattice (Manhattan) distance d chosen with
probability proportional to d^-alpha. A message is routed greedily: each step
moves to whichever of the (up to five) contacts is closest to the target.

Implementation notes
* A torus makes the model translation invariant, so one table of offsets
  (dx, dy) with weights d^-alpha serves every node.
* Greedy routing strictly decreases the distance to the target, so no node is
  visited twice. We can therefore draw a node's long-range link lazily, the
  first time the message arrives there - which lets us simulate lattices with
  millions of nodes without ever storing the graph.
* All routes of an experiment advance together as numpy arrays.
"""
from __future__ import annotations

import numpy as np


def torus_delta(a: np.ndarray, b: np.ndarray, n: int) -> np.ndarray:
    d = np.abs(a - b)
    return np.minimum(d, n - d)


def offset_table(n: int, alpha: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """All non-zero torus offsets and the cumulative distribution P ~ d^-alpha."""
    r = np.arange(n)
    r = np.where(r > n // 2, r - n, r)               # signed offsets
    dx, dy = np.meshgrid(r, r, indexing="ij")
    dx, dy = dx.ravel(), dy.ravel()
    d = np.abs(dx) + np.abs(dy)
    keep = d > 0
    dx, dy, d = dx[keep], dy[keep], d[keep].astype(np.float64)
    cdf = np.cumsum(d ** (-alpha))
    cdf /= cdf[-1]
    return dx, dy, cdf


def greedy_route_lengths(n: int, alpha: float, n_routes: int = 1000, seed: int = 0,
                         table=None) -> np.ndarray:
    """Number of greedy steps for ``n_routes`` random (source, target) pairs."""
    rng = np.random.default_rng(seed)
    dx, dy, cdf = table if table is not None else offset_table(n, alpha)
    x, y = rng.integers(0, n, n_routes), rng.integers(0, n, n_routes)
    tx, ty = rng.integers(0, n, n_routes), rng.integers(0, n, n_routes)
    steps = np.zeros(n_routes, dtype=np.int64)
    active = np.flatnonzero((x != tx) | (y != ty))
    while active.size:
        cx, cy, gx, gy = x[active], y[active], tx[active], ty[active]
        ddx, ddy = torus_delta(cx, gx, n), torus_delta(cy, gy, n)
        dist = ddx + ddy
        # best grid move: step along an axis that still has distance to cover
        move_x = ddx > 0
        sx = np.where(((gx - cx) % n) <= n // 2, 1, -1)
        sy = np.where(((gy - cy) % n) <= n // 2, 1, -1)
        nx = np.where(move_x, (cx + sx) % n, cx)
        ny = np.where(move_x, cy, (cy + sy) % n)
        # the node's single long-range contact, drawn on first visit
        k = np.searchsorted(cdf, rng.random(active.size))
        k = np.minimum(k, cdf.size - 1)
        lx, ly = (cx + dx[k]) % n, (cy + dy[k]) % n
        ldist = torus_delta(lx, gx, n) + torus_delta(ly, gy, n)
        use_long = ldist < dist - 1                   # grid move always reaches dist-1
        x[active] = np.where(use_long, lx, nx)
        y[active] = np.where(use_long, ly, ny)
        steps[active] += 1
        active = active[(x[active] != tx[active]) | (y[active] != ty[active])]
    return steps


def sweep(sizes=(100, 300, 1000), alphas=None, n_routes: int = 1000, seed: int = 0):
    """Mean greedy delivery time for every (lattice side, alpha)."""
    if alphas is None:
        alphas = np.round(np.arange(0.0, 4.01, 0.25), 2)
    rows = []
    for n in sizes:
        for a in alphas:
            steps = greedy_route_lengths(n, float(a), n_routes, seed)
            rows.append({"n": int(n), "alpha": float(a), "mean_steps": float(steps.mean()),
                         "sem": float(steps.std(ddof=1) / np.sqrt(len(steps))),
                         "median_steps": float(np.median(steps))})
    return rows


def explicit_lattice(n: int, alpha: float, seed: int = 0):
    """Small explicit instance (used by tests and the figures): the long-range
    contact of every node, as arrays lx[x, y], ly[x, y]."""
    rng = np.random.default_rng(seed)
    dx, dy, cdf = offset_table(n, alpha)
    k = np.minimum(np.searchsorted(cdf, rng.random((n, n))), cdf.size - 1)
    gx, gy = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
    return (gx + dx[k]) % n, (gy + dy[k]) % n
