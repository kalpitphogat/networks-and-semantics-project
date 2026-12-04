# Presentation guide

A 30-minute plan for four speakers, a script for the live demo, and the questions we should expect.
Every number here comes from `notebooks/Navigating_Wikipedia.ipynb`; the section is given in brackets.

## Running order (30 minutes)

| Time | Part | Slides | What to show | Speaker |
|---|---|---|---|---|
| 0:00 to 0:07 | The question, Kleinberg warm-up, what we built | 1 to 4 | Demo, *Navigator race*, pair **Brain → Telephone**: "1,040 people finished this pair, 1,004 gave up." Then *Small-world lab* at α = 0, 2, 4 and figure 01. Then the three notions of closeness and the navigators. | Lakshya |
| 0:07 to 0:15 | Path length and the overlay | 5 to 8 | Figures 02, 03. Demo: tick each navigator on and off, then the overlay slider on a slow pair. Figures 05 and 07; the semantic lattice is our main original result. | Kalpit |
| 0:15 to 0:22 | People: hubs, topic drift, abandoned games | 9 to 11 | Figures 08, 10, 14. Demo: *Topic drift* chart for a human path against greedy. | Pushkar |
| 0:22 to 0:30 | Surprising links, topical diameter, wrap-up, tools | 12 to 14 | Figure 13 and a row or two of the tables. What is ours, limits, declaration. Then let the audience pick a pair, or play one in *Play it yourself*. | Dilksh |

Each speaker has about seven and a half minutes.

The split is a proposal: swap parts as you like, and update `docs/slides.html` to match. The slides are `docs/slides.html` (arrow keys to move, F for full screen).

Each member should be able to answer questions on their own part **and** explain how greedy routing works.

## Demo script

Open `demo/index.html` (double-click; no server needed). Use the *Light / dark* button to suit the projector.

1. **Navigator race.** The page opens on *Brain → Telephone*.
   * Point at the summary line: 3 clicks at best, text similarity 0.12, 1,040 completed and 1,004 abandoned games.
   * Read the shortest path, then the most common human path (*Computer science → Information → Communication*, 144 of
     the 1,040 completed games), then greedy-text. Say: "the shortest path goes through *Algorithm*; only 12 of the
     1,040 people who finished went that way, although they include the fastest games". (Do not say that nobody went
     that way: of the 17 three-click games, the fastest anyone played, 7 are *Brain → Algorithm → Computer →
     Telephone* and 8 are *Brain → Psychology → 19th century → Telephone*.)
   * Tick *Random walk*: not reached in 100 clicks.
   * Look at the map: each ticked route is drawn on top of the articles, in the colour of its card.
   * Look at the *Topic drift* chart: similarity to the target for each ticked route.
2. **Give the audience the choice.** Press *Random pair*, or type the two examples from the brief
   (*Mahatma Gandhi → Photosynthesis*, *Cricket → Black hole*; both are in the *Examples* list). For human paths,
   press *Pair people played* (key H).
3. **Overlay.** Find a pair where greedy-text is slow (press *Random pair* until it needs 10 clicks or more). Set
   k = 8 and move α from 0 to 3. At α = 0 the overlay link, if used at all, is a wild jump. At α = 2 or 3 the overlay
   links are near neighbours in meaning and the route usually shortens. Overlay hops are drawn dashed and labelled.
4. **Small-world lab.** Set α = 0 and press *Route a random pair* a few times: long jumps, but aimless. Set α = 4:
   no useful jumps, the route crawls along the grid. Set α = 2: jumps of every length, long ones first and short
   ones last. Tick *Show every long-range link* to see the three link distributions. Then press *Run experiment* for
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
