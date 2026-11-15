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


class OffsetSampler:
    """Draws long-range offsets (dx, dy) with P ~ d^-alpha using O(n) memory.

    ``offset_table`` enumerates all n^2 offsets, which is exact but too big for
    large lattices. Here we first draw the distance d (there are count(d) nodes
    at distance d, so P(d) ~ count(d) d^-alpha), then a node uniformly among
    those at distance d. Requires an odd side n = 2h + 1, for which the number
    of 1-D offsets of size r is 1 (r = 0) or 2 (1 <= r <= h).
    """

    def __init__(self, n: int, alpha: float):
        if n % 2 == 0:
            raise ValueError("OffsetSampler needs an odd lattice side")
        self.n, self.h = n, n // 2
        c1 = np.full(self.h + 1, 2.0)
        c1[0] = 1.0
        self.count = np.convolve(c1, c1)            # nodes at distance d, d = 0 .. 2h
        d = np.arange(1, 2 * self.h + 1, dtype=np.float64)
        cdf = np.cumsum(self.count[1:] * d ** (-alpha))
        self.cdf = cdf / cdf[-1]

    def draw(self, size: int, rng) -> tuple[np.ndarray, np.ndarray]:
        h = self.h
        d = np.minimum(np.searchsorted(self.cdf, rng.random(size)), 2 * h - 1) + 1
        lo, hi = np.maximum(0, d - h), np.minimum(d, h)
        a = np.empty(size, dtype=np.int64)          # |dx|
        todo = np.arange(size)
        while todo.size:                            # rejection: weight c1[a] * c1[d - a] in {2, 4}
            cand = rng.integers(lo[todo], hi[todo] + 1)
            w = np.where(cand == 0, 1, 2) * np.where(d[todo] - cand == 0, 1, 2)
            ok = rng.random(todo.size) < w / 4.0
            a[todo[ok]] = cand[ok]
            todo = todo[~ok]
        b = d - a
        return a * rng.choice((-1, 1), size), b * rng.choice((-1, 1), size)


def greedy_route_lengths(n: int, alpha: float, n_routes: int = 1000, seed: int = 0,
                         table=None) -> np.ndarray:
    """Number of greedy steps for ``n_routes`` random (source, target) pairs.

    Odd n uses the O(n)-memory ``OffsetSampler``; even n (or an explicit
    ``table``) uses the full offset table."""
    rng = np.random.default_rng(seed)
    sampler = None
    if table is None and n % 2 == 1:
        sampler = OffsetSampler(n, alpha)
    else:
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
        if sampler is not None:
            ox, oy = sampler.draw(active.size, rng)
        else:
            k = np.minimum(np.searchsorted(cdf, rng.random(active.size)), cdf.size - 1)
            ox, oy = dx[k], dy[k]
        lx, ly = (cx + ox) % n, (cy + oy) % n
        ldist = torus_delta(lx, gx, n) + torus_delta(ly, gy, n)
        use_long = ldist < dist - 1                   # grid move always reaches dist-1
        x[active] = np.where(use_long, lx, nx)
        y[active] = np.where(use_long, ly, ny)
        steps[active] += 1
        active = active[(x[active] != tx[active]) | (y[active] != ty[active])]
    return steps


def sweep(sizes=(101, 301, 1001), alphas=None, n_routes: int = 1000, seed: int = 0):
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


def theory_exponent(alpha: float) -> float:
    """Kleinberg's lower-bound exponent: greedy delivery time grows at least like
    n^beta with beta = (2 - alpha)/3 for alpha < 2 and (alpha - 2)/(alpha - 1)
    for alpha > 2; at alpha = 2 it is polylogarithmic (beta = 0)."""
    if alpha < 2:
        return (2 - alpha) / 3
    return (alpha - 2) / (alpha - 1)


def fitted_exponents(rows, min_n: int = 0):
    """Least-squares slope of log(mean steps) against log(n), per alpha."""
    out = []
    for a in sorted({r["alpha"] for r in rows}):
        pts = [(r["n"], r["mean_steps"]) for r in rows if r["alpha"] == a and r["n"] >= min_n]
        x, y = np.log([p[0] for p in pts]), np.log([p[1] for p in pts])
        out.append({"alpha": a, "fitted_exponent": float(np.polyfit(x, y, 1)[0]),
                    "theory_lower_bound": theory_exponent(a)})
    return out
