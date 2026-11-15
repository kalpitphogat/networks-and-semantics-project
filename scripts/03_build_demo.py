"""Step 3 - export everything the browser demo needs into ``demo/data/wiki.js``.

The demo is a static page: it loads the link graph, the (8-bit quantised)
embeddings and all human games, and runs the navigators live in JavaScript.
A handful of routes computed here in Python are exported too, so the page can
check that its JavaScript navigators agree with the Python ones (open
``demo/index.html#selftest``).

    python scripts/03_build_demo.py
"""
import base64
import json
import shutil

import numpy as np

from wikinav import analysis, embeddings, navigators
from wikinav.data import FIGURES, RESULTS, ROOT

DEMO = ROOT / "demo"


def b64(arr: np.ndarray) -> str:
    return base64.b64encode(np.ascontiguousarray(arr).tobytes()).decode("ascii")


def quantise(emb: np.ndarray) -> np.ndarray:
    return np.round(emb / np.abs(emb).max() * 127).astype(np.int8)


def games_blob(games):
    off = np.zeros(len(games) + 1, dtype=np.uint32)
    off[1:] = np.cumsum([len(g.pages) for g in games])
    pages = np.concatenate([np.array(g.pages, dtype=np.uint16) for g in games])
    return {"off": b64(off), "pages": b64(pages)}


def main():
    ctx = analysis.build_context()
    ws = ctx.ws
    xy = embeddings.project_2d(ctx.emb_text)

    top_names = sorted(set(ws.top_category))
    cat_paths = sorted({c for cl in ws.categories for c in cl})
    cat_id = {c: i for i, c in enumerate(cat_paths)}

    adj_off = np.zeros(ws.n + 1, dtype=np.uint32)
    adj_off[1:] = np.cumsum([len(a) for a in ws.out_adj])
    q_text, q_link = quantise(ctx.emb_text), quantise(ctx.emb_link)

    hub_params = json.loads((RESULTS / "hub_params.json").read_text()) if (RESULTS / "hub_params.json").exists() \
        else {"beta": 0.2, "decay": 0.5}

    # routes for the in-browser self-test, computed on the SAME quantised vectors
    def unit(q):
        f = q.astype(np.float64)
        norm = np.linalg.norm(f, axis=1, keepdims=True)
        return f / np.where(norm == 0, 1, norm)

    sim_q = unit(q_text) @ unit(q_text).T
    link_q = unit(q_link) @ unit(q_link).T
    hub = navigators.make_hub_bonus(ctx.out_degree, hub_params["beta"], hub_params["decay"])
    tests = []
    for s, t in analysis.random_pairs(ctx, 40, seed=99):
        s, t = int(s), int(t)
        rng = np.random.default_rng(0)
        tests.append({"s": s, "t": t, "shortest": int(ctx.dist[s, t]),
                      "text": navigators.greedy(ws.out_adj, sim_q, s, t, rng=rng).pages,
                      "link": navigators.greedy(ws.out_adj, link_q, s, t, rng=rng).pages,
                      "hub": navigators.greedy(ws.out_adj, sim_q, s, t, rng=rng, hub_bonus=hub).pages})

    wiki = {
        "n": ws.n,
        "names": ws.names,
        "topNames": top_names,
        "topCat": b64(np.array([top_names.index(c) for c in ws.top_category], dtype=np.uint8)),
        "catPaths": [list(c) for c in cat_paths],
        "artCats": [[cat_id[c] for c in cl] for cl in ws.categories],
        "xy": b64(np.round(xy * 65535).astype(np.uint16)),
        "adjOff": b64(adj_off),
        "adjTgt": b64(np.concatenate(ws.out_adj).astype(np.uint16)),
        "textDim": int(q_text.shape[1]), "text": b64(q_text),
        "linkDim": int(q_link.shape[1]), "link": b64(q_link),
        "fusion": {"text": [float(ctx.sim_text.mean()), float(ctx.sim_text.std())],
                   "link": [float(ctx.sim_link.mean()), float(ctx.sim_link.std())],
                   "cat": [float(ctx.clo_cat.mean()), float(ctx.clo_cat.std())]},
        "hub": hub_params,
        "fin": games_blob(ws.finished),
        "aba": {**games_blob(ws.abandoned),
                "target": b64(np.array([g.target for g in ws.abandoned], dtype=np.uint16)),
                "type": b64(np.array([g.quit_type == "restart" for g in ws.abandoned], dtype=np.uint8))},
        "examples": [[ws.id(a), ws.id(b)] for a, b in
                     [("Mahatma Gandhi", "Photosynthesis"), ("Cricket", "Black hole"), ("Brain", "Telephone"),
                      ("Theatre", "Zebra"), ("Asteroid", "Viking"), ("Pyramid", "Bean")]],
        "selftest": tests,
    }
    (DEMO / "data").mkdir(parents=True, exist_ok=True)
    out = DEMO / "data" / "wiki.js"
    out.write_text("window.WIKI = " + json.dumps(wiki, ensure_ascii=False, separators=(",", ":")) + ";\n",
                   encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")

    # findings for the "Findings" tab: the figures and the headline numbers
    if FIGURES.exists():
        dest = DEMO / "figures"
        dest.mkdir(exist_ok=True)
        for png in FIGURES.glob("*.png"):
            shutil.copy(png, dest / png.name)
    summary = RESULTS / "summary.json"
    if summary.exists():
        (DEMO / "data" / "findings.js").write_text(
            "window.FINDINGS = " + summary.read_text(encoding="utf-8") + ";\n", encoding="utf-8")
        print("wrote findings.js")


if __name__ == "__main__":
    main()
