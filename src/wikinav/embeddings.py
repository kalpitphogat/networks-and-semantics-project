"""Three notions of closeness between articles.

text      cosine similarity of sentence-transformers embeddings of the article text
link      cosine similarity of node2vec embeddings learned from the link graph alone
category  number of steps between the articles' categories in the category tree

Each is exposed as an N x N "closeness" matrix where larger = closer, so the
navigators can treat them interchangeably.
"""
from __future__ import annotations

import numpy as np

from .data import CACHE, Wikispeedia

TEXT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHUNK_CHARS = 1000
N_CHUNKS = 3


def _normalise(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def text_embeddings(ws: Wikispeedia, use_cache: bool = True) -> np.ndarray:
    """Unit vectors (N x 384). Each article = mean of the embeddings of its first
    three 1000-character chunks, each prefixed with the title."""
    path = CACHE / "emb_text.npy"
    if use_cache and path.exists():
        return np.load(path)
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(TEXT_MODEL, device="cpu")
    chunks, owner = [], []
    for i in range(ws.n):
        body = ws.text(i)
        pieces = [body[k * CHUNK_CHARS:(k + 1) * CHUNK_CHARS] for k in range(N_CHUNKS)]
        pieces = [p for p in pieces if len(p) > 50] or [body]
        for p in pieces:
            chunks.append(f"{ws.names[i]}. {p}")
            owner.append(i)
    vecs = model.encode(chunks, batch_size=64, show_progress_bar=True, normalize_embeddings=True)
    owner = np.array(owner)
    emb = np.zeros((ws.n, vecs.shape[1]), dtype=np.float32)
    np.add.at(emb, owner, vecs)
    emb = _normalise(emb).astype(np.float32)
    CACHE.mkdir(exist_ok=True)
    np.save(path, emb)
    return emb


def node2vec_embeddings(ws: Wikispeedia, dim: int = 64, walk_length: int = 40, num_walks: int = 10,
                        p: float = 1.0, q: float = 1.0, seed: int = 0, use_cache: bool = True) -> np.ndarray:
    """Unit vectors (N x dim) from the ``node2vec`` library (Grover & Leskovec 2016).

    Walks follow the directed links. Articles with no out-links still appear as
    walk destinations, so every article that is linked from somewhere gets a vector.
    """
    path = CACHE / "emb_node2vec.npy"
    if use_cache and path.exists():
        return np.load(path)
    import networkx as nx
    from node2vec import Node2Vec

    g = nx.DiGraph()
    g.add_nodes_from(range(ws.n))
    for u, nbrs in enumerate(ws.out_adj):
        g.add_edges_from((u, int(v)) for v in nbrs)
    n2v = Node2Vec(g, dimensions=dim, walk_length=walk_length, num_walks=num_walks, p=p, q=q,
                   workers=1, seed=seed, quiet=True)
    model = n2v.fit(window=5, min_count=0, sg=1, epochs=5, seed=seed, workers=1)
    emb = np.zeros((ws.n, dim), dtype=np.float32)
    for i in range(ws.n):
        key = str(i)
        if key in model.wv:
            emb[i] = model.wv[key]
    norms = np.linalg.norm(emb, axis=1, keepdims=True)
    emb = (emb / np.where(norms == 0, 1.0, norms)).astype(np.float32)
    CACHE.mkdir(exist_ok=True)
    np.save(path, emb)
    return emb


def cosine_matrix(emb: np.ndarray) -> np.ndarray:
    return (emb @ emb.T).astype(np.float32)


def category_tree_distance(a: tuple[str, ...], b: tuple[str, ...]) -> int:
    """Steps between two categories in the category tree (via their deepest
    common ancestor; the root 'subject' is the common ancestor of everything)."""
    common = 0
    for x, y in zip(a, b):
        if x != y:
            break
        common += 1
    return len(a) + len(b) - 2 * common


def category_distance_matrix(ws: Wikispeedia, use_cache: bool = True) -> np.ndarray:
    """dist[u, v] = smallest tree distance over the categories of u and of v.
    Articles without a category sit at the root."""
    path = CACHE / "dist_category.npy"
    if use_cache and path.exists():
        return np.load(path)
    cats = sorted({c for cl in ws.categories for c in cl} | {()})
    cid = {c: i for i, c in enumerate(cats)}
    m = len(cats)
    cd = np.zeros((m, m), dtype=np.int16)
    for i, a in enumerate(cats):
        for j, b in enumerate(cats):
            cd[i, j] = category_tree_distance(a, b)
    out = np.full((ws.n, ws.n), 127, dtype=np.int16)
    art_cats = [[cid[c] for c in cl] or [cid[()]] for cl in ws.categories]
    max_k = max(len(c) for c in art_cats)
    # pad each article's category list by repeating its first category
    padded = np.array([c + [c[0]] * (max_k - len(c)) for c in art_cats])
    for i in range(max_k):
        for j in range(max_k):
            np.minimum(out, cd[padded[:, i]][:, padded[:, j]], out=out)
    out = out.astype(np.int8)
    CACHE.mkdir(exist_ok=True)
    np.save(path, out)
    return out


def project_2d(emb: np.ndarray, seed: int = 0, use_cache: bool = True) -> np.ndarray:
    """t-SNE map of the text embeddings, scaled to [0, 1]^2 (for the demo and figures)."""
    path = CACHE / "xy.npy"
    if use_cache and path.exists():
        return np.load(path)
    from sklearn.decomposition import PCA
    from sklearn.manifold import TSNE

    reduced = PCA(n_components=50, random_state=seed).fit_transform(emb)
    xy = TSNE(n_components=2, perplexity=30, init="pca", random_state=seed, metric="cosine").fit_transform(reduced)
    xy = (xy - xy.min(axis=0)) / (xy.max(axis=0) - xy.min(axis=0))
    xy = xy.astype(np.float32)
    np.save(path, xy)
    return xy
