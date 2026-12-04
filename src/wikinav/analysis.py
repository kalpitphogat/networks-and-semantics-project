"""Experiments behind every number and figure in the report.

Each function returns plain data (dicts / DataFrames); ``plots.py`` draws them
and ``notebooks/Navigating_Wikipedia.ipynb`` narrates them.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import embeddings, graph, navigators
from .data import Game, Wikispeedia, load
from .navigators import Route

BUDGET = navigators.DEFAULT_BUDGET


@dataclass
class Context:
    ws: Wikispeedia
    dist: np.ndarray          # click distance, -1 = unreachable
    emb_text: np.ndarray
    emb_link: np.ndarray
    sim_text: np.ndarray      # closeness matrices (larger = closer)
    sim_link: np.ndarray
    clo_cat: np.ndarray       # minus category-tree distance
    cat_dist: np.ndarray
    out_degree: np.ndarray
    in_degree: np.ndarray
    _order: np.ndarray | None = None
    _fusion: np.ndarray | None = None

    @property
    def order(self) -> np.ndarray:
        if self._order is None:
            self._order = navigators.semantic_order(self.sim_text)
        return self._order

    @property
    def fusion(self) -> np.ndarray:
        if self._fusion is None:
            self._fusion = navigators.rank_fusion(self.sim_text, self.sim_link, self.clo_cat)
        return self._fusion


def build_context() -> Context:
    ws = load()
    dist = graph.all_pairs_distances(ws)
    emb_text = embeddings.text_embeddings(ws)
    emb_link = embeddings.node2vec_embeddings(ws)
    cat = embeddings.category_distance_matrix(ws)
    return Context(
        ws, dist, emb_text, emb_link,
        embeddings.cosine_matrix(emb_text), embeddings.cosine_matrix(emb_link),
        -cat.astype(np.float32), cat,
        np.array([len(a) for a in ws.out_adj]), np.array([len(a) for a in ws.in_adj]),
    )


# ---------------------------------------------------------------------------
# pairs
# ---------------------------------------------------------------------------

def random_pairs(ctx: Context, n: int, seed: int = 0) -> np.ndarray:
    """Random (source, target) pairs for which a path exists."""
    rng = np.random.default_rng(seed)
    pairs = []
    while len(pairs) < n:
        s, t = rng.integers(ctx.ws.n, size=2)
        if s != t and ctx.dist[s, t] > 0:
            pairs.append((int(s), int(t)))
    return np.array(pairs)


def human_pairs(ctx: Context) -> pd.DataFrame:
    """One row per (source, target) pair that people played, with separate
    statistics for completed and abandoned games."""
    fin: dict[tuple[int, int], list[Game]] = defaultdict(list)
    aba: dict[tuple[int, int], list[Game]] = defaultdict(list)
    for g in ctx.ws.finished:
        fin[(g.source, g.target)].append(g)
    for g in ctx.ws.abandoned:
        aba[(g.source, g.target)].append(g)
    rows = []
    for (s, t) in sorted(set(fin) | set(aba)):
        f, a = fin.get((s, t), []), aba.get((s, t), [])
        clicks = [g.clicks for g in f]
        rows.append({
            "source": s, "target": t, "shortest": int(ctx.dist[s, t]),
            "n_finished": len(f), "n_abandoned": len(a),
            "human_median_clicks": float(np.median(clicks)) if clicks else np.nan,
            "human_best_clicks": float(min(clicks)) if clicks else np.nan,
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# running navigators
# ---------------------------------------------------------------------------

def navigator_suite(ctx: Context, hub_params=(0.4, 1.0)):
    """name -> function(s, t, rng) -> Route, for the organic network."""
    adj = ctx.ws.out_adj
    hub = navigators.make_hub_bonus(ctx.out_degree, *hub_params)
    return {
        "Greedy: text": lambda s, t, rng: navigators.greedy(adj, ctx.sim_text, s, t, BUDGET, rng),
        "Greedy: links (node2vec)": lambda s, t, rng: navigators.greedy(adj, ctx.sim_link, s, t, BUDGET, rng),
        "Greedy: category": lambda s, t, rng: navigators.greedy(adj, ctx.clo_cat, s, t, BUDGET, rng),
        "Greedy: ensemble": lambda s, t, rng: navigators.greedy(adj, ctx.fusion, s, t, BUDGET, rng),
        "Greedy: text + hubs": lambda s, t, rng: navigators.greedy(adj, ctx.sim_text, s, t, BUDGET, rng, hub_bonus=hub),
        "Random walk": lambda s, t, rng: navigators.random_walk(adj, s, t, BUDGET, rng),
    }


def run(nav, pairs, seed: int = 0) -> list[Route]:
    rng = np.random.default_rng(seed)
    return [nav(int(s), int(t), rng) for s, t in pairs]


def summarise(routes: list[Route], shortest: np.ndarray) -> dict:
    """Success rate within the budget, and click statistics over the successes."""
    ok = np.array([r.success for r in routes])
    clicks = np.array([r.clicks for r in routes], dtype=float)
    out = {"n": len(routes), "success_rate": float(ok.mean())}
    if ok.any():
        c, sp = clicks[ok], np.asarray(shortest, dtype=float)[ok]
        out.update(
            median_clicks=float(np.median(c)), mean_clicks=float(c.mean()),
            p90_clicks=float(np.percentile(c, 90)), mean_stretch=float((c / sp).mean()),
            optimal_share=float((c == sp).mean()),
            mean_clicks_all=float(np.where(ok, clicks, BUDGET).mean()),
            mean_back_clicks=float(np.mean([r.back_clicks for r, o in zip(routes, ok) if o])),
        )
    return out


def compare_on_random_pairs(ctx: Context, n_pairs: int = 3000, seed: int = 0, hub_params=(0.4, 1.0)):
    """Measure 1a: every navigator vs the shortest path on random pairs."""
    pairs = random_pairs(ctx, n_pairs, seed)
    sp = ctx.dist[pairs[:, 0], pairs[:, 1]]
    routes = {name: run(nav, pairs, seed) for name, nav in navigator_suite(ctx, hub_params).items()}
    table = pd.DataFrame({name: summarise(r, sp) for name, r in routes.items()}).T
    table.loc["Shortest path (needs the whole graph)"] = {
        "n": len(pairs), "success_rate": 1.0, "median_clicks": float(np.median(sp)),
        "mean_clicks": float(sp.mean()), "p90_clicks": float(np.percentile(sp, 90)),
        "mean_stretch": 1.0, "optimal_share": 1.0, "mean_back_clicks": 0.0}
    return pairs, routes, table


def compare_with_humans(ctx: Context, min_finished: int = 1, max_pairs: int | None = None,
                        seed: int = 0, hub_params=(0.4, 1.0)):
    """Measure 1b: navigators vs people, on exactly the pairs people completed."""
    hp = human_pairs(ctx)
    hp = hp[(hp.n_finished >= min_finished) & (hp.shortest > 0)].reset_index(drop=True)
    if max_pairs and len(hp) > max_pairs:
        hp = hp.sample(max_pairs, random_state=seed).reset_index(drop=True)
    pairs = hp[["source", "target"]].to_numpy()
    sp = hp.shortest.to_numpy()
    routes = {name: run(nav, pairs, seed) for name, nav in navigator_suite(ctx, hub_params).items()}
    for name, rs in routes.items():
        hp[name] = [r.clicks if r.success else np.nan for r in rs]
    table = pd.DataFrame({name: summarise(r, sp) for name, r in routes.items()}).T
    finished_clicks = hp.human_median_clicks.to_numpy()
    table.loc["Humans (completed games, median per pair)"] = {
        "n": len(hp), "success_rate": np.nan, "median_clicks": float(np.median(finished_clicks)),
        "mean_clicks": float(finished_clicks.mean()), "p90_clicks": float(np.percentile(finished_clicks, 90)),
        "mean_stretch": float((finished_clicks / sp).mean()),
        "optimal_share": float((hp.human_best_clicks.to_numpy() == sp).mean()), "mean_back_clicks": np.nan}
    table.loc["Shortest path (needs the whole graph)"] = {
        "n": len(hp), "success_rate": 1.0, "median_clicks": float(np.median(sp)), "mean_clicks": float(sp.mean()),
        "p90_clicks": float(np.percentile(sp, 90)), "mean_stretch": 1.0, "optimal_share": 1.0,
        "mean_back_clicks": 0.0}
    return hp, routes, table


def tune_hub_bonus(ctx: Context, n_pairs: int = 2000, seed: int = 123,
                   betas=(0.0, 0.1, 0.2, 0.3, 0.4, 0.6), decays=(0.5, 0.75, 1.0)) -> pd.DataFrame:
    """Grid search for the hub-bonus navigator on a development set of pairs
    (a different seed from every evaluation set)."""
    pairs = random_pairs(ctx, n_pairs, seed)
    sp = ctx.dist[pairs[:, 0], pairs[:, 1]]
    rows = []
    for beta in betas:
        for decay in (decays if beta > 0 else (1.0,)):
            hub = navigators.make_hub_bonus(ctx.out_degree, beta, decay)
            nav = lambda s, t, rng: navigators.greedy(ctx.ws.out_adj, ctx.sim_text, s, t, BUDGET, rng, hub_bonus=hub)
            s = summarise(run(nav, pairs, seed), sp)
            # one number to optimise: mean clicks, counting a failure as the full budget
            s["mean_clicks_all"] = s["success_rate"] * s["mean_clicks"] + (1 - s["success_rate"]) * BUDGET
            rows.append({"beta": beta, "decay": decay, **s})
    return pd.DataFrame(rows).sort_values("mean_clicks_all").reset_index(drop=True)


def random_walk_hitting(ctx: Context, n_pairs: int = 300, budget: int = 20000, seed: int = 5) -> dict:
    """How long does the random-walk baseline really take, given a huge budget?"""
    pairs = random_pairs(ctx, n_pairs, seed)
    rng = np.random.default_rng(seed)
    routes = [navigators.random_walk(ctx.ws.out_adj, int(s), int(t), budget, rng) for s, t in pairs]
    clicks = np.array([r.clicks for r in routes])
    ok = np.array([r.success for r in routes])
    return {"n_pairs": n_pairs, "budget": budget, "success_rate": float(ok.mean()),
            "median_clicks_successful": float(np.median(clicks[ok])) if ok.any() else np.nan,
            "mean_clicks_successful": float(clicks[ok].mean()) if ok.any() else np.nan,
            "success_within_100": float((ok & (clicks <= 100)).mean())}


# ---------------------------------------------------------------------------
# overlay
# ---------------------------------------------------------------------------

def _overlay_stats(routes: list[Route], sp: np.ndarray, budget: int) -> dict:
    s = summarise(routes, sp)
    ok = [r for r in routes if r.success]
    hops = sum(r.clicks for r in ok)
    ov = sum(len(r.overlay_hops) for r in ok)
    # where on the route are overlay links used?  0 = first click, 1 = last click
    pos = [h / max(r.clicks - 1, 1) for r in ok for h in r.overlay_hops if r.clicks > 1]
    s.update(
        mean_clicks_all=s["success_rate"] * s.get("mean_clicks", 0.0) + (1 - s["success_rate"]) * budget,
        overlay_hop_share=ov / hops if hops else 0.0,
        overlay_hop_position=float(np.mean(pos)) if pos else np.nan,
        routes_using_overlay=float(np.mean([len(r.overlay_hops) > 0 for r in ok])) if ok else 0.0,
    )
    return s


def overlay_sweep(ctx: Context, base_adj=None, closeness=None, modes=("rank", "hops"),
                  alphas=(0.0, 0.5, 1.0, 1.5, 2.0, 3.0), ks=(1, 2, 4, 8), n_pairs: int = 1500,
                  seeds=(0, 1, 2), budget: int = BUDGET, pair_seed: int = 7, pairs=None) -> pd.DataFrame:
    """Measure 2: greedy routing on (base network + overlay) for every overlay
    recipe. Also returns the no-overlay baseline as rows with k = 0."""
    base_adj = ctx.ws.out_adj if base_adj is None else base_adj
    closeness = ctx.sim_text if closeness is None else closeness
    if pairs is None:
        pairs = random_pairs(ctx, n_pairs, pair_seed)
    sp = ctx.dist[pairs[:, 0], pairs[:, 1]]
    rows = []
    base = [navigators.greedy(base_adj, closeness, int(s), int(t), budget, np.random.default_rng(0)) for s, t in pairs]
    rows.append({"mode": "none", "alpha": np.nan, "k": 0, "seed": 0, **_overlay_stats(base, sp, budget)})
    for mode in modes:
        for k in ks:
            for alpha in alphas:
                for seed in seeds:
                    rng = np.random.default_rng(1000 * seed + 17)
                    ov = navigators.build_overlay(mode, k, alpha, rng, base_adj, order=ctx.order, hop_dist=ctx.dist)
                    routes = [navigators.greedy(base_adj, closeness, int(s), int(t), budget, rng, overlay=ov)
                              for s, t in pairs]
                    rows.append({"mode": mode, "alpha": alpha, "k": k, "seed": seed,
                                 **_overlay_stats(routes, sp, budget)})
    return pd.DataFrame(rows)


def semantic_lattice_sweep(ctx: Context, m: int = 4, alphas=None, n_pairs: int = 2000, seeds=tuple(range(8)),
                           budget: int = 300) -> pd.DataFrame:
    """Our own control experiment: Kleinberg's model transplanted into semantic
    space. Local links = each article's m nearest semantic neighbours (no
    Wikipedia links at all); one long-range link per article with
    P ~ rank^-alpha. Does an optimal alpha appear, as the theory predicts?"""
    if alphas is None:
        alphas = (0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 3.0)
    local = navigators.knn_graph(ctx.order, m)
    rng = np.random.default_rng(11)
    pairs = np.array([rng.choice(ctx.ws.n, size=2, replace=False) for _ in range(n_pairs)])
    sp = np.ones(len(pairs))    # stretch is meaningless here; unused
    rows = []
    base = [navigators.greedy(local, ctx.sim_text, int(s), int(t), budget, np.random.default_rng(0)) for s, t in pairs]
    rows.append({"alpha": np.nan, "k": 0, "seed": 0, **_overlay_stats(base, sp, budget)})
    for alpha in alphas:
        for seed in seeds:
            r = np.random.default_rng(2000 * seed + 3)
            ov = navigators.build_overlay("rank", 1, alpha, r, local, order=ctx.order)
            routes = [navigators.greedy(local, ctx.sim_text, int(s), int(t), budget, r, overlay=ov) for s, t in pairs]
            rows.append({"alpha": alpha, "k": 1, "seed": seed, **_overlay_stats(routes, sp, budget)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# hubs
# ---------------------------------------------------------------------------

def hub_analysis(ctx: Context) -> pd.DataFrame:
    """Measure 3: where do people route through, vs where shortest paths go?

    human_traffic      number of completed games that pass through the article
                       (end points excluded)
    betweenness        classic betweenness over ALL ordered pairs
    expected_traffic   our null model: betweenness restricted to the games people
                       actually played - the traffic each article would get if
                       every one of those games had followed a random shortest path
    """
    ws = ctx.ws
    A = graph.adjacency(ws)
    traffic = np.zeros(ws.n)
    games_from: dict[int, Counter] = defaultdict(Counter)
    for g in ws.finished:
        for v in set(g.pages[1:-1]) - {g.source, g.target}:
            traffic[v] += 1
        games_from[g.source][g.target] += 1

    def weights(s):
        w = np.zeros(ws.n)
        for t, c in games_from[s].items():
            w[t] = c
        return w

    expected = graph.betweenness(A, ctx.dist, target_weights=weights, sources=sorted(games_from))
    bc = graph.betweenness(A, ctx.dist)
    pr = graph.pagerank(A)
    df = pd.DataFrame({
        "article": ws.names, "category": ws.top_category, "human_traffic": traffic,
        "expected_traffic": expected, "betweenness": bc, "pagerank": pr,
        "out_degree": ctx.out_degree, "in_degree": ctx.in_degree,
    })
    df["human_share"] = df.human_traffic / len(ws.finished)
    df["expected_share"] = df.expected_traffic / len(ws.finished)
    df["over_use"] = (df.human_traffic + 20) / (df.expected_traffic + 20)   # smoothed ratio
    return df


def hub_correlations(df: pd.DataFrame) -> dict:
    out = {}
    for col in ("betweenness", "expected_traffic", "out_degree", "in_degree", "pagerank"):
        out[col] = float(spearmanr(df.human_traffic, df[col]).statistic)
    top_h = set(df.nlargest(20, "human_traffic").article)
    out["top20_overlap_with_betweenness"] = len(top_h & set(df.nlargest(20, "betweenness").article))
    out["top20_overlap_with_expected"] = len(top_h & set(df.nlargest(20, "expected_traffic").article))
    return out


# ---------------------------------------------------------------------------
# topic drift
# ---------------------------------------------------------------------------

def drift_profile(ctx: Context, paths: list[list[int]], lengths=(3, 4, 5, 6, 7), pagerank=None) -> pd.DataFrame:
    """Measure 4: for detour-free paths with L clicks, the average at each step of
    similarity to the start, similarity to the target, remaining clicks and how
    general the article is (out-degree)."""
    acc: dict[tuple[int, int], list] = defaultdict(list)
    for p in paths:
        L = len(p) - 1
        if L not in lengths:
            continue
        s, t = p[0], p[-1]
        for i, v in enumerate(p):
            acc[(L, i)].append((ctx.sim_text[v, s], ctx.sim_text[v, t], ctx.dist[v, t], ctx.out_degree[v],
                                0.0 if pagerank is None else pagerank[v]))
    rows = []
    for (L, i), vals in sorted(acc.items()):
        a = np.array(vals, dtype=float)
        rows.append({"length": L, "step": i, "n_paths": len(a), "sim_to_start": a[:, 0].mean(),
                     "sim_to_target": a[:, 1].mean(), "clicks_to_target": a[:, 2].mean(),
                     "out_degree": np.median(a[:, 3]), "out_degree_mean": a[:, 3].mean(),
                     "pagerank": a[:, 4].mean()})
    return pd.DataFrame(rows)


def drift_summary(ctx: Context, paths: list[list[int]]) -> dict:
    """Do paths go *out* to a general article first and then *in*?"""
    hub_first = away_first = n = 0
    peak_pos = []
    for p in paths:
        if len(p) < 4:
            continue
        n += 1
        s, t = p[0], p[-1]
        deg = ctx.out_degree[p[:-1]]                 # the target's own degree is irrelevant
        k = int(np.argmax(deg))
        peak_pos.append(k / (len(p) - 2))
        hub_first += 0 < k <= (len(p) - 2) / 2
        away_first += ctx.sim_text[p[1], t] < ctx.sim_text[s, t]
    return {"n_paths": n,
            "share_most_general_article_in_first_half": float(np.mean(np.array(peak_pos) <= 0.5)),
            "share_peak_strictly_after_start_and_in_first_half": hub_first / n,
            "share_first_click_moves_away_from_target": away_first / n,
            "mean_relative_position_of_most_general_article": float(np.mean(peak_pos))}


# ---------------------------------------------------------------------------
# surprising links
# ---------------------------------------------------------------------------

def surprising_links(ctx: Context, top: int = 20):
    """Measure 5: far apart in meaning, yet one or two clicks apart - and the
    reverse: near in meaning but many clicks apart."""
    ws = ctx.ws
    rows = []
    for u, nbrs in enumerate(ws.out_adj):
        for v in nbrs:
            rows.append((u, int(v), float(ctx.sim_text[u, v])))
    direct = pd.DataFrame(rows, columns=["u", "v", "similarity"]).nsmallest(top, "similarity")
    direct["from"] = [ws.names[u] for u in direct.u]
    direct["to"] = [ws.names[v] for v in direct.v]
    direct["mutual"] = [bool((ws.out_adj[v] == u).any()) for u, v in zip(direct.u, direct.v)]

    sim2 = np.where(ctx.dist == 2, ctx.sim_text, np.inf)
    flat = np.argsort(sim2, axis=None)[:top]
    two = []
    for f in flat:
        u, v = divmod(int(f), ws.n)
        via = [int(w) for w in ws.out_adj[u] if (ws.out_adj[w] == v).any()]
        two.append({"from": ws.names[u], "via": ", ".join(ws.names[w] for w in via[:3]),
                    "n_bridges": len(via), "to": ws.names[v], "similarity": float(ctx.sim_text[u, v])})
    two = pd.DataFrame(two)

    far = np.where((ctx.dist >= 5) | (ctx.dist < 0), ctx.sim_text, -np.inf)
    np.fill_diagonal(far, -np.inf)
    flat = np.argsort(-far, axis=None)[:top]
    rev = []
    for f in flat:
        u, v = divmod(int(f), ws.n)
        rev.append({"from": ws.names[u], "to": ws.names[v], "similarity": float(ctx.sim_text[u, v]),
                    "clicks": "no path" if ctx.dist[u, v] < 0 else int(ctx.dist[u, v])})
    rev = pd.DataFrame(rev)

    by_dist = []
    off = ~np.eye(ws.n, dtype=bool)
    for d in sorted(set(np.unique(ctx.dist)) - {0}):
        mask = (ctx.dist == d) & off
        vals = ctx.sim_text[mask]
        by_dist.append({"clicks": "no path" if d < 0 else int(d), "n_pairs": int(mask.sum()),
                        "mean_similarity": float(vals.mean()), "p10": float(np.percentile(vals, 10)),
                        "p90": float(np.percentile(vals, 90))})
    return direct[["from", "to", "similarity", "mutual"]].reset_index(drop=True), two, rev, pd.DataFrame(by_dist)


# ---------------------------------------------------------------------------
# topical diameter
# ---------------------------------------------------------------------------

def topical_diameter(ctx: Context):
    """Measure 6: for every ordered pair of top-level categories (A, B), the
    largest number of clicks needed to get from an article in A to an article in
    B (over pairs that are connected at all), with the pair that attains it."""
    ws = ctx.ws
    members: dict[str, list[int]] = defaultdict(list)
    for i, cats in enumerate(ws.categories):
        for top in {c[0].replace("_", " ") for c in cats}:
            members[top].append(i)
    names = sorted(members)
    k = len(names)
    diam = np.zeros((k, k), dtype=int)
    mean = np.zeros((k, k))
    unreachable = np.zeros((k, k))
    witness = {}
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            sub = ctx.dist[np.ix_(members[a], members[b])].astype(int)
            valid = sub > 0
            diam[i, j] = sub[valid].max()
            mean[i, j] = sub[valid].mean()
            unreachable[i, j] = (sub < 0).mean()
            r, c = np.unravel_index(np.argmax(np.where(valid, sub, -1)), sub.shape)
            witness[(a, b)] = (ws.names[members[a][r]], ws.names[members[b][c]])
    sizes = {a: len(members[a]) for a in names}
    return names, diam, mean, unreachable, witness, sizes


# ---------------------------------------------------------------------------
# completed vs abandoned games
# ---------------------------------------------------------------------------

def games_table(ctx: Context) -> pd.DataFrame:
    rows = []
    for g in ctx.ws.finished + ctx.ws.abandoned:
        last = g.pages[-1]
        rows.append({
            "finished": g.finished, "quit_type": g.quit_type or "finished", "clicks": g.clicks,
            "duration": g.duration, "shortest": int(ctx.dist[g.source, g.target]),
            "target_in_degree": int(ctx.in_degree[g.target]),
            "source_out_degree": int(ctx.out_degree[g.source]),
            "sim_source_target": float(ctx.sim_text[g.source, g.target]),
            "clicks_left_at_end": int(ctx.dist[last, g.target]),
            "sim_end_target": float(ctx.sim_text[last, g.target]),
            "back_clicks": g.clicks - (len(g.path) - 1) if g.finished else sum(
                1 for a, b, c in zip(g.pages, g.pages[1:], g.pages[2:]) if a == c),
        })
    return pd.DataFrame(rows)


def completion_by_difficulty(ctx: Context, games: pd.DataFrame, machine_routes: dict | None = None,
                             machine_pairs: np.ndarray | None = None) -> pd.DataFrame:
    """Share of human games completed, by shortest-path length of the pair -
    next to the success rate of a navigator on ``machine_pairs`` of that length
    (in the notebook: the pair of every game people played, completed or not)."""
    g = games[games.shortest > 0]
    out = g.groupby("shortest").agg(games=("finished", "size"), human_completion=("finished", "mean"))
    if machine_routes is not None:
        sp = ctx.dist[machine_pairs[:, 0], machine_pairs[:, 1]]
        for name, routes in machine_routes.items():
            ok = np.array([r.success for r in routes])
            out[name] = pd.Series({int(d): float(ok[sp == d].mean()) for d in np.unique(sp)})
    return out
