"""Load the Wikispeedia dataset (SNAP) into plain numpy / python structures.

Dataset: https://snap.stanford.edu/data/wikispeedia.html
  West, Pineau, Precup (IJCAI 2009); West & Leskovec (WWW 2012).

Everything downstream works with integer article ids 0..N-1 (the order of
``articles.tsv``).
"""
from __future__ import annotations

import tarfile
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import unquote

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
CACHE = ROOT / "cache"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"

SNAP = "https://snap.stanford.edu/data/wikispeedia/"
ARCHIVES = ["wikispeedia_paths-and-graph.tar.gz", "wikispeedia_articles_plaintext.tar.gz"]
GRAPH_DIR = DATA / "wikispeedia_paths-and-graph"
TEXT_DIR = DATA / "plaintext_articles"


def download(force: bool = False) -> None:
    """Download and unpack the two SNAP archives into ``data/`` (about 45 MB).
    Does nothing if the unpacked data is already there (even without the archives)."""
    if not force and GRAPH_DIR.exists() and TEXT_DIR.exists():
        print("data ready in", DATA)
        return
    DATA.mkdir(exist_ok=True)
    for name in ARCHIVES:
        dest = DATA / name
        if force or not dest.exists():
            print(f"downloading {name} ...")
            urllib.request.urlretrieve(SNAP + name, dest)
    if force or not GRAPH_DIR.exists() or not TEXT_DIR.exists():
        for name in ARCHIVES:
            with tarfile.open(DATA / name) as tar:
                tar.extractall(DATA, filter="data")
    print("data ready in", DATA)


def _rows(path: Path):
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line and not line.startswith("#"):
                yield line.split("\t")


@dataclass
class Game:
    """One human game. ``pages`` is every page shown, in order (a back click
    re-shows the previous page). ``path`` is the same walk with the backtracked
    detours removed. ``clicks`` counts every click including back clicks."""

    source: int
    target: int
    pages: list[int]
    path: list[int]
    clicks: int
    duration: int
    finished: bool
    rating: int | None = None      # finished games only, 1 (easy) .. 5 (brutal)
    quit_type: str | None = None   # abandoned games only: "timeout" | "restart"


@dataclass
class Wikispeedia:
    raw_names: list[str]                 # URL-encoded, as in the files
    names: list[str]                     # human readable
    index: dict[str, int]                # raw name -> id
    out_adj: list[np.ndarray]            # out-links of each article
    in_adj: list[np.ndarray]
    categories: list[list[tuple[str, ...]]]  # each article: list of category paths
    top_category: list[str]              # first-listed top-level category
    finished: list[Game] = field(default_factory=list)
    abandoned: list[Game] = field(default_factory=list)
    skipped: dict[str, int] = field(default_factory=dict)

    @property
    def n(self) -> int:
        return len(self.names)

    @property
    def n_edges(self) -> int:
        return int(sum(len(a) for a in self.out_adj))

    def id(self, name: str) -> int:
        """Look up an article by raw or readable name (case-insensitive)."""
        if name in self.index:
            return self.index[name]
        key = name.strip().replace(" ", "_").lower()
        for i, (raw, nice) in enumerate(zip(self.raw_names, self.names)):
            if raw.lower() == key or nice.lower() == name.strip().lower():
                return i
        raise KeyError(name)

    def text(self, i: int) -> str:
        """Plain text of article ``i`` with the boilerplate header removed."""
        raw = (TEXT_DIR / f"{self.raw_names[i]}.txt").read_text(encoding="utf-8", errors="ignore")
        lines = [ln.strip() for ln in raw.splitlines()]
        body = [ln for ln in lines
                if ln and ln != "#copyright" and not ln.startswith("2007 Schools Wikipedia Selection")]
        return " ".join(body)


def _resolve(tokens: list[str], index: dict[str, int]) -> tuple[list[int], list[int]] | None:
    """Turn a click string into (pages shown, detour-free path). '<' = back."""
    pages: list[int] = []
    stack: list[int] = []
    for tok in tokens:
        if tok == "<":
            if len(stack) < 2:
                return None
            stack.pop()
            pages.append(stack[-1])
        else:
            if tok not in index:
                return None
            node = index[tok]
            stack.append(node)
            pages.append(node)
    return pages, stack


def load() -> Wikispeedia:
    if not GRAPH_DIR.exists() or not TEXT_DIR.exists():
        download()
    raw_names = [r[0] for r in _rows(GRAPH_DIR / "articles.tsv")]
    index = {name: i for i, name in enumerate(raw_names)}
    names = [unquote(name).replace("_", " ") for name in raw_names]
    n = len(raw_names)

    out_sets: list[set[int]] = [set() for _ in range(n)]
    for src, dst in _rows(GRAPH_DIR / "links.tsv"):
        if src != dst:
            out_sets[index[src]].add(index[dst])
    out_adj = [np.array(sorted(s), dtype=np.int32) for s in out_sets]
    in_lists: list[list[int]] = [[] for _ in range(n)]
    for u, nbrs in enumerate(out_adj):
        for v in nbrs:
            in_lists[int(v)].append(u)
    in_adj = [np.array(lst, dtype=np.int32) for lst in in_lists]

    categories: list[list[tuple[str, ...]]] = [[] for _ in range(n)]
    for name, cat in _rows(GRAPH_DIR / "categories.tsv"):
        categories[index[name]].append(tuple(cat.split(".")[1:]))  # drop leading "subject"
    top_category = [cats[0][0].replace("_", " ") if cats else "Uncategorised" for cats in categories]

    ws = Wikispeedia(raw_names, names, index, out_adj, in_adj, categories, top_category)
    skipped = {"finished_bad": 0, "abandoned_bad": 0, "abandoned_unknown_target": 0}

    for _ip, _ts, dur, path, rating in _rows(GRAPH_DIR / "paths_finished.tsv"):
        res = _resolve(path.split(";"), index)
        if res is None or len(res[0]) < 2:
            skipped["finished_bad"] += 1
            continue
        pages, stack = res
        ws.finished.append(Game(pages[0], pages[-1], pages, stack, len(pages) - 1, int(dur), True,
                                rating=None if rating == "NULL" else int(rating)))

    for _ip, _ts, dur, path, target, qtype in _rows(GRAPH_DIR / "paths_unfinished.tsv"):
        if target not in index:
            skipped["abandoned_unknown_target"] += 1
            continue
        res = _resolve(path.split(";"), index)
        if res is None:
            skipped["abandoned_bad"] += 1
            continue
        pages, stack = res
        ws.abandoned.append(Game(pages[0], index[target], pages, stack, len(pages) - 1, int(dur), False,
                                 quit_type=qtype))
    ws.skipped = skipped
    return ws


if __name__ == "__main__":
    download()
    ws = load()
    print(f"{ws.n} articles, {ws.n_edges} links, {len(ws.finished)} finished games, "
          f"{len(ws.abandoned)} abandoned games, skipped={ws.skipped}")
