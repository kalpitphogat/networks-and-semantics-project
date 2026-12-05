# Kalpit's part: network analysis (slides 6 to 9), full explanation

## Where your part sits in the talk
Lakshya has just said: the network is articles (nodes) and links (directed edges), 4,604 nodes and 119,772 edges,
and Kleinberg showed that short paths can be found only if the network has the right kind of shortcuts.
Your job: describe what the Wikipedia network actually looks like, using course tools: degrees, paths, clustering,
centrality, robustness and communities. Everything after you (navigators, people, overlays) is explained by your part.

How it was computed: our script `scripts/05_network_structure.py` (networkx and scipy) for degrees, paths,
clustering, communities and robustness; the notebook (section 7) for centrality and human traffic. Every comparison
is with a random graph that has the same number of nodes (4,604) and edges (119,772), placed completely at random.

---

## Slide 6: Degree distribution
**Message: a few hub articles collect a large share of the links.**

Concepts
- In-degree of an article = number of links pointing to it. Out-degree = number of links on its page.
- Average degree = 119,772 / 4,604 = 26.
- The plot is a CCDF on log-log axes: for each k, the share of articles with degree at least k. A heavy tail
  appears as a long, slowly falling curve; a "normal" network drops off a cliff.

What the figure shows
- Grey line (random graph): almost every article has about 26 links in; the curve falls off sharply and nobody has
  more than 45 incoming links. In a random graph degrees follow a Poisson/binomial distribution: no hubs.
- Blue (Wikipedia): the curve keeps going for two orders of magnitude. The top 1% of articles (46 articles) receive
  19% of all links. United States has 1,551 incoming links, then United Kingdom 972, France 959, Europe 933,
  World War II 751.
- A typical (median) article has only 8 links in and 19 out: most articles are small, a few are huge.
- 474 articles (10%) have no incoming link at all. Nobody can ever click their way to them.

Why it matters
- Hubs are the shortcuts of Wikipedia: almost every article links to some country or region, so going through a hub
  makes paths short. This is why people go to hubs (slide 8) and why our "text + hubs" navigator works (Pushkar).
- The 474 unreachable articles are the main reason why 12% of pairs have no path (slide 7).

Likely questions
- Is it a power law? "It is heavy-tailed and roughly straight on log-log axes, but we did not fit or test a power
  law; with 4,604 nodes we would not claim one. To test it we would fit the tail by maximum likelihood and compare it
  with a log-normal (Clauset, Shalizi and Newman)."
- Why do hubs exist? "General topics such as countries are mentioned in many articles, so many pages link to them:
  a rich-get-richer effect."
- Why is the out-degree tail shorter? "A page can only contain so many links (max 294), but any number of pages can
  link to one article."

---

## Slide 7: Small-world structure
**Message: Wikipedia is a small world, short paths plus high clustering.**

Concepts
- Shortest path between two articles = fewest clicks needed. Mean shortest path is the average over all connected
  pairs. Diameter = the longest shortest path.
- Clustering coefficient of an article = of all pairs of its neighbours, the share that are linked to each other
  ("are my friends friends of each other?"). Averaged over all articles, on the undirected version of the graph.
- Strongly connected component = a set of articles in which every article can reach every other by following links.
- Small world (Watts and Strogatz, 1998): paths as short as in a random graph, but clustering much higher.

The table
| | Wikipedia | Random graph |
|---|---|---|
| Mean shortest path | 3.2 | 2.9 |
| Diameter | 9 | 4 |
| Clustering | 0.27 | 0.011 |
| Largest strongly connected component | 88% | 100% |

How to read it
- Paths are nearly as short as in a random graph (3.2 against 2.9 clicks): any article is about 3 clicks from any other.
- Clustering is 24 times higher: in Wikipedia 27% of an article's neighbour pairs are linked to each other; in the
  random graph only about 1%, which is just the chance that any two articles are linked.
- Both together = small world.
- Diameter 9 against 4: Wikipedia has some remote articles reachable only by long chains; the random graph is uniform.
- 88% of articles form one big strongly connected core; the rest are articles you cannot get into or out of.
  87.7% of ordered pairs are connected.

Random walk (bullet 2)
- A random walk clicks a random link every time. It reaches the target within 100 clicks for only 2% of random pairs
  (with 20,000 clicks, 69%). So short paths exist, but random search cannot find them: you need some sense of
  direction. That is exactly the project question, and it leads to the navigators.

Your demo (press D)
- Brain to Telephone. Point at the shortest path: 3 clicks, Brain -> Algorithm -> Computer -> Telephone.
- Point at the random walk: "not reached in 100 clicks", the grey tangle on the map. Say: "short paths exist, but
  random clicking cannot find them." Press Esc.

Likely questions
- Why is clustering high? "Articles on one topic link to each other: if two articles both link to Cricket, they are
  probably about cricket and link to each other too."
- Why is the mean path slightly longer than random but similar? "Clustering spends links inside topics, but the hubs
  still connect topics, so paths stay short."
- Why are 12% of pairs unconnected? "Mainly the 474 articles that nobody links to, and a few with no outgoing links."

---

## Slide 8: Centrality and human navigation
**Message: people pass through central hubs, even more than shortest paths do.**

Concepts
- Betweenness of an article = how many shortest paths between other articles pass through it ("a bridge").
- PageRank = the probability that a random surfer, clicking links and sometimes jumping anywhere, is on that page.
- Human traffic = number of finished games that pass through the article.
- Spearman correlation = correlation of rankings (1 = same order, 0 = unrelated).
- Expected traffic (our own idea): betweenness, but only over the games people actually played. It is how many of
  those games would pass through the article if each had followed a shortest path. Plain betweenness counts all
  pairs equally, but people played particular pairs, some over 1,000 times, so this is the fair baseline.

The figure
- Each dot is an article. Across: expected traffic (if people took shortest paths). Up: real human traffic.
  The dashed line is "people = shortest paths". Dots above the line are over-used by people.

The numbers
- United States lies on 16.8% of finished games; with shortest paths it would be 9.2%: people use it almost twice as much.
- Human traffic follows centrality: Spearman 0.86 with PageRank and with expected traffic, 0.85 with in-degree,
  0.82 with plain betweenness (and only 0.52 with out-degree).
- Over-used: broad concepts (Animal, Plant, North America, Agriculture, Chemistry): people think in categories.
- Under-used: Argentina, the century pages (19th, 21st century): they have many links, so shortest paths use them,
  but their topic does not suggest the target, so people do not think of them.
- In one line: people navigate by meaning, shortest paths by link count.

Likely questions
- Why is expected traffic better than betweenness? (Above.)
- Why does PageRank predict human traffic well? "Both reward pages that many pages link to: people end up on hubs
  for the same reason a random surfer does."
- What does 0.86 mean? "Articles that are central in the graph are, in rank order, largely the ones people use."

---

## Slide 9: Robustness and community structure
**Message: hubs hold the network together.**

Robustness
- Experiment: remove articles, either the best-connected first (highest in + out degree) or at random, and measure
  the remaining network.
- Random removal hardly matters: removing 5% keeps the mean path at 3.2; even 20% only gives 3.3.
- Removing the best-connected 5% raises the mean path to 3.9; 20% to 5.5, and connected pairs fall from 88% to 72%.
- This is the classic result for networks with hubs: robust to random failure, fragile to targeted attack.
- Why: degree assortativity is -0.12, i.e. hubs link mostly to small articles, so they act as shortcuts between
  many small articles; remove them and paths must go the long way round.

Communities
- Community = a group of articles with many links inside and few links outside.
- Modularity = fraction of links inside communities minus the fraction expected if links were placed at random with
  the same degrees. 0 means no structure; values around 0.3 to 0.7 indicate clear community structure.
- Louvain algorithm: start with each article alone; move articles between groups whenever that increases modularity;
  then merge each group into one node and repeat. Fast and greedy.
- Result: 21 communities, modularity 0.37. Each is built around a hub: United States, India, United Kingdom,
  France, Earth, Internet.
- NMI (normalised mutual information) with Wikipedia's own top-level categories is 0.24 (0 = unrelated, 1 = identical):
  weak agreement. Communities follow regions and themes: the India community mixes geography, history and people
  of India, while the category tree puts these in separate subjects.

Likely questions
- Is 0.37 high? "By the usual rule of thumb (Newman and Girvan), values above about 0.3 indicate clear community
  structure. We did not run Louvain on the random graph for comparison; that would be the proper test."
- Why do communities not match categories? "Links follow what articles are about together (a region, a theme), not
  the editors' subject taxonomy."
- Is the removal adaptive? "No, the order is fixed at the start by degree; recomputing degrees after each removal
  would make the attack even stronger."
- Did you do spectral / Laplacian analysis? "No. Spectral clustering would be a natural comparison with Louvain;
  it is in our future work."

---

## How your part explains the rest of the talk
- Hubs -> people go out to a hub first, then home in (Dilksh), and our "text + hubs" navigator copies that (Pushkar).
- Small world + random walk failing -> short paths exist, the hard part is finding them: the whole project question.
- Few incoming links -> those targets are hard: abandoned games have targets with 12 incoming links against 28 (Pushkar).
- Wikipedia already has long-range links through hubs and passing mentions -> random extra links do not help (Dilksh).

## The 10 numbers to remember
4,604 articles and 119,772 links; top 1% get 19% of links; United States 1,551 in-links; 474 articles (10%) unreachable;
mean path 3.2 (random 2.9); diameter 9 (random 4); clustering 0.27 (random 0.011); 88% in the core;
random walk 2%; United States on 16.8% of games (9.2% for shortest paths); Spearman 0.86;
5% hubs removed -> 3.9 clicks; 21 communities, modularity 0.37, NMI 0.24.

## Your 6 minutes in short (say it in your own words)
- Slide 6 (1.5 min): "First, the degrees. ... a few hubs collect most links; most articles are small; 10% cannot be reached."
- Slide 7 (2 min, with demo): "Is it a small world? ... yes: paths like a random graph, clustering 24 times higher.
  But short paths are hard to find: demo, random walk fails."
- Slide 8 (1.5 min): "Who are the central articles, and do people use them? ... yes, even more than shortest paths;
  people use broad concepts."
- Slide 9 (1 min): "Hubs hold it together ... targeted removal hurts, random does not; communities form around hubs.
  Pushkar now shows how our navigators use this network."
