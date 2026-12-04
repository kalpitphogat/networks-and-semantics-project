"""Content of the presentation: one entry per slide.

scripts/04_build_slides.py turns this into docs/slides.html (with the live demo built in)
and docs/slides.pptx (with speaker notes). Every number here comes from the executed
notebook (notebooks/Navigating_Wikipedia.ipynb); the section is given in the notes.

Markup in text: **bold** and *italic*.
Four speakers, four content slides each (about 7 minutes per person); the title and the
closing slide belong to everyone.
"""

MEMBERS = {
    # key: (full name, roll number, colour)
    "Lakshya": ("Lakshya Jain", "BT2024044", "2A78D6"),
    "Kalpit": ("Kalpit", "BT2024093", "EB6834"),
    "Pushkar": ("Pushkar Yadav", "BT2024153", "1BAF7A"),
    "Dilksh": ("Dilksh", "BT2024253", "6250D6"),
}
ORDER = ["Lakshya", "Kalpit", "Pushkar", "Dilksh"]
PARTS = {
    "Lakshya": "The question and the warm-up",
    "Kalpit": "Finding paths",
    "Pushkar": "How people navigate",
    "Dilksh": "What the graph looks like, checks, conclusions",
}
MINUTES_PER_PART = 7

BT = {"tab": "race", "s": "Brain", "t": "Telephone"}

SLIDES = [
    # ------------------------------------------------------------------ title
    dict(
        who="All", kind="title",
        kicker="AIM608 Networks and Semantics I · Mini project 1",
        title="Navigating Wikipedia",
        sub="Finding a path between two articles while seeing only the links on the page in front of you",
        notes="""LAKSHYA opens (about 30 seconds).
Good morning. We are Lakshya, Kalpit, Pushkar and Dilksh, and our project is Navigating Wikipedia.
The talk has four parts of about seven minutes each, one per person, in the order on the slide. Each part ends with something live in our demo, which runs in the browser.
Then go straight to the next slide.""",
    ),

    # ------------------------------------------------------------- Lakshya (1)
    dict(
        who="Lakshya", kind="statsfig",
        kicker="The question",
        title="Short paths exist. Can they be found without seeing the map?",
        stats=[("4,604", "articles, 119,772 links"), ("3.2", "clicks between two connected articles, on average"),
               ("51,307", "completed games"), ("24,846", "abandoned games")],
        bullets=[
            "Data: **Wikispeedia** (Stanford SNAP). A node is an article, a directed edge is a hyperlink.",
            "**The rule for every navigator:** standing on an article, it sees only that article's links.",
            "We compare navigators with the shortest path and with 76,000 human games.",
        ],
        fig="docs/img/demo_race.png", fig_alt="The demo: routes from Brain to Telephone on a map of all articles",
        demo=dict(label="Navigator race: Brain → Telephone", scene=dict(BT, show="sp,human", ov=0)),
        notes="""[notebook section 1]
In the game Wikispeedia a player starts on one Wikipedia article and has to reach another by clicking links only. We use the version from Stanford SNAP: 4,604 articles and 119,772 links (we dropped 110 self-links). Connected articles are only 3.2 clicks apart on average, the longest shortest path is 9. People played about 76,000 games: 51,307 completed and 24,846 abandoned, which we always keep apart.
The question of the project: short paths exist, but can someone who sees only the current page find them? That is the rule for every navigator we built.
DEMO (press D): Brain to Telephone. The shortest path is 3 clicks, through Algorithm. 1,040 people finished this pair and 1,004 gave up. The most common human path, taken 144 times, is Computer science, Information, Communication: 4 clicks.
If asked why the dataset is smaller than Wikipedia: Wikispeedia uses the 2007 Wikipedia for Schools selection.""",
    ),
    dict(
        who="Lakshya", kind="fig",
        kicker="Warm-up · the theory",
        title="Kleinberg: long-range links help only if they are drawn the right way",
        bullets=[
            "n × n grid. Each node links to its 4 neighbours and has **one** long-range link, to v with probability ∝ d(u, v)^−α.",
            "**Greedy routing:** step to the neighbour closest to the target. Each node knows only its own links.",
            "α = 0: long links are uniformly random, far but aimless. Large α: links stay close, no shortcuts.",
            "Kleinberg (2000): only **α = 2**, the dimension of the grid, gives delivery in O(log² n) steps. Any other α needs a power of n.",
        ],
        fig="docs/img/demo_lab.png", fig_alt="Greedy route on a 30 by 30 lattice at alpha 2",
        demo=dict(label="Small-world lab: try α = 0, 4 and 2", scene=dict(tab="lattice", ln=30, la=0)),
        notes="""[section 2; Easley & Kleinberg ch. 20]
Before Wikipedia, the model that motivates the project. Kleinberg puts people on a grid. Everyone knows their four neighbours and has one long-range contact, chosen with probability proportional to distance to the minus alpha. A message is passed greedily: always to the contact closest to the target.
Milgram showed short chains exist; Kleinberg asked when they can be found. The answer depends on alpha. With alpha 0 the long links are uniformly random: they jump far but you cannot steer with them. With large alpha they are all short. Only alpha equal to the dimension, 2, gives delivery in time polynomial in log n.
DEMO (press D, Small-world lab). It opens at alpha 0: long jumps, but aimless. Set alpha to 4: the route crawls along the grid. Set alpha to 2: jumps of every length, long ones first, short ones at the end. Press Space for a new pair.
If asked why alpha = 2 is special: at alpha 2 a node has the same chance of a link into each distance scale (d to 2d), so whatever the distance to the target, there is a decent chance of halving it.""",
    ),
    dict(
        who="Lakshya", kind="fig",
        kicker="Warm-up · our simulation",
        title="On our lattices greedy routing is fastest near α = 2",
        bullets=[
            "Lattices from n = 101 to n = 30,001 (9 × 10⁸ nodes). Our sampler stores no links: it draws each one when the route needs it.",
            "n = 30,001: **176 steps at α = 2**, 988 at α = 0, 13,895 at α = 4.",
            "On finite lattices the best α is a little below 2 and rises with n: 1.25 at n = 101, 1.75 from n = 1,001.",
            "The growth of delivery time with n is slowest at α = 2 (fitted exponent 0.29).",
        ],
        fig="results/figures/01_kleinberg.png", fig_alt="Delivery time against alpha for six lattice sizes, and the growth exponents",
        notes="""[section 2]
We simulated this ourselves, on a torus so that there are no edges. A 30,001 by 30,001 lattice has 9 times 10 to the 8 nodes, too many to store a link for each, so our sampler draws a node's long-range link only when the route reaches that node. That is exact, because greedy routing never visits a node twice.
Left: mean delivery time against alpha. At the largest size, 176 steps at alpha 2 against 988 at alpha 0 and 13,895 at alpha 4.
On finite lattices the minimum sits a little below 2, at 1.25 for n = 101 and 1.75 from n = 1,001 on: log n is still small, so slightly longer links pay off. Right: how fast the time grows with n, fitted as a power. The exponent is smallest at alpha 2, 0.29. In theory the time there grows like log squared n, which over this range of n looks like a small power.
If asked why not exactly 2: the theorem is asymptotic; the minimum moves towards 2 as n grows.""",
    ),
    dict(
        who="Lakshya", kind="table",
        kicker="What we built",
        title="Three ways to judge closeness, one rule: local information only",
        table=dict(head=["Closeness", "How it is computed", "What it knows"],
                   rows=[["Text", "cosine similarity of sentence-transformers embeddings of the article text", "content"],
                         ["Links", "cosine similarity of node2vec embeddings of the link graph", "the whole link graph"],
                         ["Category", "steps apart in Wikipedia's category tree", "the editors' taxonomy"]]),
        bullets=[
            "**Greedy:** click the unvisited link closest to the target; at a dead end click *back*, which costs a click. Budget: 100 clicks.",
            "**Ensemble** of all three, and **text + hubs** (ours): text plus a bonus for well-connected articles.",
            "**Random walk:** the baseline. **Shortest path:** the reference; it needs the whole graph.",
            "**Overlay:** k extra links per article, to test Kleinberg's idea on Wikipedia.",
        ],
        notes="""[sections 3 and 4]
A navigator needs a sense of which link is closer to the target. We tried three.
Text: we embed the first three 1,000-character chunks of each article with the sentence-transformers model all-MiniLM-L6-v2 and take cosine similarity. Links: node2vec embeddings of the link graph; this one has seen the whole graph, so we treat it as a reference, not a fair competitor. Category: how many steps apart two articles are in Wikipedia's category tree.
The greedy navigator clicks the unvisited link whose article is closest to the target. It remembers where it has been, and at a dead end it clicks back, which costs a click as it does for a person. It gives up after 100 clicks.
Text plus hubs is our own navigator; Pushkar explains where it comes from. The overlay is the experiment Kalpit will show.
That is my part. Kalpit now shows how well these navigators do.""",
    ),

    # -------------------------------------------------------------- Kalpit (2)
    dict(
        who="Kalpit", kind="table",
        kicker="Result 1 · path length",
        title="A random walk almost never arrives. Greedy routing on meaning does.",
        table=dict(head=["3,000 random pairs", "reached", "mean clicks"],
                   rows=[["Shortest path (whole graph)", "100%", "3.20"],
                         ["Greedy: text", "93.6%", "10.66"],
                         ["Greedy: text + hubs", "94.6%", "9.12"],
                         ["Greedy: ensemble", "95.3%", "8.72"],
                         ["Greedy: links (node2vec)", "96.7%", "7.02"],
                         ["Greedy: category", "75.0%", "19.55"],
                         ["Random walk", "2.2%", "49.55"]],
                   hi=[1]),
        bullets=[
            "Greedy-text: **median 6 clicks**, but a long tail (90th percentile: 24).",
            "On slow routes only 21% of the pages visited are within two clicks of the target: it wanders among articles that look related.",
            "A random walk reaches the target on 2% of pairs within 100 clicks; given 20,000 clicks, on 69%.",
            "Mean clicks are over the routes that arrive; the budget is 100.",
        ],
        notes="""[section 5a]
3,000 random pairs that have a path, the same pairs for everyone. The shortest path, which needs the whole map, averages 3.2 clicks.
A random walk is hopeless: it reaches the target within 100 clicks for 2% of pairs. Even with 20,000 clicks it gets there for only 69%, with a median near 3,000. So short paths exist but are not found by chance.
Greedy routing on text reaches 93.6% of pairs. Its median is 6 clicks, but the mean is 10.7 because of a long tail. We looked at the slow routes: only about a fifth of the pages they visit are within two clicks of the target. The navigator wanders among articles that look related to the target but are no nearer in the link graph.
Node2vec does best because it was trained on the graph itself. Category distance is too coarse: many links tie.
If asked why mean clicks over successes only: otherwise a failure would need a made-up cost; we report the success rate next to it.""",
    ),
    dict(
        who="Kalpit", kind="fig",
        kicker="Result 1 · against people",
        title="People 5.3 clicks, greedy-text 6.7, text + hubs 5.6",
        bullets=[
            "28,706 pairs someone completed. People: **5.30** clicks (median 4.5); greedy-text 6.66, text + hubs 5.59; shortest path 2.81.",
            "Greedy-text beats the median person on **43%** of pairs, ties on 22%, loses on 35%.",
            "The same pairs are hard for both: rank correlation 0.46.",
            "Caution: completed games only; the navigator reads an embedding of each linked article, not the page.",
        ],
        fig="results/figures/03_navigators_vs_humans.png", fig_alt="Success rate and mean clicks of each navigator and of people",
        demo=dict(label="Race: people against the navigators, Brain → Telephone",
                  scene=dict(BT, show="sp,human,text,hub", ov=0, race=1)),
        notes="""[section 5b]
Now the pairs people actually played: 28,706 pairs that at least one person completed. For each pair we take the median person.
People need 5.3 clicks, greedy-text 6.7, our text plus hubs navigator 5.6. The navigator beats the median person on 43% of the pairs, ties on 22% and loses on 35%. The pairs that are hard for people are also hard for the navigator: rank correlation 0.46, as strong as the correlation between people and the true shortest path, 0.47.
This comparison flatters people in one way and the navigator in another. Only completed games count, so people who gave up are missing. But a person reads the page and knows the world, while the navigator only has an embedding of each linked article.
DEMO (press D): the race starts by itself. Each route advances one click per beat. The most common human path finishes first in 4 clicks, text plus hubs second in 5, greedy-text third in 7.""",
    ),
    dict(
        who="Kalpit", kind="fig",
        kicker="Result 2 · an overlay on Wikipedia",
        title="Random long-range links do not shorten routes. Links to near neighbours in meaning do.",
        bullets=[
            "k extra links per article, P ∝ rank^−α, rank by text similarity. Without overlay: 9.92 clicks, 93.5% reached.",
            "α = 0 (uniform), k = 8: 9.91 clicks. It rescues a few failing routes (95.4% reached) but does not shorten them.",
            "α = 3, k = 8: **6.02 clicks**, 99.5% reached.",
            "So no interior optimum here: Wikipedia already has long links. What it lacks are complete short ones.",
        ],
        fig="results/figures/05_overlay_clicks.png", fig_alt="Mean clicks against alpha for overlays by semantic rank and by click distance",
        demo=dict(label="Overlay slider: Eric Clapton → Europium, k = 8",
                  scene=dict(tab="race", s="Eric Clapton", t="Europium", show="sp,text,ov", ov=1, k=8, a=0, mode="rank")),
        notes="""[section 6a]
Kleinberg says the right long-range links make greedy routing fast. So we added an overlay: k extra links per article, drawn with probability proportional to rank to the minus alpha, where rank orders all other articles by text similarity. The navigator can use them like normal links. Every number is shown next to the result without overlay: 9.92 clicks, 93.5% of 1,500 pairs reached.
A uniformly random overlay, alpha 0, does not shorten routes, even with 8 extra links per article: 9.91 clicks. It rescues a few routes that failed, 93.5 to 95.4%, but that is all.
The larger alpha, the better: at alpha 3 the path falls to 6 clicks and 99.5% arrive. We also tried click distance instead of meaning: no clear effect, between 9.3 and 10.2 clicks.
DEMO (press D): Eric Clapton to Europium, k = 8. At alpha 0 greedy-text with overlay needs 22 clicks, the same as without. Drag alpha to 3: 6 clicks, using two overlay links between neighbouring chemical elements (Hydrogen to Rubidium, Caesium to Cerium). One pair is an illustration; the figure is the average.
Why: Wikipedia already has long links, a biography links to a country in passing. Dilksh shows this. What a meaning-guided navigator lacks is complete short-range links.""",
    ),
    dict(
        who="Kalpit", kind="fig",
        kicker="Result 3 · our own experiment",
        title="Kleinberg's model rebuilt in meaning-space: the best α is near 1",
        bullets=[
            "No Wikipedia links. Each article links to its m nearest neighbours in meaning, plus **one** long link with P ∝ rank^−α.",
            "m = 2: 194 clicks on local links only, 99 at α = 0, **67 at α = 1.25**, 96 at α = 3 (a failure counts as 300).",
            "Successful routes only: 76 at α = 0, 57 at α = 1.25, 77 at α = 3. Same optimum.",
            "Best α: 1.25 for m = 2, 0.75 for m = 4 and 6. The rank-based theory (Liben-Nowell et al. 2005) predicts 1.",
        ],
        fig="results/figures/07_semantic_lattice.png", fig_alt="Mean clicks against alpha for m = 2, 4 and 6 local links",
        notes="""[section 6b]
If the reason is that Wikipedia's local links are incomplete, we can test it: build Kleinberg's model in meaning-space ourselves. Throw away Wikipedia's links. Link every article to its m nearest neighbours by text similarity, which plays the role of the grid, and give it one long-range link with probability proportional to rank to the minus alpha. Then route greedily.
Now the interior optimum appears. With m = 2: 194 clicks with local links only, 99 with a uniformly random long link, 67 at alpha 1.25, back up to 96 at alpha 3. A route that fails within 300 clicks counts as 300; with local links only just 59% of pairs are reached at all, because the 2-nearest-neighbour graph falls apart. Counting successful routes only gives the same optimum: 76, 57, 77.
Liben-Nowell and colleagues showed that for points spread unevenly, the navigable rule is by rank with exponent 1. Our best alpha, 0.75 to 1.25, is close to that.
So Kleinberg's effect is real in meaning-space, but only once the local links are complete. That is our main finding. Pushkar now looks at how people navigate.""",
    ),

    # ------------------------------------------------------------- Pushkar (3)
    dict(
        who="Pushkar", kind="fig",
        kicker="Result 4 · hubs",
        title="People route through broad concepts, shortest paths through long link lists",
        bullets=[
            "*United States* lies on **16.8%** of completed games; the shortest paths for the same games use it in 9.2%.",
            "Human traffic against betweenness: Spearman ρ = 0.82. Against **expected traffic**, betweenness over the games actually played (ours): 0.86.",
            "Over-used by people: Animal, North America, Plant, Agriculture, Chemistry.",
            "Under-used: Argentina, the century pages, List of countries by system of government.",
        ],
        fig="results/figures/08_hubs.png", fig_alt="Observed human traffic against expected traffic, one dot per article",
        notes="""[section 7]
Which articles do people pass through? United States lies on 16.8% of completed games. If every game had taken a shortest path, it would be 9.2%.
To decide whether an article is over-used, we need a fair expectation. Plain betweenness counts shortest paths between all pairs, but people played particular pairs, some more than a thousand times. So we defined expected traffic: betweenness computed over exactly the games that were played. Human traffic correlates with betweenness at 0.82 and with expected traffic at 0.86. Pagerank and in-degree do about as well, 0.86 and 0.85.
The interesting part is which hubs differ. People over-use broad concepts that organise their knowledge: Animal, North America, Plant. They under-use articles that shortest paths exploit because they have very long link lists, but whose topic does not suggest the target: Argentina, the century pages.
In one line: people navigate by meaning, shortest paths by link count.""",
    ),
    dict(
        who="Pushkar", kind="fig",
        kicker="Result 5 · topic drift",
        title="People go out to a general article, then home in on the target",
        bullets=[
            "5-click human paths: the page has **21 links** at the start and **63** after one click, then 57, 53, 46.",
            "Similarity to the target: 0.04, 0.10, 0.19, 0.32, 0.50, 1. Slow at first, fast at the end.",
            "30% of people's first clicks move *away* from the target in meaning (shortest paths 37%, greedy-text 3%).",
            "Greedy-text homes in at once: similarity 0.22 after one click.",
        ],
        fig="results/figures/10_drift_compare.png", fig_alt="Similarity to target and number of links along five-click paths",
        demo=dict(label="Topic drift: people against greedy-text", scene=dict(BT, show="sp,human,text", ov=0, focus="drift")),
        notes="""[section 8]
How does the topic change along a path? We take the 9,327 human paths of exactly 5 clicks and look at each step.
Out: the number of links on the page jumps from 21 at the start to 63 after the first click, then falls. People first go to a general, well-connected article.
In: similarity to the target barely moves at first, 0.04 then 0.10, and rises fastest at the end, 0.32, 0.50, then the target. In 30% of human paths the first click even moves away from the target in meaning, for connectivity. Shortest paths do the same 37% of the time; greedy-text almost never, 3%.
Greedy-text homes in at once: 0.22 after one click, against 0.10 for people. It never deliberately visits a hub.
DEMO (press D): the topic drift chart. Each line is a route, similarity to Telephone after each click.""",
    ),
    dict(
        who="Pushkar", kind="stats",
        kicker="Result 6 · from people to a navigator",
        title="Copying the hub strategy makes the navigator faster",
        stats=[("10.66 → 9.12", "mean clicks, random pairs"), ("6.66 → 5.59", "mean clicks on pairs people completed (people: 5.30)"),
               ("93.6% → 94.6%", "random pairs reached"), ("β = 0.4, γ = 1", "chosen on 2,000 separate development pairs")],
        bullets=[
            "Score of a link = text similarity to the target + β · γ^step · log(1 + out-degree) / log(1 + largest out-degree).",
            "Grid search on 2,000 development pairs, drawn with a different seed from every test set: 14.57 clicks against 16.71 without the bonus (a failure counts as 100).",
            "Surprise: the best bonus does not fade (γ = 1). A page with more links is worth preferring at every step, not only at the start.",
        ],
        notes="""[section 4, with the results of 5a and 5b]
The drift result suggested a navigator: like people, prefer well-connected pages. Text plus hubs adds a bonus to each link's score: beta times gamma to the power of the step, times the log of the linked page's out-degree, scaled so the bonus lies between 0 and beta, the same scale as a cosine similarity. With gamma below 1 the bonus fades with every click, which is what people do.
We chose beta and gamma by grid search on 2,000 development pairs drawn with a different random seed from every test set, so the test numbers are not tuned. The best setting is beta 0.4 and gamma 1: 14.57 clicks against 16.71 without the bonus, counting a failure as 100.
On the test sets it helps everywhere: 10.7 to 9.1 clicks on random pairs, 6.7 to 5.6 on the pairs people completed, close to people's 5.3.
The surprise is gamma = 1: the bonus should not fade. More links on a page means a better chance that one of them leads to the target, at every step.""",
    ),
    dict(
        who="Pushkar", kind="fig",
        kicker="Result 7 · completed and abandoned games",
        title="People give up on hard targets far more often than the navigator fails",
        bullets=[
            "**67%** of games were completed. From 92% when the target is one click away to 17% at six clicks.",
            "On the same games greedy-text arrives in 75% at five clicks and 66% at six.",
            "Targets of abandoned games have a median of **12** incoming links, of completed games 28.",
            "Worst-linked fifth of targets: 46% completed; best-linked fifth: 83%.",
            "About a fifth of abandoned games end without a single click.",
        ],
        fig="results/figures/14_completion.png", fig_alt="Human completion rate and navigator success rate by shortest-path length",
        demo=dict(label="Brain → Telephone: what the 1,004 who gave up did", scene=dict(BT, show="sp,human", ov=0, focus="humans")),
        notes="""[section 11]
So far we used completed games. Of all games, 67% were completed. Completion falls steeply with difficulty: 92% when the target is one click away, 17% at six.
We ran greedy-text on the pair of every game played, completed or abandoned, so that both lines in the figure cover the same games. It arrives in 75% at five clicks and 66% at six. It does not get bored, but it does fail on hard pairs.
What makes a pair hard for people is mainly the target. Targets of abandoned games have a median of 12 incoming links, completed ones 28. In the worst-linked fifth of targets 46% of games are completed, in the best-linked fifth 83%.
Quitting is not always failing: about a fifth of abandoned games end without a single click.
This is why completed-game statistics flatter people.
DEMO (press D): the panel "What people did on this pair" lists completed and abandoned games separately.
That ends my part. Dilksh now looks at the graph itself.""",
    ),

    # -------------------------------------------------------------- Dilksh (4)
    dict(
        who="Dilksh", kind="fig",
        kicker="Result 8 · surprising links",
        title="Text similarity tells you about the next click, and almost nothing beyond",
        bullets=[
            "Mean text similarity of two articles: **0.25** one click apart, 0.09 at two, 0.04 at three, the same as pairs with no path.",
            "The least similar linked pairs are passing mentions: *Henry Moore → Toronto*, *Charlie Chaplin → Davis Cup*.",
            "These are Wikipedia's own long-range links. That is why a random overlay added nothing (result 2).",
            "It also explains greedy's long tail: near the target similarity points the way; far from it, it is noise.",
        ],
        fig="results/figures/11_similarity_by_distance.png", fig_alt="Text similarity against click distance",
        demo=dict(label="Race: Cricket → Black hole (an example from the brief)", scene=dict(tab="race", s="Cricket", t="Black hole", show="sp,text", ov=0)),
        notes="""[section 9]
How well does text similarity predict link distance? Over all pairs of articles: two articles one click apart have a mean similarity of 0.25. Two clicks apart, 0.09. From three clicks on, about 0.04, the same as pairs with no path at all. Meaning tells you about the next click and almost nothing further.
The least similar pairs that are directly linked are passing mentions: Henry Moore links to Toronto, Charlie Chaplin to the Davis Cup. These are Wikipedia's own long-range links, and they explain Kalpit's overlay result: a random overlay adds what Wikipedia already has.
DEMO (press D): Cricket to Black hole, one of the examples in the brief. The shortest path is 3 clicks: Cricket, Argentina, String theory, Black hole. Argentina to String theory is exactly such a passing mention. Greedy-text needs 6 clicks: Cricket, The Ashes, Douglas Adams, Asteroid, Sun, Gravitation, Black hole.""",
    ),
    dict(
        who="Dilksh", kind="fig",
        kicker="Result 9 · topical diameter",
        title="The target's category decides how hard a pair is",
        bullets=[
            "Largest topical diameter: **9 clicks**, IT → Business Studies (e.g. *Scheme programming language → Rio Tinto Group*). Smallest: 4.",
            "Countries are the easiest targets: 2.47 clicks on average from anywhere. IT (3.53) and Science (3.52) are the hardest.",
            "Everything links *to* countries and places; few articles link to a programming language.",
            "Columns of the table differ far more than rows: the target matters more than the start.",
        ],
        fig="results/figures/13_topical_mean_distance.png", fig_alt="Mean clicks between each pair of top-level categories",
        demo=dict(label="Race: Scheme programming language → Rio Tinto Group", scene=dict(tab="race", s="Scheme programming language", t="Rio Tinto Group", show="sp,text,hub", ov=0)),
        notes="""[section 10]
We grouped articles by their top-level category. The topical diameter of two categories is the longest shortest path from one to the other. The largest is 9 clicks, from IT to Business Studies, for example Scheme programming language to Rio Tinto Group. The smallest diameter is 4.
The figure shows mean distances. Columns are targets, rows are starts. The columns differ far more than the rows: how hard a pair is depends mostly on the target. Countries are the easiest targets, 2.47 clicks on average, because everything links to countries and places. IT and Science are the hardest, about 3.5, because few articles link to a programming language. This matches Pushkar's point that targets with few incoming links get abandoned.
DEMO (press D): Scheme programming language to Rio Tinto Group, 9 clicks at best.""",
    ),
    dict(
        who="Dilksh", kind="two",
        kicker="How we know it is right",
        title="Checks, and the limits of what we claim",
        cols=[
            ("Checks", [
                "17 unit tests: our betweenness equals networkx; greedy with a perfect oracle returns shortest paths; the lattice sampler matches the exact distribution; back clicks are parsed correctly.",
                "Our all-pairs distances equal the matrix shipped with the dataset.",
                "The demo's JavaScript navigators pass 160 of 160 checks against the Python ones.",
                "A rerun from a fresh clone reproduced every table except the two node2vec rows, within 0.4 clicks.",
            ]),
            ("Limits", [
                "Players read the page and know the world; navigators see an embedding of each linked article.",
                "Human path lengths come from completed games only.",
                "node2vec has seen the whole graph: a reference, not a competitor.",
                "Overlay links are not part of Wikipedia; every overlay number is shown next to the number without it.",
            ]),
        ],
        notes="""[tests/, sections 1 and 5, README]
How do we know the numbers are right? 17 unit tests on small graphs where the answer is known: our betweenness equals networkx, greedy with a perfect oracle returns shortest paths, the lattice sampler matches the exact distribution, back clicks in the game logs are parsed correctly. Our breadth-first distances are identical to the distance matrix that comes with the dataset. The navigators in the browser demo reproduce the Python routes: 160 of 160 checks. And a rerun from a fresh clone reproduced every table, apart from the two rows that use node2vec, which depends on library versions; they moved by at most 0.4 clicks.
The limits. Players and navigators do not have the same information. Human path lengths come from completed games only. Node2vec has seen the whole graph. Overlay links are not part of Wikipedia, so we always report the result without them next to it.""",
    ),
    dict(
        who="Dilksh", kind="two",
        kicker="Conclusions",
        title="What we found, and what is our own",
        cols=[
            ("What we found", [
                "Wikipedia is a small world (3.2 clicks), and greedy routing on meaning finds short paths with local information only.",
                "People beat plain greedy-text (5.3 against 6.7 clicks); copying their hub strategy closes most of the gap (5.6).",
                "Random long links do not help on Wikipedia, which has them already. Near links in meaning do.",
                "In meaning-space with complete local links, Kleinberg's optimum appears near α = 1.",
                "People go out to hubs, then home in, and give up on targets with few incoming links.",
            ]),
            ("What is our own", [
                "Kleinberg's experiment rebuilt in meaning-space.",
                "Expected traffic: a hub null model over the games actually played.",
                "The text + hubs navigator, designed from the measured human strategy.",
                "A lattice simulator that stores nothing, up to 9 × 10⁸ nodes.",
                "A demo that runs every navigator live in the browser.",
            ]),
        ],
        notes="""To sum up in five sentences. Wikipedia is a small world, and greedy routing on meaning finds short paths using only the links on the current page. People are better than plain greedy routing, and copying their hub strategy closes most of the gap. Random long-range links do not help on Wikipedia, because it already has them; links to near neighbours in meaning do. When we rebuild Kleinberg's model in meaning-space with complete local links, his optimum appears, near alpha 1, as the rank-based theory predicts. And people go out to hubs, then home in, and give up on targets that few articles link to.
What is our own: the meaning-space version of Kleinberg's experiment, the expected-traffic null model, the text plus hubs navigator, a lattice simulator that reaches 9 times 10 to the 8 nodes, and the live demo.""",
    ),

    # ---------------------------------------------------------------- closing
    dict(
        who="All", kind="closing",
        kicker="Thank you",
        title="Questions? Give us two topics and we race them live.",
        cols=[
            ("Tools (declaration)", [
                "**GenAI:** Claude (Anthropic), through Claude Code, to write and refactor code, build the demo and draft the documentation and slides. The group reviewed the design and the interpretation and is responsible for them.",
                "**Libraries:** numpy, scipy, pandas, networkx, matplotlib, scikit-learn, sentence-transformers (all-MiniLM-L6-v2), node2vec, gensim, PyTorch, pytest, jupytext, nbconvert, python-pptx.",
            ]),
            ("Data and reading", [
                "**Data:** Wikispeedia, Stanford SNAP (West, Pineau & Precup, IJCAI 2009; West & Leskovec, WWW 2012).",
                "Kleinberg, STOC 2000 · Easley & Kleinberg, ch. 20 · Liben-Nowell et al., PNAS 2005 · Grover & Leskovec, KDD 2016 · Reimers & Gurevych, EMNLP 2019 · Brandes 2001 · van der Maaten & Hinton, JMLR 2008.",
            ]),
        ],
        demo=dict(label="Play it yourself, or race the audience's pair", scene=dict(tab="race", show="sp,human,text,hub", ov=0)),
        notes="""DILKSH closes; questions go to whoever owns the part.
Thank you. On the slide is what we used: the dataset, the libraries, the papers, and the GenAI tool, which helped us write code, build the demo and draft the documentation; the design and the interpretation are ours.
DEMO (press D): ask the audience for two topics, type them into Start and Target, press Enter, then Space to race. Or let a volunteer play a pair in "Play it yourself" (key 2).""",
    ),
]
