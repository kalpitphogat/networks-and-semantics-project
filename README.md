# Navigating Wikipedia

**AIM608 Networks and Semantics I, mini project 1.**
Group: Kalpit (BT2024093), Lakshya Jain (BT2024044), Pushkar Yadav (BT2024153), Dilksh (BT2024253).

In the game [Wikispeedia](https://dlab.epfl.ch/wikispeedia/play/) a player starts on one Wikipedia article and must
reach another by clicking links only. We built navigators that play under the same rule (standing on an article,
they see only that article's links), compared them with the shortest path and with 76,000 human games, and tested
whether extra long-range links help in the way Kleinberg's small-world model predicts.

![Map of meaning with three routes](results/figures/15_semantic_map.png)

## What is in this repository

| Path | What it is |
|---|---|
| `notebooks/Navigating_Wikipedia.ipynb` | **The report.** Executed notebook with the code behind every number and figure. |
| `notebooks/Navigating_Wikipedia.py` | The same notebook as a plain Python file (jupytext), easier to read and diff. |
| `demo/index.html` | **The interactive demo.** Open it in a browser; no server or install needed. |
| `src/wikinav/` | The library: data loading, embeddings, navigators, graph algorithms, experiments, plots. |
| `scripts/` | The pipeline (prepare, run notebook, build demo) and the slide builder. |
| `tests/` | 17 unit tests for the code every reported number depends on. |
| `results/` | Tables (CSV), headline numbers (`summary.json`) and figures (`figures/`). |
| `docs/slides.html` | **The slides** to present from: 20 slides (five for the first speaker, four for each of the others), the live demo built in (key D), speaker notes (key N). Open in a browser. |
| `docs/slides.pptx` | The same slides for PowerPoint or Google Slides, with speaker notes. |
| `docs/presentation_guide.md` | Running order of the 30-minute presentation, how to run slides and demo, likely questions. |

## The demo

Open `demo/index.html` by double-clicking it. Everything runs in the browser. Press **P** (or the *Present* button)
for presenter mode: large type, everything on one screen. Keys: **Space** race, **R** random pair, **H** a pair people
played, **1 to 4** tabs, **T** light/dark.

* **Navigator race.** Pick two articles (or a random pair, or a pair people played). *Race* replays the ticked routes
  click by click on the map and shows the finishing order. The page shows the path found by each approach side by side, the human paths for the same pair (completed and abandoned games separately), all
  routes drawn on a map of the 4,604 articles, and how each route's topic drifts towards the target. The long-range
  overlay has live controls for the number of links, α and the kind of distance.
* **Play it yourself.** Play a game and see your path next to the navigators and other players.
* **Small-world lab.** Kleinberg's lattice: watch greedy routing for any α, and run the delivery-time experiment live.
* **Findings.** Every figure of the report with its caption.

![The demo](docs/demo.png)

The navigators in the page are ports of the Python ones. `demo/index.html#selftest` checks them against routes
computed in Python: 160 of 160 checks pass (120 navigator routes identical, 40 shortest-path lengths equal).
`demo/data/` was rebuilt in the independent rerun described below; its node2vec vectors differ slightly from the ones
behind the notebook, so on some pairs the demo's node2vec route differs from the notebook's.

## Findings

All numbers are produced by the notebook; the section is given in brackets.

**The network [`scripts/05_network_structure.py`].** A node is an article (4,604), an edge a link on its page
(119,772, directed; 22% reciprocated). Degrees are heavy-tailed: the top 1% of articles receive 19% of all links
(*United States*: 1,551 incoming), and 474 articles (10%) have no incoming link, which is why 12% of ordered pairs
have no path. It is a small world: mean shortest path 3.2 and diameter 9 (a random graph with the same nodes and
edges: 2.9 and 4), clustering 0.27 (random: 0.011); 88% of articles form one strongly connected core. Louvain finds 21
communities (modularity 0.37), each around a regional or topical hub, which agree only weakly with Wikipedia's
categories (NMI 0.24). Removing the best-connected 5% of articles raises the mean path from 3.2 to 3.9 clicks;
removing a random 5% leaves it at 3.2.

![Degree distributions](results/figures/16_degree_distribution.png)

**Warm-up: Kleinberg's lattice [2].** Greedy routing with one long-range link per node (P ∝ d^-α) is fastest near
α = 2. On a 30,001 × 30,001 lattice it needs 176 steps at α = 2, 988 at α = 0 and 13,895 at α = 4. On finite lattices
the best α sits just below 2 and moves towards it as the lattice grows; the measured growth exponents have their
minimum at α = 2.

![Kleinberg](results/figures/01_kleinberg.png)

**1. Path length [5].** Connected articles are 3.2 clicks apart on average, but a random walk reaches the target
within 100 clicks for only 2% of pairs. Greedy routing finds the way:

| Approach | 3,000 random pairs: reached | mean clicks | Pairs people completed: reached | mean clicks |
|---|---|---|---|---|
| Shortest path (needs the whole graph) | 100% | 3.20 | 100% | 2.81 |
| People (completed games, median per pair) | | | | 5.30 |
| Greedy: text (sentence-transformers) | 93.6% | 10.66 | 99.4% | 6.66 |
| Greedy: text + hubs (ours) | 94.6% | 9.12 | 99.5% | 5.59 |
| Greedy: ensemble of text, links, category | 95.3% | 8.72 | 99.7% | 5.35 |
| Greedy: links (node2vec, trained on the whole graph) | 96.7% | 7.02 | 99.6% | 4.66 |
| Greedy: category distance | 75.0% | 19.55 | 90.1% | 15.51 |
| Random walk | 2.2% | 49.55 | 4.5% | 48.37 |

Mean clicks are over successful routes; the budget is 100 clicks. Greedy-text has a median of 6 clicks on random
pairs and a long tail of slow routes. It beats the median person on 43% of the pairs people played, ties on 22%
and loses on 35%.

![Navigators against people](results/figures/03_navigators_vs_humans.png)

**2. The overlay [6].** On top of Wikipedia, a uniformly random overlay (α = 0) does not shorten routes, even with 8
extra links per article (9.91 clicks against 9.92 without); it only rescues a few failing ones (success 93.5% to
95.4%). An overlay that prefers near neighbours in meaning (large α, by semantic rank) cuts the path from
9.9 to 6.0 clicks and lifts success from 93.5% to 99.5%. So there is no interior optimum on Wikipedia: it already
has long-range links, and what a meaning-guided navigator lacks is complete short-range ones.

To test Kleinberg's prediction where it applies, we rebuilt his model in meaning-space: each article linked to its
m nearest semantic neighbours, plus one long-range link with P ∝ rank^-α. There the interior optimum appears,
around α = 1, the value the rank-based theory predicts: the best α is 1.25 with m = 2 local links and 0.75 with m = 4 or 6. With m = 2, delivery takes 194 clicks on local links alone, 99 with a uniformly random long link (α = 0), 67 at α = 1.25 and 96 at α = 3
(a route that fails within 300 clicks counts as 300; with local links alone only 59% of pairs are reached, because
the 2-nearest-neighbour graph falls apart into pieces). Counting successful routes only, the optimum is in the same
place: 57 clicks at α = 1.25 against 76 at α = 0 and 77 at α = 3.

![Semantic lattice](results/figures/07_semantic_lattice.png)

**3. Hubs [7].** *United States* lies on 16.8% of completed human games (shortest paths for the same games: 9.2%).
Human traffic correlates with betweenness (Spearman 0.82) and a little better with our game-specific null model
(0.86). People over-use broad concepts (*Animal*, *North America*, *Plant*) and under-use articles with long link
lists whose topic does not suggest the target (*Argentina*, the century pages).

**4. Topic drift [8].** People go out, then in. On 5-click human paths the median number of links on the page
jumps from 21 at the start to 63 after one click and then falls, while similarity to the target climbs slowly at
first (0.04, 0.10, 0.19) and fast at the end (0.32, 0.50, 1). Greedy-text homes in at once (0.22 after one click).

![Topic drift](results/figures/10_drift_compare.png)

**5. Surprising links [9].** Linked articles have a mean text similarity of 0.25; at two clicks it is 0.09 and
from three clicks on about 0.03, the same as for unconnected pairs. The least similar linked pairs are incidental
mentions (*Henry Moore → Toronto*, *Douglas Adams → Qatar*): Wikipedia's own long-range links.

**6. Topical diameter [10].** The largest is 9 clicks (*IT → Business Studies*, for example *Scheme programming
language → Rio Tinto Group*). Mean distances depend mostly on the target's category: *Countries* are the easiest to
reach (2.47 clicks on average), *IT* and *Science* the hardest (3.53, 3.52).

**Completed and abandoned games [11].** 67% of games were completed. Completion falls from 92% for targets one
click away to 17% at six clicks, and from 83% for the best-linked fifth of targets to 46% for the worst-linked.
About a fifth of abandoned games end without a single click.

## What is our own

1. Kleinberg's experiment rebuilt in meaning-space, and the explanation of why an overlay on Wikipedia behaves
   differently.
2. *Expected traffic*: a null model for hubs that respects which games were actually played.
3. The text + hubs navigator, designed from the measured human strategy.
4. A lattice simulator that stores nothing and so reaches 9 × 10⁸ nodes.
5. A check of whether the same pairs are hard for people and for the navigator (rank correlation 0.46).

## Cautions

* **Completed and abandoned games are treated separately** throughout. Human path lengths use completed games only,
  which flatters people: those who gave up on hard pairs are not counted.
* **Players and navigators do not have the same information.** A player reads the page and knows the world. The
  text navigator scores each visible link with an embedding of the linked article. The node2vec navigator was
  trained on the whole link graph and is a reference, not a fair competitor.
* **Overlay links are not part of Wikipedia.** Every overlay result is reported next to the result without it.
* The dataset's `links.tsv` has 119,882 rows; 110 are self-links, leaving 119,772. 40 games that cannot be replayed
  or whose target is not an article are dropped.

## Reproducing everything

Python 3.10 or newer. The dataset (45 MB) is downloaded by the first step.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows;  source .venv/bin/activate elsewhere
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -e ".[dev]"

python scripts/01_prepare.py       # download, embeddings, distances, 2-D map     (about 10 minutes on a laptop CPU)
python scripts/02_run_notebook.py  # run every experiment, write results/          (about 10 minutes; --fresh: 25)
python scripts/03_build_demo.py    # export demo/data/ for the browser demo
python scripts/04_build_slides.py  # docs/slides.html and docs/slides.pptx from scripts/slides_content.py
python scripts/05_network_structure.py  # degrees, small world, communities, robustness (figures 16 to 18)
python scripts/07_slide6_figures.py     # the annotated degree plots and concept diagram used on slide 7
python scripts/08_slide7_figures.py     # the small-world concept diagram and comparison bars used on slide 8
python scripts/09_slide8_figures.py     # the hub scatter, route example and bar charts used on slide 9
python scripts/10_slide10_figures.py    # the robustness curves and community diagram used on slide 10
python -m pytest                   # 17 tests
```

Random seeds are fixed, so the numbers above are reproduced exactly, except that node2vec and t-SNE can differ
slightly between library versions. An independent rerun from a fresh clone (Python 3.12, torch 2.15,
sentence-transformers 6.3, gensim 4.4, numpy 1.26) reproduced every table exactly except the two rows that use
node2vec (*links* and *ensemble*), which moved by at most 0.4 clicks and 0.3 percentage points; the demo's self-test
passed 160 of 160 checks.

## Tools and sources (declaration)

* **GenAI.** Claude (Anthropic), through Claude Code, was used to write and refactor the code, to build the browser
  demo and to draft the documentation and slides. The group reviewed the experimental design and the interpretation
  of the results and is responsible for them.
* **Dataset.** [Wikispeedia](https://snap.stanford.edu/data/wikispeedia.html), Stanford SNAP.
* **Libraries.** numpy, scipy, pandas, networkx, matplotlib, scikit-learn, sentence-transformers (model
  `all-MiniLM-L6-v2`), node2vec, gensim, PyTorch, pytest, jupytext, nbconvert, python-pptx.
* **Papers.**
  * R. West, J. Pineau, D. Precup. *Wikispeedia: an online game for inferring semantic distances between concepts.* IJCAI 2009.
  * R. West, J. Leskovec. *Human wayfinding in information networks.* WWW 2012.
  * J. Kleinberg. *The small-world phenomenon: an algorithmic perspective.* STOC 2000.
  * D. Watts, S. Strogatz. *Collective dynamics of 'small-world' networks.* Nature 1998.
  * V. Blondel, J.-L. Guillaume, R. Lambiotte, E. Lefebvre. *Fast unfolding of communities in large networks.* J. Stat. Mech. 2008.
  * D. Easley, J. Kleinberg. *Networks, Crowds, and Markets*, ch. 20. Cambridge University Press, 2010.
  * D. Liben-Nowell, J. Novak, R. Kumar, P. Raghavan, A. Tomkins. *Geographic routing in social networks.* PNAS 2005.
  * A. Grover, J. Leskovec. *node2vec: scalable feature learning for networks.* KDD 2016.
  * N. Reimers, I. Gurevych. *Sentence-BERT.* EMNLP 2019.
  * U. Brandes. *A faster algorithm for betweenness centrality.* Journal of Mathematical Sociology, 2001.
  * L. van der Maaten, G. Hinton. *Visualizing data using t-SNE.* JMLR 2008.
