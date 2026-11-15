"""Step 1 - download Wikispeedia and compute everything that is expensive once:
text embeddings, node2vec embeddings, category distances, all-pairs click
distances and the 2-D map. Results are cached in ``cache/``.

    python scripts/01_prepare.py
"""
import time

import numpy as np

from wikinav import data, embeddings, graph


def main():
    data.download()
    ws = data.load()
    print(f"{ws.n} articles, {ws.n_edges} links, {len(ws.finished)} finished games, "
          f"{len(ws.abandoned)} abandoned games (skipped: {ws.skipped})")

    t = time.time()
    dist = graph.all_pairs_distances(ws)
    snap = graph.snap_distance_matrix(ws)
    print(f"all-pairs BFS done in {time.time() - t:.1f}s; "
          f"identical to the matrix shipped with the dataset: {bool(np.array_equal(dist, snap))}")

    t = time.time()
    cat = embeddings.category_distance_matrix(ws)
    print(f"category distances done in {time.time() - t:.1f}s (max {cat.max()})")

    t = time.time()
    text = embeddings.text_embeddings(ws)
    print(f"text embeddings {text.shape} done in {time.time() - t:.1f}s")

    t = time.time()
    n2v = embeddings.node2vec_embeddings(ws)
    print(f"node2vec embeddings {n2v.shape} done in {time.time() - t:.1f}s "
          f"({int((np.abs(n2v).sum(axis=1) == 0).sum())} articles without a vector)")

    t = time.time()
    xy = embeddings.project_2d(text)
    print(f"2-D map {xy.shape} done in {time.time() - t:.1f}s")


if __name__ == "__main__":
    main()
