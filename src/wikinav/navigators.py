"""Decentralised navigators.

Every navigator obeys the same rule of the game: standing on an article, it
sees ONLY that article's out-links (plus, if an overlay is switched on, the
article's overlay links). It never looks at the links of an article it has
not opened. Like a human player it may press "back", and a back click costs
one click.

A route is returned as a ``Route``: the pages shown in order, whether the
target was reached within the click budget, and which hops used overlay links.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

DEFAULT_BUDGET = 100


@dataclass
class Route:
    pages: list[int]
    success: bool
    clicks: int
    overlay_hops: list[int]      # indices i such that pages[i] -> pages[i+1] used an overlay link
    back_clicks: int = 0

    @property
    def path(self) -> list[int]:
        """Pages with the backtracked detours removed."""
        stack: list[int] = []
        for p in self.pages:
            if len(stack) >= 2 and stack[-2] == p:
                stack.pop()
            else:
                stack.append(p)
        return stack


def greedy(out_adj, closeness, s: int, t: int, budget: int = DEFAULT_BUDGET, rng=None,
           overlay=None, hub_bonus=None) -> Route:
    """Greedy routing with memory.

    At each step move to the not-yet-visited out-neighbour that is closest to
    the target according to ``closeness`` (an N x N matrix, larger = closer; only
    column t is read, and only at rows of visible neighbours). If the target
    itself is among the visible links, click it. If every visible link has been
    visited already, click "back".

    overlay    optional list of arrays: extra links per node (long-range overlay).
    hub_bonus  optional callable(step, candidates) -> array added to the scores
               (used by the hub-bonus navigator).
    """
    rng = rng or np.random.default_rng(0)
    col = closeness[:, t]
    pages, stack, visited = [s], [s], {s}
    overlay_hops: list[int] = []
    clicks = back = 0
    while clicks < budget:
        u = stack[-1]
        if u == t:
            break
        organic = out_adj[u]
        extra = overlay[u] if overlay is not None else None
        nbrs = organic if extra is None or len(extra) == 0 else np.concatenate([organic, extra])
        if len(nbrs) and (nbrs == t).any():
            nxt = t
            via_overlay = not (organic == t).any()
        else:
            cand = np.array([v for v in nbrs if int(v) not in visited], dtype=np.int64)
            if cand.size == 0:
                stack.pop()
                if not stack:
                    break
                pages.append(stack[-1])
                clicks += 1
                back += 1
                continue
            score = col[cand].astype(np.float64)
            if hub_bonus is not None:
                score = score + hub_bonus(len(stack) - 1, cand)
            best = np.flatnonzero(score >= score.max() - 1e-12)
            nxt = int(cand[best[0] if best.size == 1 else rng.choice(best)])
            via_overlay = extra is not None and not (organic == nxt).any()
        if via_overlay:
            overlay_hops.append(len(pages) - 1)
        pages.append(nxt)
        stack.append(nxt)
        visited.add(nxt)
        clicks += 1
    return Route(pages, pages[-1] == t, clicks, overlay_hops, back)


def random_walk(out_adj, s: int, t: int, budget: int = DEFAULT_BUDGET, rng=None) -> Route:
    """Baseline: follow a uniformly random out-link at every step (a dead-end
    article forces a back click). No memory, no notion of closeness - not even
    recognising the target among the links."""
    rng = rng or np.random.default_rng(0)
    pages = [s]
    prev = s
    clicks = back = 0
    while clicks < budget and pages[-1] != t:
        u = pages[-1]
        nbrs = out_adj[u]
        if len(nbrs) == 0:
            if u == prev:
                break
            nxt = prev
            back += 1
        else:
            nxt = int(nbrs[rng.integers(len(nbrs))])
        prev = u
        pages.append(nxt)
        clicks += 1
    return Route(pages, pages[-1] == t, clicks, [], back)


def make_hub_bonus(out_degree: np.ndarray, beta: float, decay: float):
    """Bonus for well-connected articles:
    beta * decay^step * log(1 + outdeg) / log(1 + max outdeg).

    With decay < 1 the bonus fades with every click, which encodes the human
    strategy reported by West & Leskovec (2012): first get out to a hub, then
    home in on the target by content. With decay = 1 it never fades."""
    norm = np.log1p(out_degree) / np.log1p(out_degree.max())

    def bonus(step: int, cand: np.ndarray) -> np.ndarray:
        return beta * (decay ** step) * norm[cand]

    return bonus


def rank_fusion(*closeness_matrices: np.ndarray) -> np.ndarray:
    """Average of z-scored closeness matrices (ensemble of text + link + category)."""
    out = np.zeros(closeness_matrices[0].shape, dtype=np.float32)
    for m in closeness_matrices:
        m = m.astype(np.float32)
        out += (m - m.mean()) / m.std()
    return out / len(closeness_matrices)


# ---------------------------------------------------------------------------
# Long-range overlay
# ---------------------------------------------------------------------------

def build_overlay(mode: str, k: int, alpha: float, rng, out_adj, *, order=None, hop_dist=None):
    """Give every node ``k`` extra out-links to distant topics.

    mode = "rank"  P(u -> v) ~ rank_u(v)^-alpha, where rank_u(v) is the position
                   of v when all articles are sorted by semantic closeness to u
                   (``order[u]`` = that ordering, order[u, 0] == u). Rank is the
                   right notion of distance when points are not spread evenly
                   (Liben-Nowell et al. 2005); alpha = 0 is the uniform overlay.
    mode = "hops"  P(u -> v) ~ d(u, v)^-alpha, d = click distance in the organic
                   network (``hop_dist``), over reachable v.
    Existing out-neighbours and the node itself are never chosen.
    """
    n = len(out_adj)
    overlay = []
    if mode == "rank":
        ranks = np.arange(1, n, dtype=np.float64)
        cdf = np.cumsum(ranks ** (-alpha))
        cdf /= cdf[-1]
        for u in range(n):
            taken = set(out_adj[u].tolist())
            chosen: list[int] = []
            tries = 0
            while len(chosen) < k and tries < 50:
                draw = np.minimum(np.searchsorted(cdf, rng.random(4 * k)), n - 2) + 1
                for v in order[u, draw]:
                    v = int(v)
                    if v not in taken and v != u:
                        taken.add(v)
                        chosen.append(v)
                        if len(chosen) == k:
                            break
                tries += 1
            overlay.append(np.array(chosen, dtype=np.int32))
    elif mode == "hops":
        for u in range(n):
            d = hop_dist[u].astype(np.float64)
            w = np.where(d >= 2, 1.0, 0.0)
            w[d >= 2] = d[d >= 2] ** (-alpha)
            total = w.sum()
            m = min(k, int((w > 0).sum()))
            if m == 0:
                overlay.append(np.array([], dtype=np.int32))
                continue
            overlay.append(rng.choice(n, size=m, replace=False, p=w / total).astype(np.int32))
    else:
        raise ValueError(mode)
    return overlay


def semantic_order(sim: np.ndarray) -> np.ndarray:
    """order[u] = all articles sorted from semantically closest to farthest
    (order[u, 0] == u)."""
    order = np.argsort(-sim, axis=1, kind="stable").astype(np.int32)
    # make sure self is first even if a duplicate article ties with it
    for u in np.flatnonzero(order[:, 0] != np.arange(len(order))):
        row = order[u]
        pos = int(np.flatnonzero(row == u)[0])
        row[1:pos + 1] = row[:pos].copy()
        row[0] = u
    return order


def knn_graph(order: np.ndarray, m: int):
    """Purely local network: every article linked (both ways) to its m nearest
    semantic neighbours. The semantic analogue of Kleinberg's grid."""
    n = len(order)
    sets = [set() for _ in range(n)]
    for u in range(n):
        for v in order[u, 1:m + 1]:
            sets[u].add(int(v))
            sets[int(v)].add(u)
    return [np.array(sorted(s), dtype=np.int32) for s in sets]
