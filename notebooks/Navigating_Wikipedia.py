# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Navigating Wikipedia
#
# **AIM608 Networks and Semantics I, mini project 1**
#
# | Member | Roll no. |
# |---|---|
# | Kalpit | BT2024093 |
# | Lakshya Jain | BT2024044 |
# | Pushkar Yadav | BT2024153 |
# | Dilksh | BT2024253 |
#
# **The question.** In the game *Wikispeedia* a player starts on one Wikipedia article and must reach another
# by clicking links only. The player cannot see the whole network, only the links on the page in front of them.
# Yet people usually arrive in a handful of clicks. How well can a program do under the same rule, which notion of
# "closeness to the target" works best, and do extra long-range links help in the way Kleinberg's small-world
# model predicts?
#
# **This notebook holds the code behind every number and figure in our presentation.** The reusable code lives in
# `src/wikinav/` (navigators, embeddings, graph algorithms, experiments, plots) and is unit-tested in `tests/`.
# The interactive demo is `demo/index.html`.
#
# **Contents**
# 1. Data
# 2. Warm-up: Kleinberg's lattice
# 3. Three notions of closeness
# 4. The navigators, on two example pairs
# 5. Measure 1: path length against the shortest path and against people
# 6. Measure 2: the long-range overlay
# 7. Measure 3: hubs
# 8. Measure 4: topic drift
# 9. Measure 5: surprising links
# 10. Measure 6: topical diameter
# 11. Completed and abandoned games
# 12. What is our own, limitations, tools and references

# %%
import json
import time
import warnings

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Markdown, display
from scipy.stats import spearmanr

from wikinav import analysis, embeddings, graph, lattice, navigators, plots
from wikinav.data import CACHE, RESULTS

warnings.filterwarnings("ignore")
pd.set_option("display.width", 200, "display.max_columns", 30, "display.float_format", "{:.3f}".format)
RESULTS.mkdir(exist_ok=True)
SUMMARY = {"headline": [], "figures": []}       # collected for the demo's "Findings" tab


def md(text):
    display(Markdown(text))


def figure(file, title, caption):
    SUMMARY["figures"].append({"file": f"{file}.png", "title": title, "caption": caption})


# %% [markdown]
# ## 1. Data
#
# Wikispeedia from SNAP: a 2007 school-edition snapshot of Wikipedia with the article text, the hyperlinks, a
# category for each article and every game people played.
#
# * each article is a node, each hyperlink a directed edge;
# * a human game is a sequence of pages; `<` in the raw file is a click on the browser's *back* button.
#   We keep two versions of each game: `pages` (every page shown, so back clicks cost a click) and `path`
#   (the same walk with the dead-end detours cut out);
# * **completed and abandoned games are kept apart everywhere below.**

# %%
ctx = analysis.build_context()          # loads the data and the cached embeddings (scripts/01_prepare.py)
ws = ctx.ws
reach = (ctx.dist > 0).mean()
fin_clicks = np.array([g.clicks for g in ws.finished])
aba_clicks = np.array([g.clicks for g in ws.abandoned])
data_stats = {
    "articles": ws.n, "links (distinct, without self-links)": ws.n_edges,
    "completed games": len(ws.finished), "abandoned games": len(ws.abandoned),
    "games dropped while parsing": sum(ws.skipped.values()),
    "share of ordered pairs connected by a path": round(float(reach), 4),
    "mean shortest path over connected pairs (clicks)": round(float(ctx.dist[ctx.dist > 0].mean()), 3),
    "longest shortest path (clicks)": int(ctx.dist.max()),
    "median out-degree": float(np.median(ctx.out_degree)),
    "articles with no out-link": int((ctx.out_degree == 0).sum()),
    "articles with no in-link": int((ctx.in_degree == 0).sum()),
    "median clicks, completed games": float(np.median(fin_clicks)),
    "mean clicks, completed games": round(float(fin_clicks.mean()), 2),
    "median clicks before quitting, abandoned games": float(np.median(aba_clicks)),
}
display(pd.Series(data_stats, name="value").to_frame())

# %% [markdown]
# The file `links.tsv` has 119,882 rows; 110 of them link an article to itself, which leaves the 119,772 links
# above. Our all-pairs breadth-first search reproduces the distance matrix shipped with the dataset exactly
# (checked in `scripts/01_prepare.py`). 40 games are dropped: 11 completed games whose click string cannot be
# replayed and 29 abandoned games whose target is not one of the 4,604 articles.
#
# The network is a small world: any article that can be reached at all is about three clicks away on average.
# That is the yardstick for everything that follows. The hard part is not that short paths exist. It is
# *finding* one while seeing only one page at a time.

# %% [markdown]
# ## 2. Warm-up: Kleinberg's lattice
#
# Kleinberg (2000): put nodes on an n × n grid, link each to its four neighbours, and give each node **one**
# long-range link to a node at grid distance d chosen with probability ∝ d^-α. Route greedily: always step to the
# contact closest to the target. Short paths exist for every α ≤ 2, but greedy routing can *find* them quickly only
# at α = 2, where delivery takes O(log² n) steps. For any other α it takes at least n^β steps, with
# β = (2 − α)/3 below 2 and β = (α − 2)/(α − 1) above 2.
#
# Two implementation choices let us go far beyond a toy lattice (`src/wikinav/lattice.py`):
# the grid is a torus, so one distribution of offsets serves every node; and because greedy routing never revisits
# a node we draw a node's long-range link only when the message arrives there. Nothing is stored, so the largest
# lattice below has 30,001² ≈ 900 million nodes.

# %%
kl_path = CACHE / "kleinberg.json"
if kl_path.exists():
    kl_rows = json.loads(kl_path.read_text())
else:
    t0 = time.time()
    kl_rows = lattice.sweep(sizes=(101, 301, 1001, 3001, 10001, 30001),
                            alphas=np.round(np.arange(0, 4.01, 0.25), 2), n_routes=1000, seed=0)
    kl_path.write_text(json.dumps(kl_rows))
    print(f"simulated in {time.time() - t0:.0f}s")
kl = pd.DataFrame(kl_rows)
kl_exp = lattice.fitted_exponents(kl_rows, min_n=1001)
plots.kleinberg(kl_rows, kl_exp, save="01_kleinberg")
plt.show()

best = kl.loc[kl.groupby("n").mean_steps.idxmin(), ["n", "alpha", "mean_steps"]].set_index("n")
best.columns = ["best alpha", "mean steps at best alpha"]
best["mean steps at alpha = 2"] = kl[kl.alpha == 2].set_index("n").mean_steps
best["mean steps at alpha = 0"] = kl[kl.alpha == 0].set_index("n").mean_steps
best["mean steps at alpha = 4"] = kl[kl.alpha == 4].set_index("n").mean_steps
display(best)
display(pd.DataFrame(kl_exp).set_index("alpha").T)

# %%
big = best.index.max()
md(f"""
**What we see.**

* Delivery time is U-shaped in α for every lattice size, and the valley deepens as the lattice grows. On the
  largest lattice (n = {big:,}) greedy routing needs **{best.loc[big, 'mean steps at alpha = 2']:.0f} steps at α = 2**,
  against {best.loc[big, 'mean steps at alpha = 0']:.0f} with uniformly random long links (α = 0) and
  {best.loc[big, 'mean steps at alpha = 4']:,.0f} when the long links are too short (α = 4).
* The best α is **below 2 on every finite lattice** and creeps upwards as n grows
  ({', '.join(f'{a:.2f}' for a in best['best alpha'])} for n = {', '.join(f'{n:,}' for n in best.index)}).
  α = 2 is the optimum in the limit, not at any size we can simulate: at α slightly below 2 the long links are
  longer, which pays off while log n is still small.
* The right-hand panel shows the measured growth exponents β (steps ∝ n^β, fitted for n ≥ 1,001) against Kleinberg's
  lower bound. The measured values lie on or above the bound everywhere, as a lower bound requires. They meet it at
  α = 0 ({kl_exp[0]['fitted_exponent']:.2f} against 2/3), fall to their minimum at α = 2
  ({min(e['fitted_exponent'] for e in kl_exp):.2f}; a log² n curve looks like a small power over this range of n) and rise
  to almost 1 for α ≥ 3, where the long links are so short that routing is a walk along the grid. This V shape with
  its tip at α = 2 is the result we reproduce.
""")
figure("01_kleinberg", "Warm-up: Kleinberg's lattice",
       "Greedy routing with one long-range link per node, P ∝ d^-α. Delivery is fastest near α = 2, and the best α "
       "moves towards 2 as the lattice grows. Right: measured growth exponents against Kleinberg's bound.")

# %% [markdown]
# ## 3. Three notions of closeness
#
# Greedy routing needs to know which visible link is "closest to the target". We built three measures.
#
# | name | what it is | what it knows |
# |---|---|---|
# | **text** | cosine similarity of `sentence-transformers` embeddings (`all-MiniLM-L6-v2`) of the article text: the mean of the first three 1,000-character chunks, each prefixed with the title | the content of the two articles, nothing about the links |
# | **links** | cosine similarity of `node2vec` embeddings (64 dimensions) trained on the link graph alone | the whole link structure, nothing about content |
# | **category** | number of steps between the two articles' categories in the category tree (smallest over their categories) | the editors' hand-made taxonomy |
#
# A quick check that each measure is sensible: the five nearest articles to a few probes.

# %%
probes = ["Cricket", "Photosynthesis", "Black hole", "Mahatma Gandhi"]
rows = []
for name in probes:
    i = ws.id(name)
    for label, clo in (("text", ctx.sim_text), ("links", ctx.sim_link), ("category", ctx.clo_cat)):
        col = clo[i].astype(float).copy()
        col[i] = -np.inf
        top = np.argsort(-col, kind="stable")[:5]
        rows.append({"article": name, "closeness": label, "five nearest": ", ".join(ws.names[j] for j in top)})
with pd.option_context("display.max_colwidth", None):
    display(pd.DataFrame(rows).set_index(["article", "closeness"]))

iu = np.triu_indices(ws.n, 1)
sample = np.random.default_rng(0).choice(len(iu[0]), 300_000, replace=False)
a, b = iu[0][sample], iu[1][sample]
agree = pd.DataFrame({"text": ctx.sim_text[a, b], "links": ctx.sim_link[a, b], "category": ctx.clo_cat[a, b]}).corr("spearman")
print("Spearman correlation between the three measures over 300,000 random pairs:")
display(agree)

# %% [markdown]
# Text and link similarity return related articles. Category distance is coarse: it only takes the values 0 to 6, so
# many articles tie (for a tie the navigator picks at random). The three measures agree only moderately, so they
# carry different information. That is the reason to try an ensemble later.

# %% [markdown]
# ## 4. The navigators, on two example pairs
#
# All navigators obey one rule: **standing on an article, they see only that article's links.**
# (`src/wikinav/navigators.py`)
#
# * **Greedy** (text / links / category / ensemble): click the unvisited link closest to the target. If the target
#   itself is among the links, click it. If every link has been visited, click *back* (that costs a click, as it does
#   for a person).
# * **Greedy: text + hubs** (our own): greedy on text, plus a bonus for well-connected articles,
#   `β · γ^step · log(1 + out-degree) / log(1 + largest out-degree)`, so the bonus lies between 0 and β and is on the
#   same scale as a cosine similarity. With γ < 1 the bonus fades with every click, which copies what people do
#   (section 8): first get out to a hub, then home in. With γ = 1 it never fades. We let a development set of pairs
#   choose β and γ (next cell).
# * **Random walk**: a random link at every step. The baseline.
# * **Overlay** (section 6): greedy on text over the organic links plus a few extra long-range links per article.
# * **Shortest path**: breadth-first search over the whole graph. Not a navigator, the reference.
#
# Every navigator gets a budget of 100 clicks. A route that has not arrived by then counts as a failure.

# %%
hub_grid = analysis.tune_hub_bonus(ctx)          # development pairs: seed 123, never used for evaluation
display(hub_grid.head(6)[["beta", "decay", "success_rate", "mean_clicks", "mean_stretch", "mean_clicks_all"]])
base_row = hub_grid[hub_grid.beta == 0].iloc[0]
HUB = (float(hub_grid.beta[0]), float(hub_grid.decay[0]))
(RESULTS / "hub_params.json").write_text(json.dumps({"beta": HUB[0], "decay": HUB[1]}))
hub_grid.to_csv(RESULTS / "hub_tuning.csv", index=False)
print(f"chosen: beta = {HUB[0]}, decay = {HUB[1]}: {hub_grid.mean_clicks_all[0]:.2f} clicks (failures counted as 100); "
      f"plain greedy-text on the same pairs: {base_row.mean_clicks_all:.2f}")
fading = hub_grid[hub_grid.decay < 1].iloc[0]
md(f"""
**The hub bonus helps, and it should {'not fade' if HUB[1] == 1 else 'fade'}.** On the 2,000 development pairs the best setting is
β = {HUB[0]}, γ = {HUB[1]} ({hub_grid.mean_clicks_all[0]:.2f} clicks, counting a failure as 100), against {base_row.mean_clicks_all:.2f}
without a bonus. The best *fading* bonus (β = {fading.beta}, γ = {fading.decay}) gives {fading.mean_clicks_all:.2f}.
{'So a well-connected article is worth preferring at every step, not only at the start: more links on a page means a better chance that one of them leads to the target. People stop preferring hubs after the first click or two (section 8); the navigator does better by keeping the preference.' if HUB[1] == 1 else 'So the human strategy of visiting a hub first and then homing in carries over to the navigator.'}
""")

# %%
suite = analysis.navigator_suite(ctx, HUB)


def show_pair(a, b):
    s, t = ws.id(a), ws.id(b)
    rng = np.random.default_rng(0)
    rows = [{"approach": "Shortest path", "clicks": int(ctx.dist[s, t]),
             "path": " → ".join(ws.names[i] for i in graph.random_shortest_path(ws.out_adj, ctx.dist, s, t, rng))}]
    for name, nav in suite.items():
        r = nav(s, t, rng)
        shown = r.pages if len(r.pages) <= 12 else r.pages[:6] + [-1] + r.pages[-3:]
        rows.append({"approach": name, "clicks": r.clicks if r.success else f"failed ({r.clicks})",
                     "path": " → ".join("…" if i < 0 else ws.names[i] for i in shown)})
    done = [g for g in ws.finished if g.source == s and g.target == t]
    quit_ = [g for g in ws.abandoned if g.source == s and g.target == t]
    for g in sorted(done, key=lambda g: g.clicks)[:3]:
        rows.append({"approach": "A person (completed)", "clicks": g.clicks,
                     "path": " → ".join(ws.names[i] for i in g.pages)})
    md(f"**{a} → {b}** &nbsp; ({len(done)} completed and {len(quit_)} abandoned human games on this pair)")
    with pd.option_context("display.max_colwidth", None):
        display(pd.DataFrame(rows).set_index("approach"))


show_pair("Mahatma Gandhi", "Photosynthesis")
show_pair("Cricket", "Black hole")
show_pair("Brain", "Telephone")

# %% [markdown]
# The first two pairs are the examples in the project brief; nobody played them in the dataset, which is why the demo
# also offers pairs that people did play, such as *Brain → Telephone*.

# %% [markdown]
# ## 5. Measure 1: path length
#
# ### 5a. Against the shortest path, on random pairs

# %%
t0 = time.time()
pairs_rand, routes_rand, table_rand = analysis.compare_on_random_pairs(ctx, n_pairs=3000, seed=0, hub_params=HUB)
rw_long = analysis.random_walk_hitting(ctx)
print(f"{time.time() - t0:.0f}s")
cols = ["success_rate", "median_clicks", "mean_clicks", "p90_clicks", "mean_stretch", "optimal_share", "mean_back_clicks"]
display(table_rand[cols])
slow = [(r, t) for r, (_, t) in zip(routes_rand["Greedy: text"], pairs_rand) if r.success and r.clicks > 10]
orbit = float(np.mean([ctx.dist[p, t] <= 2 for r, t in slow for p in r.pages[:-1]]))
table_rand.to_csv(RESULTS / "path_length_random_pairs.csv")
plots.navigator_bars(table_rand, "3,000 random pairs: how often and how fast each approach reaches the target",
                     save="02_navigators_random_pairs")
plt.show()
print("random walk with a budget of 20,000 clicks:", rw_long)

# %%
T = table_rand
md(f"""
**What we see (random pairs).**

* **A random walk is hopeless**: it reaches the target within 100 clicks for only
  {T.loc['Random walk', 'success_rate'] * 100:.1f}% of pairs. Even with a budget of 20,000 clicks it arrives for
  {rw_long['success_rate'] * 100:.0f}% of pairs, after a median of {rw_long['median_clicks_successful']:,.0f} clicks.
  Short paths exist, but they have to be found.
* **Greedy routing on text similarity finds them**: {T.loc['Greedy: text', 'success_rate'] * 100:.1f}% of pairs, in
  {T.loc['Greedy: text', 'mean_clicks']:.2f} clicks on average against a shortest path of
  {T.loc['Shortest path (needs the whole graph)', 'mean_clicks']:.2f}. It needs
  {(T.loc['Greedy: text', 'mean_stretch'] - 1) * 100:.0f}% more clicks than the optimum, and
  {T.loc['Greedy: text', 'optimal_share'] * 100:.0f}% of its routes *are* shortest paths.
* **Link similarity (node2vec)** averages {T.loc['Greedy: links (node2vec)', 'mean_clicks']:.2f} clicks with
  {T.loc['Greedy: links (node2vec)', 'success_rate'] * 100:.1f}% success. It was trained on the whole link graph, so it
  has seen global structure that a player never sees. Read it as an upper reference, not as a fair competitor.
* **Category distance** is the weakest greedy signal ({T.loc['Greedy: category', 'mean_clicks']:.2f} clicks,
  {T.loc['Greedy: category', 'success_rate'] * 100:.1f}% success): fifteen top-level subjects are too coarse to steer by.
* **The ensemble** of the three reaches {T.loc['Greedy: ensemble', 'success_rate'] * 100:.1f}% in
  {T.loc['Greedy: ensemble', 'mean_clicks']:.2f} clicks, and **text + hubs**, which uses no link-graph training at all,
  {T.loc['Greedy: text + hubs', 'success_rate'] * 100:.1f}% in {T.loc['Greedy: text + hubs', 'mean_clicks']:.2f} clicks.
* **A long tail of slow routes, and the hard part is getting near.** The median greedy-text route takes
  {T.loc['Greedy: text', 'median_clicks']:.0f} clicks but the mean is {T.loc['Greedy: text', 'mean_clicks']:.2f}, and one route in ten needs
  more than {T.loc['Greedy: text', 'p90_clicks']:.0f}. On the routes that take more than 10 clicks, only {orbit * 100:.0f}% of the pages visited
  are within two clicks of the target. The navigator is not circling the target. It is wandering among articles that
  look related but are no nearer in clicks. Section 9 shows why: beyond two clicks, text similarity carries almost no
  information about click distance.
""")
figure("02_navigators_random_pairs", "Path length on 3,000 random pairs",
       "Share of pairs solved within 100 clicks, and mean clicks of the successful routes. The dashed line is the "
       "shortest path, which needs the whole graph.")

# %% [markdown]
# ### 5b. Against people, on the pairs people played
#
# We run every navigator on every (start, target) pair for which at least one human game was completed, and compare
# with the people who played that pair. For people we use the **median clicks per pair over completed games**
# (back clicks included). Abandoned games are analysed separately in section 11.

# %%
t0 = time.time()
hp, routes_h, table_h = analysis.compare_with_humans(ctx, hub_params=HUB)
print(f"{len(hp):,} distinct pairs with a completed human game; {time.time() - t0:.0f}s")
display(table_h[cols])
table_h.to_csv(RESULTS / "path_length_human_pairs.csv")
plots.navigator_bars(table_h, f"{len(hp):,} pairs that people completed: navigators against people",
                     save="03_navigators_vs_humans")
plt.show()

series = {"Shortest path": hp.shortest.to_numpy(float),
          "Humans (median per pair, completed games)": hp.human_median_clicks.to_numpy(),
          "Greedy: text": hp["Greedy: text"].to_numpy(), "Greedy: links (node2vec)": hp["Greedy: links (node2vec)"].to_numpy(),
          "Greedy: text + hubs": hp["Greedy: text + hubs"].to_numpy(), "Random walk": hp["Random walk"].to_numpy()}
plots.click_cdf(series, "Pairs solved within a given number of clicks (pairs people completed)", save="04_click_cdf")
plt.show()

both = hp.dropna(subset=["Greedy: text"])
machine_wins = float((both["Greedy: text"] < both.human_median_clicks).mean())
ties = float((both["Greedy: text"] == both.human_median_clicks).mean())
popular = hp[hp.n_finished >= 5].dropna(subset=["Greedy: text"])
rho = spearmanr(popular.human_median_clicks, popular["Greedy: text"]).statistic
rho_sp = spearmanr(popular.human_median_clicks, popular.shortest).statistic

# %%
H = table_h
hrow = H.loc["Humans (completed games, median per pair)"]
md(f"""
**What we see (against people).**

* On the pairs people completed, people need **{hrow.mean_clicks:.2f} clicks** on average (median {hrow.median_clicks:g});
  the shortest path is {H.loc['Shortest path (needs the whole graph)', 'mean_clicks']:.2f}. So people use about
  {(hrow.mean_stretch - 1) * 100:.0f}% more clicks than necessary.
* **Greedy on text needs {H.loc['Greedy: text', 'mean_clicks']:.2f} clicks** and reaches the target for
  {H.loc['Greedy: text', 'success_rate'] * 100:.1f}% of these pairs. It beats the median person on {machine_wins * 100:.0f}% of
  pairs, ties on {ties * 100:.0f}% and loses on {(1 - machine_wins - ties) * 100:.0f}%. So greedy-text is roughly level with a typical
  player on a typical pair, and worse on average because of its long tail of slow routes.
* Adding the hub bonus closes most of the gap ({H.loc['Greedy: text + hubs', 'mean_clicks']:.2f} clicks). The node2vec navigator
  ({H.loc['Greedy: links (node2vec)', 'mean_clicks']:.2f}) is the only one that beats people on average, and it has seen the whole graph.
* For {hrow.optimal_share * 100:.0f}% of pairs the best human game was a shortest path (most pairs were played only once or twice);
  for greedy-text the share is {H.loc['Greedy: text', 'optimal_share'] * 100:.0f}%.
* **Are the same pairs hard for people and for the machine?** Over the {len(popular):,} pairs with at least five completed
  games, the rank correlation between the human median and the greedy-text clicks is ρ = {rho:.2f}. That is as strong as
  the correlation between the human median and the true shortest path (ρ = {rho_sp:.2f}): how long the navigator takes
  predicts how long people take about as well as the real distance does.

**Caution.** This is not a like-for-like contest. A player reads the article and uses knowledge of the world; our
text navigator reads a 384-number summary of each linked article, which it could not obtain in a real browser without
opening that link. The node2vec navigator has in effect seen the map. And the human numbers come from completed games
only: people who gave up are not in them (section 11).
""")
figure("03_navigators_vs_humans", "Navigators against people",
       "On every pair that at least one person completed. Human bars use the median clicks per pair over completed "
       "games; abandoned games are analysed separately.")
figure("04_click_cdf", "How quickly pairs get solved",
       "Cumulative share of the human-played pairs solved within a given number of clicks.")

# %% [markdown]
# ## 6. Measure 2: the long-range overlay
#
# We give every article k extra out-links to distant topics and route greedily (on text similarity) over organic and
# overlay links together. Overlay links are **not part of Wikipedia**, so every result is reported with and without
# them. Two definitions of "distance" for the rule P ∝ d^-α:
#
# * **semantic rank**: d = the rank of the other article when all articles are sorted by text similarity to this
#   one. Articles are not spread evenly in meaning-space, and for unevenly spread points the right generalisation of
#   Kleinberg's rule is by rank (Liben-Nowell et al., 2005), with predicted optimum α = 1;
# * **click distance**: d = the shortest-path length in the organic network.
#
# α = 0 is the uniformly random overlay in both cases.

# %%
ov_path = RESULTS / "overlay_sweep.csv"
if ov_path.exists():
    ov = pd.read_csv(ov_path)
else:
    t0 = time.time()
    ov = analysis.overlay_sweep(ctx)
    ov.to_csv(ov_path, index=False)
    print(f"{time.time() - t0:.0f}s")
plots.overlay(ov, "mean_clicks", "mean clicks, successful routes",
              "Wikipedia + overlay: path length (1,500 random pairs, 3 overlays per point)", save="05_overlay_clicks")
plt.show()
plots.overlay(ov, "success_rate", "share of pairs reached within 100 clicks",
              "Wikipedia + overlay: success rate", save="06_overlay_success")
plt.show()
ov_mean = ov[ov["mode"] != "none"].groupby(["mode", "k", "alpha"])[
    ["success_rate", "mean_clicks", "mean_clicks_all", "routes_using_overlay", "overlay_hop_share", "overlay_hop_position"]].mean()
ov_base = ov[ov["mode"] == "none"].iloc[0]
print(f"no overlay: success {ov_base.success_rate:.4f}, mean clicks {ov_base.mean_clicks:.3f}")
display(ov_mean.loc["rank"].unstack("k")[["mean_clicks", "success_rate"]])
display(ov_mean.loc["hops"].unstack("k")[["mean_clicks", "success_rate"]])

# %%
best_ov = ov_mean.mean_clicks.idxmin()
best_row = ov_mean.loc[best_ov]
rk, hp_ = ov_mean.loc["rank"], ov_mean.loc["hops"]
a_hi = float(ov.alpha.max())
md(f"""
**What we see (overlay on top of Wikipedia).** Without an overlay greedy-text needs **{ov_base.mean_clicks:.2f} clicks**
({ov_base.success_rate * 100:.1f}% success) on these pairs.

* **A uniformly random overlay (α = 0) does not shorten routes.** Even with k = 8 extra links per article the successful
  routes take {rk.loc[(8, 0.0), 'mean_clicks']:.2f} clicks. Greedy does use the random links (on {rk.loc[(8, 0.0), 'routes_using_overlay'] * 100:.0f}% of routes), and they
  rescue a few routes that failed without them (success {ov_base.success_rate * 100:.1f}% → {rk.loc[(8, 0.0), 'success_rate'] * 100:.1f}%), but they do not make
  routes shorter.
* **An overlay by click distance does little**, at any α: between {hp_.mean_clicks.min():.2f} and {hp_.mean_clicks.max():.2f} clicks
  over all settings. Only k = 8 with a large α moves visibly below the baseline, and by about half a click.
* **An overlay by semantic rank helps, and helps more the larger α is.** With k = 8 the path length falls from
  {rk.loc[(8, 0.0), 'mean_clicks']:.2f} clicks at α = 0 to {rk.loc[(8, 1.0), 'mean_clicks']:.2f} at α = 1 and {rk.loc[(8, a_hi), 'mean_clicks']:.2f} at α = {a_hi:g},
  and the success rate rises from {rk.loc[(8, 0.0), 'success_rate'] * 100:.1f}% to {rk.loc[(8, a_hi), 'success_rate'] * 100:.1f}%. With a single extra link per article
  the best gain is {ov_base.mean_clicks - rk.xs(1, level='k').mean_clicks.min():.2f} clicks.
* **So there is no interior optimum in α, and the reason is instructive.** A large α in rank mode means "link each article
  to its nearest neighbours in meaning that it does not already link to". Those are not long-range links at all. What
  a meaning-guided navigator lacks on Wikipedia is not long-range links (Wikipedia has plenty: section 9) but *complete
  short-range ones*: two articles on nearly the same subject often do not link to each other, and then similarity
  leads the navigator to the right neighbourhood without a way to step across it.
* **Where on the route is the overlay used?** Random overlay links are used early (mean position
  {rk.loc[(8, 0.0), 'overlay_hop_position']:.2f}, where 0 is the first click and 1 the last): a jump towards the target's region, with organic
  links finishing the route, as in the brief's figure. The short-range links of large α are used in the second half
  ({rk.loc[(8, a_hi), 'overlay_hop_position']:.2f}): they finish the route.

Kleinberg's model has two ingredients: a complete set of local links, and long-range links with the right
distribution. On Wikipedia the long-range ingredient is already there and the local one is incomplete, so adding
long-range links cannot show his effect. Next we build the network where it can.
""")
figure("05_overlay_clicks", "Overlay on top of Wikipedia: path length",
       "Greedy-text routing with k extra links per article, P ∝ d^-α, against the organic network alone (dashed). "
       "Left: distance = semantic rank. Right: distance = clicks. Random long-range links (α = 0) do not help; "
       "links to near neighbours in meaning (large α, left) do.")
figure("06_overlay_success", "Overlay on top of Wikipedia: success rate", "Same experiment, share of pairs reached within 100 clicks.")

# %% [markdown]
# ### 6b. Our own control: Kleinberg's model rebuilt in meaning-space
#
# To test the prediction where it applies, we throw away Wikipedia's links and build the semantic analogue of the
# lattice. Every article is linked (both ways) to its m nearest neighbours in text-embedding space: a complete set
# of purely *local* links. Then every article gets **one** long-range link with P ∝ rank^-α. Greedy routing uses
# text similarity, with a budget of 300 clicks; a failure counts as 300. We repeat this for m = 2, 4 and 6, with
# 8 random overlays per setting and 2,000 random pairs.

# %%
sl_path = RESULTS / "semantic_lattice.csv"
if sl_path.exists():
    sl = pd.read_csv(sl_path)
else:
    t0 = time.time()
    parts = []
    for m in (2, 4, 6):
        part = analysis.semantic_lattice_sweep(ctx, m=m)
        part.insert(0, "m", m)
        parts.append(part)
    sl = pd.concat(parts, ignore_index=True)
    sl.to_csv(sl_path, index=False)
    print(f"{time.time() - t0:.0f}s")
plots.semantic_lattice(sl, save="07_semantic_lattice")
plt.show()
sl_one = sl[sl.k == 1]
sl_mean = sl_one.groupby(["m", "alpha"]).mean_clicks_all.agg(["mean", "sem"])
sl_base = sl[sl.k == 0].set_index("m")
sl_table = sl_mean["mean"].unstack("m")
sl_table.loc["local links only"] = sl_base.mean_clicks_all
display(sl_table)
display(sl_one.groupby(["m", "alpha"]).success_rate.mean().unstack("m"))

# %%
sl_best = {int(m): float(sl_mean.loc[m, "mean"].idxmin()) for m in sorted(sl_one.m.unique())}
a_best = sl_best[2]
a_max = float(sl_one.alpha.max())
m2 = sl_mean.loc[2]
sl_ok = sl_one.groupby(["m", "alpha"]).mean_clicks.mean()        # successful routes only
ok2 = sl_ok.loc[2]
a_best_ok = float(ok2.idxmin())
md(f"""
**What we see (semantic lattice). An interior optimum near α = 1, as the rank-based theory predicts.**

* With local links only, greedy routing crawls from neighbour to neighbour: {sl_base.loc[2, 'mean_clicks_all']:.0f} clicks on average for
  m = 2, {sl_base.loc[4, 'mean_clicks_all']:.0f} for m = 4 and {sl_base.loc[6, 'mean_clicks_all']:.0f} for m = 6.
* One long-range link per article cuts that sharply, and **how the link is chosen matters**. For m = 2 delivery takes
  {m2.loc[0.0, 'mean']:.0f} ± {m2.loc[0.0, 'sem']:.0f} clicks with uniformly random links (α = 0), **{m2.loc[a_best, 'mean']:.0f} ± {m2.loc[a_best, 'sem']:.0f} at α = {a_best:g}**,
  and {m2.loc[a_max, 'mean']:.0f} ± {m2.loc[a_max, 'sem']:.0f} at α = {a_max:g}, where the "long-range" link is just another near neighbour
  (mean ± standard error over 8 overlays).
* The best α is {', '.join(f'{a:g} for m = {m}' for m, a in sl_best.items())}. Liben-Nowell et al. predict α = 1 for rank-based
  links, the counterpart of Kleinberg's α = 2 on the plane.
* The fewer local links there are, the deeper the valley: with m = 6 the local links already do much of the work and the
  choice of α matters less.
* **The optimum is not an artefact of counting failures as 300.** With local links only and m = 2, just
  {sl_base.loc[2, 'success_rate'] * 100:.0f}% of pairs are reached at all, because the 2-nearest-neighbour graph falls apart into pieces.
  Counting successful routes only, m = 2 needs {ok2.loc[0.0]:.0f} clicks at α = 0, **{ok2.loc[a_best_ok]:.0f} at α = {a_best_ok:g}** and
  {ok2.loc[a_max]:.0f} at α = {a_max:g}: the same interior optimum.

Together with section 6a this is our main finding about the overlay: **Kleinberg's effect is real in meaning-space, but
it only shows once the local links are complete. Wikipedia's are not, which is why near links, not far ones, help there.**
""")
figure("07_semantic_lattice", "Our control: Kleinberg's model rebuilt in meaning-space",
       "Local links = the m nearest semantic neighbours; one long-range link per article with P ∝ rank^-α. "
       "Delivery is fastest near α = 1, the value the rank-based theory predicts: neither uniformly random links "
       "nor purely local ones.")

# %% [markdown]
# ## 7. Measure 3: hubs
#
# Which articles do people route through? For each article we count the completed games that pass through it (end
# points excluded) and compare with:
#
# * **betweenness centrality** over all ordered pairs (our own level-by-level implementation of Brandes'
#   algorithm, checked against `networkx` in the tests);
# * **expected traffic**, our own null model: betweenness restricted to *the games people actually played*.
#   People did not play uniformly random pairs, so plain betweenness is not a fair yardstick. Expected traffic is
#   what each article would receive if every one of those games had followed a random shortest path.

# %%
t0 = time.time()
hub_df = analysis.hub_analysis(ctx)
hub_corr = analysis.hub_correlations(hub_df)
print(f"{time.time() - t0:.0f}s")
hub_df.to_csv(RESULTS / "hubs.csv", index=False)
top = pd.DataFrame({
    "people route through": hub_df.nlargest(15, "human_traffic").article.to_numpy(),
    "% of games": (hub_df.nlargest(15, "human_traffic").human_share * 100).round(1).to_numpy(),
    "highest betweenness": hub_df.nlargest(15, "betweenness").article.to_numpy(),
    "highest expected traffic": hub_df.nlargest(15, "expected_traffic").article.to_numpy(),
    "% expected": (hub_df.nlargest(15, "expected_traffic").expected_share * 100).round(1).to_numpy(),
}, index=range(1, 16))
display(top)
print("Spearman correlation of human traffic with:", {k: round(v, 3) for k, v in hub_corr.items()})
busy = hub_df[hub_df.expected_share > 0.004]
over = busy.nlargest(10, "over_use")[["article", "human_share", "expected_share", "over_use", "out_degree"]]
under = busy.nsmallest(10, "over_use")[["article", "human_share", "expected_share", "over_use", "out_degree"]]
print("\nUsed far MORE by people than shortest paths would:")
display(over.reset_index(drop=True))
print("Used far LESS by people than shortest paths would:")
display(under.reset_index(drop=True))
plots.hubs(hub_df, save="08_hubs")
plt.show()

# %%
h1 = hub_df.nlargest(1, "human_traffic").iloc[0]
conc_h = hub_df.nlargest(20, "human_traffic").human_traffic.sum() / hub_df.human_traffic.sum()
conc_e = hub_df.nlargest(20, "expected_traffic").expected_traffic.sum() / hub_df.expected_traffic.sum()
md(f"""
**What we see (hubs).**

* People route through a small set of very general articles. **{h1.article}** alone lies on {h1.human_share * 100:.1f}% of all
  completed games; shortest paths for the same games would use it for {h1.expected_share * 100:.1f}%.
* Human traffic follows betweenness (Spearman ρ = {hub_corr['betweenness']:.2f}) and follows our game-specific expected
  traffic a little better (ρ = {hub_corr['expected_traffic']:.2f}). {hub_corr['top20_overlap_with_betweenness']} of the 20 busiest human hubs
  are among the 20 articles of highest betweenness; {hub_corr['top20_overlap_with_expected']} are among the 20 of highest expected traffic.
  PageRank and in-degree predict human traffic about as well (ρ = {hub_corr['pagerank']:.2f} and {hub_corr['in_degree']:.2f}); out-degree
  much less (ρ = {hub_corr['out_degree']:.2f}). People go where many links lead, not where many links start.
* **People's traffic is not more concentrated than shortest-path traffic.** The 20 busiest articles carry {conc_h * 100:.0f}% of all
  human pass-throughs, and the 20 busiest under the null model carry {conc_e * 100:.0f}% of the expected ones. Human paths are
  longer, so nearly every hub gets more visits in absolute terms, but the shape is the same.
* **What differs is which hubs.** People over-use broad *concepts* that organise their knowledge (first table: Animal,
  North America, Plant, Agriculture, Chemistry). They under-use articles that shortest paths exploit because of their
  very long link lists but whose topic does not suggest the target (second table: Argentina, the century pages, a list
  of countries). People navigate by meaning, shortest paths by link count.
""")
figure("08_hubs", "Hubs: where people go against where shortest paths go",
       "One dot per article. Above the dashed line, people use the article more than random shortest paths for the same "
       "games would; below, less.")

# %% [markdown]
# ## 8. Measure 4: topic drift
#
# Along each path we measure, at every click, the text similarity to the start and to the target, and how general
# the article is (its number of links). We use detour-free human paths from completed games, and compare with the
# greedy-text routes and with random shortest paths for the same pairs.

# %%
human_paths = [g.path for g in ws.finished]
prof_h = analysis.drift_profile(ctx, human_paths)
rng = np.random.default_rng(0)
pairs_h = hp[["source", "target"]].to_numpy()
sp_paths = [graph.random_shortest_path(ws.out_adj, ctx.dist, int(s), int(t), rng) for s, t in pairs_h]
greedy_paths = [r.path for r in routes_h["Greedy: text"] if r.success]
hub_paths = [r.path for r in routes_h["Greedy: text + hubs"] if r.success]
profiles = {"Humans (completed games)": prof_h, "Greedy: text": analysis.drift_profile(ctx, greedy_paths),
            "Greedy: text + hubs": analysis.drift_profile(ctx, hub_paths),
            "Shortest path": analysis.drift_profile(ctx, sp_paths)}
plots.drift_by_length(prof_h, save="09_drift_humans")
plt.show()
plots.drift(profiles, 5, save="10_drift_compare")
plt.show()
drift_sum = pd.DataFrame({"Humans": analysis.drift_summary(ctx, human_paths),
                          "Greedy: text": analysis.drift_summary(ctx, greedy_paths),
                          "Greedy: text + hubs": analysis.drift_summary(ctx, hub_paths),
                          "Shortest path": analysis.drift_summary(ctx, sp_paths)})
display(drift_sum)
drift_sum.to_csv(RESULTS / "drift_summary.csv")
display(prof_h[prof_h.length == 5].set_index("step")[["n_paths", "sim_to_start", "sim_to_target", "clicks_to_target", "out_degree"]])

# %%
p5 = prof_h[prof_h.length == 5].set_index("step")
g5 = profiles["Greedy: text"]
g5 = g5[g5.length == 5].set_index("step")
md(f"""
**What we see (topic drift). Yes: people go out to a general article, then in.**

* **Out.** The first click takes people to a much better connected article: on 5-click human paths the median number of links
  jumps from {p5.out_degree[0]:.0f} at the start to {p5.out_degree[1]:.0f} after one click, then falls steadily
  ({', '.join(f'{v:.0f}' for v in p5.out_degree[2:5])}). The same shape appears at every path length (first figure).
* **In.** Similarity to the target barely moves at first ({p5.sim_to_target[0]:.2f} at the start, {p5.sim_to_target[1]:.2f} after
  the first click) and climbs fastest over the last two clicks ({p5.sim_to_target[3]:.2f}, {p5.sim_to_target[4]:.2f}, then 1 at the target).
  Similarity to the start collapses at the first click ({p5.sim_to_start[1]:.2f}): one click is enough to leave the starting topic.
  In {drift_sum.loc['share_first_click_moves_away_from_target', 'Humans'] * 100:.0f}% of human paths the first click moves *away* from the target in meaning
  (random shortest paths: {drift_sum.loc['share_first_click_moves_away_from_target', 'Shortest path'] * 100:.0f}%; greedy-text: {drift_sum.loc['share_first_click_moves_away_from_target', 'Greedy: text'] * 100:.0f}%):
  people are willing to give up closeness to gain connectivity, as an optimal route often must.
* **The greedy navigator does not do this by itself.** On 5-click greedy-text routes the similarity to the target is already
  {g5.sim_to_target[1]:.2f} after one click (people: {p5.sim_to_target[1]:.2f}). It homes in at once and never deliberately visits a hub.
  That observation is what led us to add a hub bonus to the navigator (section 4).
""")
figure("09_drift_humans", "Topic drift in human paths",
       "Completed human games, by path length. People first click to a well-connected general article, then close in on the target.")
figure("10_drift_compare", "Topic drift: people, navigators and shortest paths",
       "Paths of exactly five clicks. Greedy-text homes in immediately; people and shortest paths pass through a hub first.")

# %% [markdown]
# ## 9. Measure 5: surprising links
#
# Pairs of articles that are far apart in meaning (low text similarity) yet only one or two clicks apart, and the
# reverse.

# %%
direct, two, rev, by_dist = analysis.surprising_links(ctx, top=15)
plots.similarity_by_distance(by_dist, save="11_similarity_by_distance")
plt.show()
display(by_dist.set_index("clicks"))
with pd.option_context("display.max_colwidth", None):
    md("**Direct links between the least similar articles** (one click apart)")
    display(direct)
    md("**Least similar pairs that are two clicks apart**, with the articles that bridge them")
    display(two)
    md("**The reverse: very similar articles that are at least five clicks apart, or not connected at all**")
    display(rev)
direct.to_csv(RESULTS / "surprising_direct_links.csv", index=False)
two.to_csv(RESULTS / "surprising_two_click_pairs.csv", index=False)
rev.to_csv(RESULTS / "similar_but_far.csv", index=False)

# %%
bd = by_dist.set_index("clicks")
md(f"""
**What we see (surprising links).**

* Linked articles are clearly more similar than others (mean similarity {bd.mean_similarity[1]:.2f} at one click against
  {bd.mean_similarity[3]:.2f} at three), but beyond two clicks similarity says almost nothing about click distance. This is why
  greedy routing works well *near* the target and why the first clicks are the hard ones.
* The least similar linked pairs are **incidental mentions**: a biography or an article about a band or an aircraft
  names a country or a city in passing and links it. These links are the network's organic long-range links. They are what
  makes it a small world, and a meaning-based navigator systematically under-uses them, because a link that leads
  far away in meaning never looks like progress.
* The two-click table shows the bridges: very general articles connect topics that have nothing to do with each other.
* The reverse table shows the cost of the snapshot being a *condensed* Wikipedia: near-duplicate topics that do not link
  to each other at all, usually because one of them has no in-links.
""")
figure("11_similarity_by_distance", "Meaning against click distance",
       "Text similarity of article pairs by their shortest-path length. Similarity separates one click from the rest "
       "and little else.")

# %% [markdown]
# ## 10. Measure 6: topical diameter
#
# Group the articles by top-level category. For every ordered pair of categories (A, B), the topical diameter is the
# largest number of clicks needed to get from an article in A to an article in B, over the pairs that are connected
# at all. An article listed under several categories counts in each.

# %%
cat_names, diam, mean_d, unreach, witness, sizes = analysis.topical_diameter(ctx)
plots.heatmap(cat_names, diam, "Topical diameter: the most clicks needed from one category to another", save="12_topical_diameter",
              cbar_label="clicks")
plt.show()
plots.heatmap(cat_names, mean_d, "Mean clicks from one category to another", fmt="{:.2f}", save="13_topical_mean_distance",
              cbar_label="clicks")
plt.show()
i, j = np.unravel_index(np.argmax(diam), diam.shape)
off = ~np.eye(len(cat_names), dtype=bool)
mi, mj = np.unravel_index(np.argmax(np.where(off, mean_d, -1)), mean_d.shape)
ni, nj = np.unravel_index(np.argmin(np.where(off, mean_d, 99)), mean_d.shape)
diam_table = pd.DataFrame({"articles": pd.Series(sizes), "diameter out (max over targets)": diam.max(axis=1),
                           "diameter in (max over sources)": diam.max(axis=0),
                           "mean clicks out": mean_d.mean(axis=1), "mean clicks in": mean_d.mean(axis=0),
                           "share of pairs with no path (in)": unreach.mean(axis=0)})
display(diam_table)
pd.DataFrame(diam, index=cat_names, columns=cat_names).to_csv(RESULTS / "topical_diameter.csv")
pd.DataFrame(mean_d, index=cat_names, columns=cat_names).to_csv(RESULTS / "topical_mean_distance.csv")
print(f"largest topical diameter: {diam[i, j]} clicks, from {cat_names[i]} to {cat_names[j]}: "
      f"{witness[(cat_names[i], cat_names[j])][0]} -> {witness[(cat_names[i], cat_names[j])][1]}")

# %%
hard_in = diam_table["mean clicks in"].idxmax()
easy_in = diam_table["mean clicks in"].idxmin()
md(f"""
**What we see (topical diameter).**

* The largest topical diameter is **{diam[i, j]} clicks**, from *{cat_names[i]}* to *{cat_names[j]}*
  (for example {witness[(cat_names[i], cat_names[j])][0]} → {witness[(cat_names[i], cat_names[j])][1]}). The smallest is {diam.min()}.
  The diameter is set by a few poorly linked articles, so it is large even *within* a category.
* The **mean** distance is the more telling number. The farthest ordered pair of different categories is
  *{cat_names[mi]}* → *{cat_names[mj]}* ({mean_d[mi, mj]:.2f} clicks on average), the nearest *{cat_names[ni]}* → *{cat_names[nj]}*
  ({mean_d[ni, nj]:.2f}).
* **The matrix is asymmetric: what matters is where you are going.** Columns differ more than rows. Articles in
  *{easy_in}* are the easiest to reach ({diam_table.loc[easy_in, 'mean clicks in']:.2f} clicks on average from anywhere), those in
  *{hard_in}* the hardest ({diam_table.loc[hard_in, 'mean clicks in']:.2f}). Everything links *to* countries and places; few articles link to a
  specific piece of software, technology or science.
""")
figure("12_topical_diameter", "Topical diameter",
       "The most clicks needed to get from an article in the row category to one in the column category, over connected pairs.")
figure("13_topical_mean_distance", "Mean clicks between categories",
       "Columns differ more than rows: how hard a pair is depends mostly on the category of the target.")

# %% [markdown]
# ## 11. Completed and abandoned games
#
# The brief asks us to treat the two separately. A game is *abandoned* when the player started a new game
# (`restart`) or made no click for 30 minutes (`timeout`).

# %%
games = analysis.games_table(ctx)
games = games[games.shortest > 0]
grp = games.groupby("quit_type").agg(
    games=("clicks", "size"), median_clicks=("clicks", "median"), mean_clicks=("clicks", "mean"),
    mean_shortest_path=("shortest", "mean"), median_target_in_degree=("target_in_degree", "median"),
    mean_similarity_start_target=("sim_source_target", "mean"), mean_back_clicks=("back_clicks", "mean"),
    no_click_at_all=("clicks", lambda c: float((c == 0).mean())),
    mean_clicks_left_at_end=("clicks_left_at_end", lambda c: float(c[c >= 0].mean())))
display(grp.T)
# The navigator runs on the pair of EVERY game, completed or abandoned, so that both lines below cover the same games.
# (Using only the pairs that someone completed would leave out the hardest pairs and flatter the navigator.)
played = [(g.source, g.target) for g in ws.finished + ws.abandoned if ctx.dist[g.source, g.target] > 0]
played_uniq = sorted(set(played))
route_of = dict(zip(played_uniq, analysis.run(suite["Greedy: text"], played_uniq, seed=0)))
print(f"{len(played_uniq):,} distinct pairs played, {len(played_uniq) - len(hp):,} of them never completed by anyone")
comp = analysis.completion_by_difficulty(ctx, games, {"Greedy: text": [route_of[p] for p in played]}, np.array(played))
display(comp)
plots.completion(comp, ["Greedy: text"], save="14_completion")
plt.show()
games["in_degree_band"] = pd.qcut(games.target_in_degree, 5, duplicates="drop")
by_in = games.groupby("in_degree_band", observed=True).agg(games=("finished", "size"), completed=("finished", "mean"))
display(by_in)
aba = games[~games.finished]
moved = aba[aba.clicks > 0]
closer = float((moved.clicks_left_at_end[moved.clicks_left_at_end >= 0] < moved.shortest[moved.clicks_left_at_end >= 0]).mean())
one_away = float((moved.clicks_left_at_end == 1).mean())

# %%
overall = float(games.finished.mean())
md(f"""
**What we see (abandoned games).**

* {overall * 100:.0f}% of games were completed. Completion falls steeply with the difficulty of the assigned pair: from
  {comp.human_completion.iloc[0] * 100:.0f}% when the target is {comp.index[0]} click away to
  {comp[comp.games >= 30].human_completion.iloc[-1] * 100:.0f}% at {comp[comp.games >= 30].index[-1]} clicks. Run on the very same games (the pair of every
  game, completed or abandoned), the greedy navigator delivers at least {comp[comp.games >= 30]['Greedy: text'].min() * 100:.0f}% at every difficulty. It does not get bored.
* **The target decides.** Abandoned games have targets with a median of {grp.loc['restart', 'median_target_in_degree']:.0f} (restart)
  and {grp.loc['timeout', 'median_target_in_degree']:.0f} (timeout) incoming links, against {grp.loc['finished', 'median_target_in_degree']:.0f} for completed
  games. In the bottom fifth of targets by in-degree only {by_in.completed.iloc[0] * 100:.0f}% of games are completed; in the top fifth
  {by_in.completed.iloc[-1] * 100:.0f}%. This matches section 10: a target with few ways in is hard to reach.
* **Quitting is not always failing.** {grp.loc['restart', 'no_click_at_all'] * 100:.0f}% of restarted games and
  {grp.loc['timeout', 'no_click_at_all'] * 100:.0f}% of timed-out games end without a single click: the player did not like the pair, or left.
  Among those who did click, {closer * 100:.0f}% had got closer to the target than where they started, and {one_away * 100:.0f}% stopped exactly one
  click away from it.
* This is why completed-game statistics flatter people: the human numbers in section 5 leave out everyone who gave up
  on the hard pairs.
""")
figure("14_completion", "Completed against abandoned games",
       "Share of human games completed, by the shortest-path length of the assigned pair, next to the share of the same "
       "games (completed or abandoned) whose pair the greedy-text navigator solves within 100 clicks.")

# %% [markdown]
# ## 12. Summary
#
# ### The map of meaning
# The demo draws every route on this map: a t-SNE projection of the text embeddings, coloured by top-level category.

# %%
xy = embeddings.project_2d(ctx.emb_text)
s, t = ws.id("Brain"), ws.id("Telephone")
example_paths = {"shortest path": graph.random_shortest_path(ws.out_adj, ctx.dist, s, t, np.random.default_rng(1)),
                 "a person": min((g for g in ws.finished if g.source == s and g.target == t and g.clicks >= 5),
                                 key=lambda g: g.clicks).path,
                 "greedy: text": suite["Greedy: text"](s, t, np.random.default_rng(0)).pages}
plots.semantic_map(xy, ws.top_category, example_paths, ws.names, save="15_semantic_map")
plt.show()
figure("15_semantic_map", "The map of meaning",
       "All 4,604 articles placed by the meaning of their text, with three routes from Brain to Telephone.")

# %%
SUMMARY["headline"] = [
    {"value": f"{ws.n:,}", "label": f"articles, {ws.n_edges:,} links, {len(ws.finished):,} completed and {len(ws.abandoned):,} abandoned human games"},
    {"value": f"{ctx.dist[ctx.dist > 0].mean():.2f}", "label": "clicks between two connected articles on average: a small world"},
    {"value": f"{table_rand.loc['Random walk', 'success_rate'] * 100:.1f}%", "label": "of random pairs reached by a random walk within 100 clicks"},
    {"value": f"{table_rand.loc['Greedy: text', 'success_rate'] * 100:.1f}%", "label": f"reached by greedy routing on text similarity, in {table_rand.loc['Greedy: text', 'mean_clicks']:.2f} clicks on average"},
    {"value": f"{hrow.mean_clicks:.2f} vs {table_h.loc['Greedy: text', 'mean_clicks']:.2f}", "label": "mean clicks of people (completed games) against greedy-text, on the pairs people played"},
    {"value": f"α = {min(sl_best.values()):g} to {max(sl_best.values()):g}", "label": "best long-range exponent in our semantic lattice: an interior optimum around the α = 1 that the rank-based theory predicts"},
    {"value": f"{h1.human_share * 100:.0f}%", "label": f"of completed human games pass through {h1.article}, the busiest hub"},
    {"value": f"{overall * 100:.0f}%", "label": "of human games were completed; the rest were abandoned and are analysed separately"},
]
SUMMARY["numbers"] = {
    "data": data_stats, "random_walk_long_budget": rw_long, "hub_params": {"beta": HUB[0], "decay": HUB[1]},
    "hub_correlations": hub_corr, "machine_beats_median_human_share": machine_wins, "difficulty_rank_correlation": float(rho),
    "overlay_no_overlay_mean_clicks": float(ov_base.mean_clicks), "overlay_best": {"mode": best_ov[0], "k": int(best_ov[1]), "alpha": float(best_ov[2]),
                                                                              "mean_clicks": float(best_row.mean_clicks)},
    "semantic_lattice_best_alpha_by_m": sl_best, "human_completion_rate": overall,
    "kleinberg_best_alpha_by_n": {int(n): float(a) for n, a in best["best alpha"].items()},
}
(RESULTS / "summary.json").write_text(json.dumps(SUMMARY, indent=1, ensure_ascii=False), encoding="utf-8")
display(pd.DataFrame(SUMMARY["headline"]))

# %% [markdown]
# ### What is our own
#
# 1. **Kleinberg's experiment rebuilt in meaning-space** (section 6b): nearest-neighbour links plus one rank-based
#    long-range link. It shows the interior optimum near α = 1 that an overlay on top of Wikipedia cannot show, and
#    explains *why* it cannot: Wikipedia already has long-range links (the incidental mentions of section 9) but its
#    local links in meaning-space are incomplete, so near links help there and far ones do not (section 6a).
# 2. **Expected traffic** (section 7): a null model for hubs that respects which games were actually played, in place
#    of plain betweenness.
# 3. **The text + hubs navigator** (sections 4, 5, 8): a navigator designed from the measured human strategy, and
#    the finding about whether its preference for hubs should fade.
# 4. **A lattice simulator that stores nothing** (section 2), which reaches 9 × 10⁸ nodes and lets us show the
#    finite-size drift of the best α towards 2.
# 5. **Are the same pairs hard for people and machines?** (sections 5b, 11).
#
# ### Limitations
#
# * The navigators and the players do not have the same information (see the caution in section 5b). The text
#   navigator is closest in spirit to a well-read player; the node2vec navigator has seen the whole graph.
# * Human statistics come from completed games; abandonment is concentrated on hard pairs (section 11).
# * Text embeddings use the first 3,000 characters of each article. The 2007 school snapshot is a condensed
#   Wikipedia, so some link structure of the full encyclopaedia is missing.
# * Overlay results on Wikipedia average three random overlays per setting on 1,500 pairs; differences of a few
#   tenths of a click are within noise. Category ties are broken at random.
# * The hub-bonus parameters were tuned on a separate set of 2,000 random pairs (seed 123), drawn independently of
#   the evaluation pairs.
#
# ### Tools we used (declaration)
#
# * **GenAI:** Claude (Anthropic), through Claude Code, was used to write and refactor code, to build the browser
#   demo and to draft the documentation and slides. The experimental design, the choice of what to measure and the
#   interpretation of the results were reviewed and are owned by the group.
# * **Libraries:** numpy, scipy, pandas, networkx, matplotlib, scikit-learn (t-SNE, PCA), sentence-transformers
#   (model `all-MiniLM-L6-v2`), node2vec, gensim, PyTorch, pytest, jupytext, nbconvert.
# * **Dataset:** Wikispeedia, Stanford SNAP, https://snap.stanford.edu/data/wikispeedia.html
#
# ### References
#
# * R. West, J. Pineau, D. Precup. *Wikispeedia: an online game for inferring semantic distances between concepts.* IJCAI 2009.
# * R. West, J. Leskovec. *Human wayfinding in information networks.* WWW 2012.
# * J. Kleinberg. *The small-world phenomenon: an algorithmic perspective.* STOC 2000.
# * D. Easley, J. Kleinberg. *Networks, Crowds, and Markets*, ch. 20. Cambridge University Press, 2010.
# * D. Liben-Nowell, J. Novak, R. Kumar, P. Raghavan, A. Tomkins. *Geographic routing in social networks.* PNAS 2005.
# * A. Grover, J. Leskovec. *node2vec: scalable feature learning for networks.* KDD 2016.
# * N. Reimers, I. Gurevych. *Sentence-BERT: sentence embeddings using siamese BERT-networks.* EMNLP 2019.
# * U. Brandes. *A faster algorithm for betweenness centrality.* Journal of Mathematical Sociology, 2001.
# * L. van der Maaten, G. Hinton. *Visualizing data using t-SNE.* JMLR 2008.
