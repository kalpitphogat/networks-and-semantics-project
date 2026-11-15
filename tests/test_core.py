"""Unit tests for the pieces every reported number depends on.
They use tiny synthetic graphs, so they run without the dataset."""
import networkx as nx
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import shortest_path

from wikinav import analysis, graph, lattice, navigators
from wikinav.data import _resolve
from wikinav.embeddings import category_tree_distance


def _random_digraph(n=60, p=0.08, seed=1):
    g = nx.gnp_random_graph(n, p, seed=seed, directed=True)
    A = sparse.csr_matrix(nx.to_scipy_sparse_array(g, nodelist=range(n), dtype=float))
    d = shortest_path(A, method="D", directed=True, unweighted=True)
    dist = np.where(np.isinf(d), -1, d).astype(np.int8)
    out_adj = [np.array(sorted(g.successors(u)), dtype=np.int32) for u in range(n)]
    return g, A, dist, out_adj


# ---------------------------------------------------------------- data ----
def test_back_clicks_are_resolved():
    index = {"A": 0, "B": 1, "C": 2, "D": 3}
    pages, path = _resolve(["A", "B", "<", "C", "D"], index)
    assert pages == [0, 1, 0, 2, 3]          # every page shown, 4 clicks
    assert path == [0, 2, 3]                 # detour removed
    assert _resolve(["A", "<"], index) is None
    assert _resolve(["A", "Unknown"], index) is None


def test_category_tree_distance():
    assert category_tree_distance(("Science", "Biology", "Birds"), ("Science", "Biology", "Birds")) == 0
    assert category_tree_distance(("Science", "Biology", "Birds"), ("Science", "Biology")) == 1
    assert category_tree_distance(("Science", "Biology"), ("Science", "Physics")) == 2
    assert category_tree_distance(("Science", "Biology", "Birds"), ("History",)) == 4


# --------------------------------------------------------------- graph ----
def test_betweenness_matches_networkx():
    g, A, dist, _ = _random_digraph()
    ours = graph.betweenness(A, dist)
    ref = nx.betweenness_centrality(g, normalized=False)
    assert np.allclose(ours, [ref[i] for i in range(len(ours))])


def test_weighted_betweenness_single_game():
    # path graph 0 -> 1 -> 2 -> 3 : one game 0 -> 3 passes through 1 and 2 only
    A = sparse.csr_matrix(np.diag(np.ones(3), 1))
    d = shortest_path(A, method="D", directed=True, unweighted=True)
    dist = np.where(np.isinf(d), -1, d).astype(np.int8)
    w = np.zeros(4)
    w[3] = 1
    bc = graph.betweenness(A, dist, target_weights=lambda s: w, sources=[0])
    assert np.allclose(bc, [0, 1, 1, 0])


def test_random_shortest_path_is_shortest():
    _, _, dist, out_adj = _random_digraph()
    rng = np.random.default_rng(0)
    for s, t in [(0, 5), (3, 40), (10, 11)]:
        p = graph.random_shortest_path(out_adj, dist, s, t, rng)
        if dist[s, t] < 0:
            assert p is None
        else:
            assert len(p) - 1 == dist[s, t]
            assert all(b in out_adj[a] for a, b in zip(p, p[1:]))


def test_pagerank_sums_to_one():
    _, A, _, _ = _random_digraph()
    assert abs(graph.pagerank(A).sum() - 1) < 1e-8


# ---------------------------------------------------------- navigators ----
def test_greedy_follows_closeness_and_only_uses_links():
    _, _, dist, out_adj = _random_digraph()
    closeness = -dist.astype(np.float32)        # an oracle: closeness = -true distance
    closeness[dist < 0] = -99
    for s, t in [(0, 5), (3, 40), (7, 22)]:
        if dist[s, t] <= 0:
            continue
        r = navigators.greedy(out_adj, closeness, s, t)
        assert r.success and r.clicks == dist[s, t]      # oracle greedy = shortest path
        assert all(b in out_adj[a] or (a in out_adj[b]) for a, b in zip(r.pages, r.pages[1:]))


def test_greedy_backtracks_out_of_dead_end():
    # 0 -> 1 (dead end, looks closest), 0 -> 2 -> 3 (target)
    out_adj = [np.array([1, 2]), np.array([], dtype=int), np.array([3]), np.array([], dtype=int)]
    closeness = np.zeros((4, 4), dtype=np.float32)
    closeness[1, 3] = 0.9
    closeness[2, 3] = 0.1
    r = navigators.greedy(out_adj, closeness, 0, 3)
    assert r.pages == [0, 1, 0, 2, 3] and r.success and r.clicks == 4 and r.back_clicks == 1
    assert r.path == [0, 2, 3]


def test_greedy_respects_budget_and_reports_failure():
    out_adj = [np.array([1]), np.array([0]), np.array([], dtype=int)]
    r = navigators.greedy(out_adj, np.zeros((3, 3), dtype=np.float32), 0, 2, budget=10)
    assert not r.success and r.clicks <= 10


def test_random_walk_stays_on_links():
    _, _, _, out_adj = _random_digraph()
    r = navigators.random_walk(out_adj, 0, 5, budget=50, rng=np.random.default_rng(3))
    assert r.clicks <= 50
    assert all(b in out_adj[a] or a in out_adj[b] for a, b in zip(r.pages, r.pages[1:]))


def test_overlay_adds_k_new_links():
    _, _, dist, out_adj = _random_digraph()
    n = len(out_adj)
    rng = np.random.default_rng(0)
    sim = rng.random((n, n)).astype(np.float32)
    np.fill_diagonal(sim, 2.0)
    order = navigators.semantic_order(sim)
    assert (order[:, 0] == np.arange(n)).all()
    for mode in ("rank", "hops"):
        ov = navigators.build_overlay(mode, 3, 1.0, rng, out_adj, order=order, hop_dist=dist)
        for u in range(n):
            assert u not in ov[u]
            assert not set(ov[u].tolist()) & set(out_adj[u].tolist())
            assert len(set(ov[u].tolist())) == len(ov[u]) <= 3
        assert sum(len(o) for o in ov) > 2.5 * n


def test_overlay_alpha_controls_range():
    """Large alpha -> overlay links go to near-ranked nodes; alpha = 0 -> uniform."""
    n = 400
    out_adj = [np.array([], dtype=np.int32) for _ in range(n)]
    order = np.array([np.roll(np.arange(n), -u) for u in range(n)], dtype=np.int32)  # rank = ring offset
    rng = np.random.default_rng(0)

    def mean_rank(alpha):
        ov = navigators.build_overlay("rank", 1, alpha, rng, out_adj, order=order)
        return np.mean([(ov[u][0] - u) % n for u in range(n)])

    assert mean_rank(3.0) < 5 < 150 < mean_rank(0.0)


def test_overlay_route_marks_overlay_hops():
    out_adj = [np.array([1]), np.array([2]), np.array([3]), np.array([], dtype=int)]
    overlay = [np.array([3]), np.array([], dtype=int), np.array([], dtype=int), np.array([], dtype=int)]
    r = navigators.greedy(out_adj, np.zeros((4, 4), dtype=np.float32), 0, 3, overlay=overlay)
    assert r.pages == [0, 3] and r.overlay_hops == [0]


# ------------------------------------------------------------- lattice ----
def test_lattice_greedy_never_worse_than_grid_and_alpha_matters():
    n = 61
    for alpha in (0.0, 2.0, 8.0):
        steps = lattice.greedy_route_lengths(n, alpha, n_routes=300, seed=1)
        assert steps.max() <= n          # torus diameter = 2 * (n // 2)
    # with a huge alpha every long-range link is a grid neighbour: pure grid routing (mean ~ n/2)
    far = lattice.greedy_route_lengths(n, 12.0, n_routes=2000, seed=2).mean()
    assert abs(far - n / 2) < 2.5
    near2 = lattice.greedy_route_lengths(n, 2.0, n_routes=2000, seed=2).mean()
    assert near2 < 0.6 * far


def test_lattice_offsets_follow_power_law():
    dx, dy, cdf = lattice.offset_table(51, 2.0)
    p = np.diff(np.concatenate([[0], cdf]))
    d = np.abs(dx) + np.abs(dy)
    # P(specific node at distance 1) / P(specific node at distance 5) = 5^2
    assert np.isclose(p[d == 1][0] / p[d == 5][0], 25.0)


def test_offset_sampler_matches_exact_table():
    """The O(n) sampler must reproduce the exact distribution of distances."""
    n, alpha = 21, 1.5
    dx, dy, cdf = lattice.offset_table(n, alpha)
    p = np.diff(np.concatenate([[0], cdf]))
    d = np.abs(dx) + np.abs(dy)
    exact = np.bincount(d, weights=p, minlength=n)
    rng = np.random.default_rng(0)
    ox, oy = lattice.OffsetSampler(n, alpha).draw(400_000, rng)
    assert np.abs(ox).max() <= n // 2 and np.abs(oy).max() <= n // 2
    emp = np.bincount(np.abs(ox) + np.abs(oy), minlength=n) / 400_000
    assert np.abs(emp - exact).max() < 0.004
    # and uniform within a distance shell: 4 nodes at distance 1
    shell = (np.abs(ox) + np.abs(oy)) == 1
    share = np.mean(ox[shell] == 1)
    assert abs(share - 0.25) < 0.01


# ------------------------------------------------------------ analysis ----
def test_summarise_routes():
    routes = [navigators.Route([0, 1, 2], True, 2, []), navigators.Route([0, 1], False, 100, [])]
    s = analysis.summarise(routes, np.array([2, 3]))
    assert s["success_rate"] == 0.5 and s["median_clicks"] == 2 and s["mean_stretch"] == 1.0
