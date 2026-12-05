# Presentation guide

A 25-minute plan for four speakers with equal parts, how to run the slides and the live demo, and the questions we
should expect. Every number comes from `notebooks/Navigating_Wikipedia.ipynb`; the section is given in brackets.

## Running order (Saturday 5 December, 13:00 to 13:40, R102)

40 minutes: **25 to present and demo, 15 for questions**. Set up in the five minutes before (12:55). The order follows
the course brief: problem, network setup, network analysis, method and demo, findings, own contribution, limitations, tools.

20 slides: a title slide, five slides for Lakshya and four for each of the others, a tools-and-references slide and a closing slide. Speaker
names and demo cues are not shown on the slides; this table and the speaker notes (key N) say who presents
what and when to press D. Lakshya opens, Dilksh closes.

| Time | Speaker | Slides | Part | Live demo (press D on the slide) |
|---|---|---|---|---|
| 0:00 to 0:30 | Lakshya opens | 1 | Title, who presents what | |
| 0:30 to 6:30 | **1. Lakshya** | 2 to 6 | The problem, with the Brain → Telephone example; the network setup (node, edge, why); where Kleinberg's model comes from (Milgram, Watts and Strogatz); Kleinberg's model and the role of α; live demo | Small-world lab: α = 0, 4, 2 (D on slide 6) |
| 6:30 to 12:30 | **2. Kalpit** | 7 to 10 | Network analysis: degree distribution; small world (paths, diameter, clustering, random walk); centrality and hubs; robustness and communities | Shortest path against a random walk |
| 12:30 to 18:30 | **3. Pushkar** | 11 to 14 | The method (navigators); results on random pairs; against people; abandoned games | Race: people against the navigators, then an audience pair |
| 18:30 to 24:30 | **4. Dilksh** | 15 to 18 | Findings: topic drift, the overlay; our own contribution (Kleinberg in meaning-space); limitations and next steps | Topic drift chart |
| 24:30 to 25:00 | Dilksh closes | 19, 20 | Tools and references; questions | Audience pair, if time (D on slide 20) |

Each part is about 6 minutes; the speaker notes (key N) show how many minutes the current speaker has used. The professor may ask anyone about any part, so
everyone should read all the speaker notes, not only their own.

## Running the slides

**`docs/slides.html`**, the deck to present from. Double-click it; it runs in any browser, offline, at any screen
size (16:9, scaled to fit).

| Key | What it does |
|---|---|
| → / Space / Page Down (clicker) | next slide |
| ← / Page Up | previous slide |
| **D** | open the live demo for this slide, already set to the right pair and settings; D or Esc again goes back to the slide |
| N | speaker notes, the demo instruction and the speaker's time (for the presenter) |
| F | full screen |

In the live demo, → or Page Down closes it and moves to the next slide, so a clicker keeps working.
`slides.html?live#8` opens slide 8 with its demo already open.

**`docs/slides.pptx`**, the same 20 slides for PowerPoint or Google Slides, with the speaker notes. Use it if the
classroom PC must run PowerPoint, or to print. The live demo then runs from `demo/index.html` in a browser (press
**P** there for presenter mode); each slide's demo is named on the slide.

Both files are generated from `scripts/slides_content.py` by `python scripts/04_build_slides.py`. To change a slide,
edit the content file and rebuild; do not edit the generated files.

## The demo on its own

Open `demo/index.html` (double-click; no server needed) and press **P** for presenter mode: large type, everything on
one screen. Keys: **Space** race (the ticked routes advance click by click and the finishing order is shown),
**R** random pair, **H** a pair people played, **1 to 4** tabs, **T** light/dark.

1. **Navigator race.** The page opens on *Brain → Telephone*.
   * Point at the summary line: 3 clicks at best, text similarity 0.12, 1,040 completed and 1,004 abandoned games.
   * Read the shortest path, then the most common human path (*Computer science → Information → Communication*, 144 of
     the 1,040 completed games), then greedy-text. Say: "the shortest path goes through *Algorithm*; only 12 of the
     1,040 people who finished went that way, although they include the fastest games". (Do not say that nobody went
     that way: of the 17 three-click games, the fastest anyone played, 7 are *Brain → Algorithm → Computer →
     Telephone* and 8 are *Brain → Psychology → 19th century → Telephone*.)
   * Press Space: the race. People finish first (4 clicks), text + hubs second (5), greedy-text third (7).
   * Tick *Random walk*: not reached in 100 clicks.
2. **Give the audience the choice.** Type two articles and press Enter, then Space; or press *Random pair* (R), or
   pick the two examples from the brief (*Mahatma Gandhi → Photosynthesis*, *Cricket → Black hole*) in *Examples*.
   For a pair with human games, press *Pair people played* (H).
3. **Overlay.** *Eric Clapton → Europium* with k = 8: greedy-text needs 22 clicks; with the overlay at α = 0 still 22;
   move α to 3 and it needs 6, through two overlay links between neighbouring chemical elements. Overlay hops are drawn
   dashed and labelled. One pair is an illustration; the figure on the slide is the average over 1,500 pairs.
4. **Small-world lab.** Set α = 0 and press *Route a random pair* (Space) a few times: long jumps, but aimless. Set
   α = 4: no useful jumps, the route crawls along the grid. Set α = 2: jumps of every length, long ones first and
   short ones last. Tick *Show every long-range link* to see the link distributions. Then press *Run experiment* for
   n = 100, 300 and 1000 and watch the minimum deepen and move right.
5. **Play it yourself.** Let a volunteer play one pair; the table at the end compares them with the navigators and
   with everyone who played that pair.

If the browser misbehaves, the *Findings* tab holds every figure, and the notebook has the same content.

## The story in six sentences

1. Wikipedia is a small world: connected articles are 3.2 clicks apart on average [1].
2. A random walk does not find these paths (2% of pairs within 100 clicks); greedy routing on text similarity does
   (94% of random pairs, median 6 clicks) [5a].
3. On the pairs people completed, people average 5.3 clicks and greedy-text 6.7; adding a preference for
   well-connected articles brings the navigator to 5.6 [5b].
4. Random long-range links do not help on Wikipedia, because Wikipedia already has long-range links; what helps a
   meaning-guided navigator is links to near neighbours in meaning [6a].
5. When we rebuild Kleinberg's model in meaning-space, with complete local links, the interior optimum appears
   near α = 1, where the rank-based theory puts it [6b].
6. People go out to a hub and then home in, over-use broad concepts, and give up on targets with few incoming
   links [7, 8, 11].

## Questions to expect

**What does "local information" mean for your navigators?**
Standing on an article, a navigator sees the list of that article's links and nothing else. It never looks at the
links of a page it has not opened. To choose among the visible links it scores each one against the target.

**Is that a fair comparison with people?**
No, and we say so [5b]. A person reads the page and uses world knowledge. The text navigator uses an embedding of
each linked article, which stands in for "knowing roughly what that article is about". The node2vec navigator was
trained on the whole link graph, so it has in effect seen the map; we treat it as a reference, not a competitor.
The human numbers also come from completed games only.

**Why does greedy routing fail or take long on some pairs?**
Text similarity tells you whether two articles are one click apart, and almost nothing beyond two clicks [9]. On slow
routes only about a fifth of the pages visited are within two clicks of the target: the navigator wanders among
articles that look related but are no nearer [5a]. Targets with few incoming links are the worst case.

**How does greedy avoid going round in circles?**
It remembers the pages it has visited and never clicks one again. If every link on a page has been visited it clicks
*back*, which costs a click, as it does for a person.

**Why is the best α on the lattice below 2?**
α = 2 is optimal as n goes to infinity. On a finite lattice slightly longer links pay off, because log n is still
small. The best α rises from 1.25 at n = 101 to 1.75 for n ≥ 1,001 on our grid of α values, and the growth exponents
reach their minimum at α = 2 [2].

**Why P ∝ rank^-α and not distance^-α for the overlay?**
Articles are not spread evenly in meaning-space: some regions are dense, others sparse. Liben-Nowell et al. (2005)
showed that for unevenly spread points the navigable rule is by rank, with exponent 1. We also tried click distance,
which only takes the values 2 to 9 and gave no effect [6a].

**Why does a random overlay not help when Kleinberg says long links help?**
Kleinberg's model starts from a grid with *no* long links. Wikipedia already has them: a biography links to a
country in passing [9]. What Wikipedia lacks, from the point of view of a meaning-guided navigator, is complete
short-range links. Once we supply complete local links ourselves, the Kleinberg effect appears [6b].

**Is the degree distribution a power law?**
It is heavy-tailed: the top 1% of articles receive 19% of all links, and the curve is roughly straight on log-log
axes. We did not fit or test a power law, and with 4,604 nodes we would not claim one. A random graph of the same
size has no article with more than 45 incoming links; *United States* has 1,551.

**What makes it a small world?**
Short paths and high clustering together (Watts and Strogatz). Mean shortest path 3.2 against 2.9 in a random graph
with the same nodes and edges; clustering coefficient 0.27 against 0.011.

**What are the communities, and how did you find them?**
Louvain modularity maximisation on the undirected graph: 21 communities, modularity 0.37. Each is built around a hub
(*United States*, *India*, *Earth*, *Internet*) and mixes the geography, history and people of one region or theme,
so they agree only weakly with Wikipedia's own categories (normalised mutual information 0.24).

**Why does removing hubs hurt more than removing random articles?**
Most shortest paths run through hubs (negative degree assortativity, -0.12: hubs link to small articles). Removing
the best-connected 5% raises the mean path from 3.2 to 3.9 clicks; a random 5% leaves it at 3.2.

**Did you use the Laplacian or the spectrum?**
No. Spectral clustering would be a natural comparison for the Louvain communities; we list it as a next step.

**How did you choose the hub-bonus parameters?**
By grid search on 2,000 random pairs drawn with a different seed from every evaluation set [4]. The best setting does
not fade the bonus with time (γ = 1), which surprised us: we expected the human pattern, hub first and then home in.

**What is "expected traffic" and why not just use betweenness?**
Betweenness counts shortest paths between *all* pairs. People played specific pairs, some of them more than a
thousand times. Expected traffic is betweenness computed over exactly the games that were played, so an article is
not called "over-used" merely because many games happened to start near it [7].

**How do you count a human path with back clicks?**
Every click counts, including *back*. For the drift analysis we also use the path with the detours cut out [1].

**How do you know the code is right?**
17 unit tests on small graphs: our betweenness equals `networkx`, greedy with a perfect oracle returns shortest
paths, the lattice sampler matches the exact distribution, back clicks are parsed correctly. Our all-pairs distances
equal the matrix shipped with the dataset. The demo's JavaScript navigators pass 160 of 160 checks against Python (120 routes identical, 40 shortest-path lengths equal)
(`demo/index.html#selftest`).

**Which tools did you use?**
See the declaration in notebook section 12 and in the README.
