"""Content of the presentation: one entry per slide.

scripts/04_build_slides.py turns this into docs/slides.html (with the live demo built in)
and docs/slides.pptx (with speaker notes). Numbers come from the executed notebook
(notebooks/Navigating_Wikipedia.ipynb) and from scripts/05_network_structure.py; the
source is given at the top of each slide's notes.

The order follows the course brief: problem, network setup, network analysis, method and
demo, findings, own contribution, limitations, contributions, tools. 25 minutes: four parts
of about 6 minutes, one live demo each. Kept simple on purpose: one message per slide (the
title), at most three short bullets, one picture; the detail is in the speaker notes.

Markup in text: **bold** and *italic*. A demo has a label (on the slide) and "do": the one
thing to do in the demo, shown in the bar at the top of the live demo.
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
    "Lakshya": "The problem and the network",
    "Kalpit": "Network analysis",
    "Pushkar": "Method, results and demo",
    "Dilksh": "Findings, our contribution, limits",
}
MINUTES_PER_PART = 6

# Who did what, for the contributions slide. The group fills in "did" (the course asks for it).
CONTRIB = {
    "Lakshya": "(to fill in)",
    "Kalpit": "(to fill in)",
    "Pushkar": "(to fill in)",
    "Dilksh": "(to fill in)",
}

BT = {"tab": "race", "s": "Brain", "t": "Telephone", "ov": 0}

SLIDES = [
    # ------------------------------------------------------------------ title
    dict(
        who="All", kind="title",
        kicker="AIM608 Networks and Semantics I · Mini project 1",
        title="Navigating Wikipedia",
        sub="Can you find a short path between two articles when you only see the page you are on?",
        notes="""LAKSHYA opens (20 seconds).
SAY: We are Lakshya, Kalpit, Pushkar and Dilksh. Our project is Navigating Wikipedia. Each of us presents one part of about six minutes, in the order on the slide, and each part has one live demo.""",
    ),

    # ------------------------------------------------------------- Lakshya (1)
    dict(
        who="Lakshya", kind="statsfig",
        kicker="The problem",
        title="Can you find a short path when you only see the current page?",
        stats=[("4,604", "Wikipedia articles"), ("119,772", "links between them"),
               ("3.2", "clicks apart, on average"), ("76,000", "games played by people")],
        bullets=[
            "The game **Wikispeedia**: reach a target article by clicking links only.",
            "Short paths exist. Can they be **found** with local information only?",
        ],
        fig="docs/img/demo_race.png", fig_alt="The demo: routes from Brain to Telephone on a map of all articles",
        notes="""[notebook section 1]
SAY: In Wikispeedia you start on one Wikipedia article and must reach another by clicking links only. Any two connected articles are only 3.2 clicks apart on average, so short paths exist.
SAY: Our question: can they be FOUND when you only see the page you are on? This is the small-world question of Milgram and Kleinberg: short chains exist, but can people or algorithms find them with local information?
SAY: We built navigators that follow the same rule, and compared them with the shortest path and with about 76,000 games people played (51,307 finished, 24,846 abandoned).
IF ASKED why so few articles: Wikispeedia uses the 2007 Wikipedia for Schools selection.""",
    ),
    dict(
        who="Lakshya", kind="two",
        kicker="The network setup",
        title="A node is an article, an edge is a link on its page",
        cols=[
            ("The model", [
                "**Node:** an article (4,604).",
                "**Edge u → v:** page u links to v (119,772; directed, unweighted).",
                "**On each node:** its text and its categories.",
                "**Human games:** 76,000 walks on this graph.",
            ]),
            ("Why this model", [
                "It is exactly what a player sees: the links on the page.",
                "Directed, because links are one-way: only 22% are returned.",
                "Text and categories give a sense of meaning, for the navigators.",
            ]),
        ],
        notes="""[notebook section 1; scripts/05_network_structure.py]
SAY: Our network: every article is a node, and there is a directed edge from u to v when the page of u contains a link to v. 4,604 nodes and 119,772 edges, after dropping 110 self-links. Unweighted: a link is either there or not.
SAY: Why this model: it is exactly what a player sees, the list of links on the current page. It must be directed, because a link is one-way; only 22% of links have a link back.
SAY: Each node also carries its text and its place in Wikipedia's category tree; our navigators use these to judge meaning. And the human games are walks on this graph, so we can compare people and algorithms on the same network.""",
    ),
    dict(
        who="Lakshya", kind="fig",
        kicker="The theory",
        title="Kleinberg: shortcuts help only if they have the right length",
        bullets=[
            "A grid where each node also has **one** long link. Longer links are rarer: P ∝ d^−α.",
            "Pass the message to the contact closest to the target.",
            "Only **α = 2** makes this fast.",
        ],
        fig="docs/img/demo_lab.png", fig_alt="Greedy route on a 30 by 30 lattice at alpha 2",
        demo=dict(label="Small-world lab", scene=dict(tab="lattice", ln=30, la=0),
                  do="Drag α to 0, then 4, then 2. Press Space for a new route each time."),
        notes="""[notebook section 2; Easley & Kleinberg ch. 20]
SAY: The theory behind the project is Kleinberg's small-world model. Nodes on a grid know their neighbours, and each has one long-range link, with probability falling as distance to the minus alpha. A message goes to whoever is closest to the target.
SAY: Alpha 0: long links go anywhere, too random to aim with. Large alpha: all links are short, no shortcuts. Only alpha = 2, the dimension of the grid, gives fast delivery.
DO (press D): alpha starts at 0, press Space: big jumps but aimless. Drag alpha to 4, Space: it crawls along the grid. Drag to 2, Space: long jumps first, short ones at the end. Press D to come back.
IF ASKED why 2: at alpha 2 there is an equal chance of a link at every distance scale, so you can always roughly halve the distance.""",
    ),
    dict(
        who="Lakshya", kind="fig",
        kicker="Our simulation",
        title="Our simulation agrees: fastest near α = 2",
        bullets=[
            "Grids up to 30,001 × 30,001 (9 × 10⁸ nodes).",
            "Largest grid: **176 steps at α = 2**, 988 at α = 0, 13,895 at α = 4.",
        ],
        fig="results/figures/01_kleinberg.png", fig_alt="Delivery time against alpha for six lattice sizes, and the growth exponents",
        notes="""[notebook section 2]
SAY: We simulated this ourselves on grids up to 30,001 by 30,001, which is 900 million nodes. That is too many to store, so our simulator draws each long link only when the route reaches that node.
SAY: Left plot: steps needed against alpha. The valley is at alpha 2: 176 steps, against 988 at alpha 0 and almost 14,000 at alpha 4.
SAY: On smaller grids the best alpha is a bit below 2 (1.25 to 1.75), and it moves towards 2 as the grid grows, as the theory says.
IF ASKED about the right plot: it shows how fast the time grows with grid size; growth is slowest at alpha 2.
That ends my part. Kalpit now analyses the Wikipedia network itself.""",
    ),

    # -------------------------------------------------------------- Kalpit (2)
    dict(
        who="Kalpit", kind="fig",
        kicker="Network analysis · degrees",
        title="A few hub articles collect a large share of the links",
        bullets=[
            "The top 1% of articles receive **19%** of all links. *United States*: 1,551.",
            "A typical article has 8 links in and 19 out. A random graph has no such hubs.",
            "474 articles (10%) have **no incoming link**: nobody can click their way there.",
        ],
        fig="results/figures/16_degree_distribution.png", fig_alt="In-degree and out-degree distributions against a random graph",
        notes="""[scripts/05_network_structure.py]
SAY: First the degree distribution. The plot shows, for each k, the share of articles with at least k links, on log-log axes. Blue is Wikipedia, grey a random graph with the same number of nodes and edges.
SAY: In the random graph nobody has more than 45 incoming links. Wikipedia has a heavy tail: the top 1%, 46 articles, receive 19% of all links. United States alone has 1,551 incoming links. These hubs are mostly countries, regions and World War II.
SAY: The median article has only 8 incoming and 19 outgoing links. And 474 articles, 10%, have no incoming link at all: they cannot be reached. That is why 12% of pairs have no path.
IF ASKED if it is a power law: the tail is heavy and roughly straight on log-log axes, but we did not fit or test a power law, and with 4,604 nodes we would not claim one.""",
    ),
    dict(
        who="Kalpit", kind="stats",
        kicker="Network analysis · paths and clustering",
        title="Wikipedia is a small world: short paths and much clustering",
        stats=[("3.2", "mean shortest path (random graph: 2.9)"), ("9", "diameter, in clicks (random graph: 4)"),
               ("0.27", "clustering (random graph: 0.01)"), ("88%", "of articles in one strongly connected core")],
        bullets=[
            "Paths are almost as short as in a random graph, but neighbours are 24 times more often linked: a small world.",
            "A **random walk** almost never finds these paths: 2% of pairs within 100 clicks.",
        ],
        demo=dict(label="Shortest path against a random walk", scene=dict(BT, show="sp,rw"),
                  do="Point at the shortest path (3 clicks) and the random walk (not reached in 100 clicks)."),
        notes="""[scripts/05_network_structure.py; notebook sections 1 and 5a]
SAY: Paths. Between two connected articles the shortest path is 3.2 clicks on average, the longest (the diameter) 9.
SAY: Compared with a random graph of the same size, paths are almost as short (2.9) but the clustering coefficient is 0.27 instead of 0.01: two articles linked to the same article are often linked to each other. Short paths plus high clustering is the Watts-Strogatz small world.
SAY: Short paths exist, but a random walk does not find them: it reaches the target in only 2% of pairs within 100 clicks.
DO (press D): Brain to Telephone. The shortest path is 3 clicks, through Algorithm. The random walk wanders and does not arrive in 100 clicks.
IF ASKED about connectivity: 88% of ordered pairs are connected, and 88% of the articles form one strongly connected core.
IF ASKED which category is hardest to reach: IT and Science targets need about 3.5 clicks on average, countries only 2.5, because almost everything links to a country.""",
    ),
    dict(
        who="Kalpit", kind="fig",
        kicker="Network analysis · centrality",
        title="People pass through central hubs even more than shortest paths do",
        bullets=[
            "*United States* is on **16.8%** of human games (shortest paths: 9.2%).",
            "Human traffic follows centrality: ρ = 0.86 with PageRank and with our **expected traffic**.",
            "People over-use broad topics: *Animal*, *Plant*, *North America*.",
        ],
        fig="results/figures/08_hubs.png", fig_alt="Observed human traffic against expected traffic, one dot per article",
        notes="""[notebook section 7]
SAY: Which articles are central, and do people use them? United States lies on 16.8% of finished games; if everyone had taken a shortest path, it would be 9.2%.
SAY: Human traffic per article follows centrality: Spearman correlation 0.86 with PageRank and with expected traffic.
SAY: Expected traffic is our own measure: betweenness counted only over the games that were actually played. Each dot is an article: across, expected traffic; up, real human traffic. Dots above the line are over-used.
SAY: People over-use broad topics that organise knowledge: Animal, Plant, North America. They under-use pages like Argentina or the century pages, which have many links but whose topic does not suggest the target.
IF ASKED why not plain betweenness: it counts all pairs, but people played some pairs over a thousand times. Correlations: 0.82 betweenness, 0.86 PageRank, 0.85 in-degree, 0.86 expected traffic.""",
    ),
    dict(
        who="Kalpit", kind="fig",
        kicker="Network analysis · robustness and communities",
        title="Hubs hold the network together",
        bullets=[
            "Remove the best-connected 5%: mean path 3.2 → **3.9** clicks. Remove a random 5%: 3.2.",
            "21 Louvain communities (modularity 0.37), each around a hub: *United States*, *India*, *Earth*, *Internet*.",
            "Communities follow regions and themes more than Wikipedia's categories.",
        ],
        fig="results/figures/18_robustness.png", fig_alt="Connectivity and path length when articles are removed, hubs first or at random",
        notes="""[scripts/05_network_structure.py]
SAY: Robustness. We removed articles, either the best-connected first or at random, and measured what is left. Removing a random 5% keeps the mean path at 3.2 clicks; removing the best-connected 5% raises it to 3.9, and 20% to 5.5. Wikipedia survives random failures but not the loss of its hubs.
SAY: Communities. Louvain finds 21 communities with modularity 0.37. Each is built around a hub: United States, India, the United Kingdom, France, Earth, the Internet. They agree only weakly with Wikipedia's own top-level categories (normalised mutual information 0.24): a community mixes the geography, history and people of one region.
IF ASKED why hubs matter so much: degree assortativity is negative (-0.12), so hubs link mostly to small articles and act as shortcuts. With 20% of hubs removed, connected pairs fall from 88% to 72%.
That ends my part. Pushkar now shows how our navigators use this network.""",
    ),

    # ------------------------------------------------------------- Pushkar (3)
    dict(
        who="Pushkar", kind="table",
        kicker="The method",
        title="Our navigators judge which link is closest to the target",
        table=dict(head=["Closeness by", "What it means"],
                   rows=[["Text", "how similar the two articles' texts are (sentence embeddings)"],
                         ["Links", "how close they sit in the link graph (node2vec embeddings)"],
                         ["Category", "how far apart they are in Wikipedia's categories"]]),
        bullets=[
            "**Greedy:** click the link closest to the target; at a dead end, go back.",
            "**Text + hubs** (ours): also prefer pages with many links.",
            "Compared with a **random walk** and the **shortest path**.",
        ],
        notes="""[notebook sections 3 and 4]
SAY: A navigator standing on a page sees only that page's links, and must decide which one is closest to the target. We tried three ways to judge closeness. Text: similarity of the article texts, from a sentence-transformers model. Links: node2vec embeddings of the graph; this one has seen the whole graph, so it is only a reference. Category: distance in Wikipedia's category tree.
SAY: An embedding turns each article into a list of numbers (384 for text), so that similar articles get similar lists; closeness is the cosine similarity of the two lists.
SAY: The greedy navigator clicks the unvisited link closest to the target. It remembers where it has been, so it never goes round in circles. At a dead end it clicks back, which costs a click, as for a person. It gives up after 100 clicks.
SAY: Text plus hubs is our own: following Kalpit's hub result, it adds a bonus for pages with many links.""",
    ),
    dict(
        who="Pushkar", kind="table",
        kicker="Result",
        title="Random clicking fails. Following meaning works.",
        table=dict(head=["3,000 random pairs", "reached", "clicks"],
                   rows=[["Shortest path", "100%", "3.2"],
                         ["Greedy: text", "93.6%", "10.7"],
                         ["Greedy: text + hubs", "94.6%", "9.1"],
                         ["Greedy: links (node2vec)", "96.7%", "7.0"],
                         ["Random walk", "2.2%", "49.6"]],
                   hi=[1, 2]),
        bullets=[
            "Greedy-text usually needs about **6 clicks**, sometimes many more.",
            "The hub bonus helps: 10.7 → **9.1** clicks.",
        ],
        notes="""[notebook sections 5a and 4]
SAY: 3,000 random pairs. The shortest path needs 3.2 clicks, but it needs the whole map. The random walk reaches only 2%.
SAY: Greedy on text reaches 94% of pairs. Usually about 6 clicks (the median), but some routes wander, which pulls the average up to 10.7.
SAY: Adding the hub bonus brings it down to 9.1 clicks. We chose the size of the bonus on 2,000 separate practice pairs, so the test is fair.
IF ASKED why some routes are slow: the navigator wanders among articles that look related but are not near in the graph; on slow routes only about a fifth of the pages are within two clicks of the target.
IF ASKED for the bonus: beta x gamma^step x log(1 + links on the page), scaled to 0 to beta; best beta 0.4, gamma 1.""",
    ),
    dict(
        who="Pushkar", kind="fig",
        kicker="Result and demo",
        title="People are a little better than our navigator",
        bullets=[
            "People: **5.3 clicks**. Greedy-text: 6.7. Text + hubs: **5.6**.",
            "Greedy-text beats the typical person on 43% of pairs.",
        ],
        fig="results/figures/03_navigators_vs_humans.png", fig_alt="Success rate and mean clicks of each navigator and of people",
        demo=dict(label="Race: people against the navigators", scene=dict(BT, show="sp,human,text,hub", race=1),
                  do="The race starts by itself. Then type two topics from the audience, press Enter, then Space."),
        notes="""[notebook section 5b]
SAY: Now the 28,706 pairs that people finished. People need 5.3 clicks on average, greedy-text 6.7, and our text plus hubs navigator 5.6, close to people. Greedy-text beats the typical player on 43% of pairs, ties on 22%, loses on 35%.
DO (press D): Brain to Telephone. The race starts by itself: each route moves one click at a time. People finish first in 4 clicks, text plus hubs second in 5, greedy-text third in 7. Then take two topics from the audience: type them, Enter, Space.
IF ASKED if it is fair: not fully. People read the page and know the world; the navigator only has a summary (embedding) of each linked article. And only finished games count for people.""",
    ),
    dict(
        who="Pushkar", kind="fig",
        kicker="Result",
        title="People give up on hard targets",
        bullets=[
            "Only **67%** of games were finished.",
            "Hardest pairs: 17% of people finish; greedy-text arrives in 66%.",
            "Targets with few incoming links are abandoned most.",
        ],
        fig="results/figures/14_completion.png", fig_alt="Human completion rate and navigator success rate by shortest-path length",
        notes="""[notebook section 11]
SAY: Only 67% of games were finished. The further away the target, the more people give up: 92% finish when it is one click away, 17% when it is six.
SAY: We ran greedy-text on exactly the same games. It also fails more on hard pairs, but much less: it still arrives in 66% at six clicks.
SAY: What makes a pair hard is mostly the target's in-degree, as in Kalpit's part: abandoned games have targets with 12 incoming links (median), finished ones 28. In the worst-linked fifth of targets only 46% of games are finished, in the best-linked fifth 83%.
SAY: Quitting is not always failing: about a fifth of abandoned games end without a single click. Still, statistics from finished games flatter people.
That ends my part. Dilksh now presents what surprised us and our own experiment.""",
    ),

    # -------------------------------------------------------------- Dilksh (4)
    dict(
        who="Dilksh", kind="fig",
        kicker="Finding",
        title="People go out to a hub, then home in. The navigator heads straight in.",
        bullets=[
            "First click: from a page with 21 links to one with **63**.",
            "Closeness to the target rises slowly, then fast at the end.",
            "Meaning predicts the next click, not much further (similarity 0.25 → 0.04).",
        ],
        fig="results/figures/10_drift_compare.png", fig_alt="Similarity to target and number of links along five-click paths",
        demo=dict(label="Topic drift: people against greedy-text", scene=dict(BT, show="sp,human,text", focus="drift"),
                  do="Point at the Topic drift chart: red (people) rises late, blue (greedy) rises early."),
        notes="""[notebook sections 8 and 9]
SAY: What surprised us. We followed 9,327 human paths of exactly 5 clicks. Out: the first click goes to a much bigger page, from 21 links to 63. In: similarity to the target stays low at first and rises fast at the end. In 30% of games the first click even moves away from the target in meaning. People trade closeness for connectivity.
SAY: Greedy-text heads straight for the target and never deliberately visits a hub.
SAY: Also: text similarity is 0.25 for directly linked articles, 0.09 two clicks apart, and 0.04 from three clicks on, the same as unrelated articles. Meaning guides the next click, not the whole route.
DO (press D): Brain to Telephone. The chart shows similarity to Telephone after each click.""",
    ),
    dict(
        who="Dilksh", kind="fig",
        kicker="Finding",
        title="Random shortcuts don't help. Shortcuts to similar articles do.",
        bullets=[
            "We added 8 extra links per article.",
            "Random extra links (α = 0): 9.9 clicks, **no change**.",
            "Links to similar articles (α = 3): **6.0 clicks**.",
        ],
        fig="results/figures/05_overlay_clicks.png", fig_alt="Mean clicks against alpha for extra links by meaning and by click distance",
        notes="""[notebook section 6a]
SAY: Kleinberg says the right shortcuts make greedy routing fast. So we added extra links on top of Wikipedia. Alpha decides how similar the linked articles are: alpha 0 means completely random.
SAY: Without extra links: 9.9 clicks. Random extra links: still 9.9. Links to similar articles: 6.0 clicks, and 99.5% of routes arrive instead of 93.5%.
SAY: Why do random shortcuts not help? Wikipedia already has many long links, passing mentions like Henry Moore linking to Toronto. What a meaning-guided navigator lacks are links to close neighbours.""",
    ),
    dict(
        who="Dilksh", kind="fig",
        kicker="Our own contribution",
        title="Kleinberg's effect does appear in a space of meaning",
        bullets=[
            "Each article linked only to its nearest neighbours in meaning, plus one long link.",
            "Fastest near **α = 1.25** (67 clicks); slower at α = 0 (99) and α = 3 (96).",
            "Theory for this kind of space predicts α = 1.",
        ],
        fig="results/figures/07_semantic_lattice.png", fig_alt="Mean clicks against alpha for 2, 4 and 6 local links",
        notes="""[notebook section 6b]
SAY: Our own question: is Kleinberg's effect really absent, or does Wikipedia just lack the short links? We rebuilt his model in meaning-space: no Wikipedia links; each article linked to its 2 nearest neighbours in meaning (that is the "grid"), plus one long link with probability falling with rank.
SAY: Now there is a clear best alpha in the middle: 67 clicks at alpha 1.25, against 99 at alpha 0 and 96 at alpha 3. With 4 or 6 neighbours the best alpha is 0.75.
SAY: For unevenly spread points the theory (Liben-Nowell and others, 2005) says the best exponent of rank is 1. So Kleinberg's effect is real once short links are complete.
SAY: Our other own contributions: expected traffic as a fair baseline for hubs, and the text plus hubs navigator.
IF ASKED how failures count: a route that fails within 300 clicks counts as 300. Counting only routes that arrive gives the same best alpha (57 clicks at 1.25 against 76 and 77).""",
    ),
    dict(
        who="Dilksh", kind="two",
        kicker="Limitations and next steps",
        title="What we would do next",
        cols=[
            ("Limitations", [
                "People read the whole page; navigators only see a summary of each link.",
                "Human numbers use finished games only.",
                "node2vec has seen the whole graph, so it is only a reference.",
                "One 2007 snapshot of 4,604 articles.",
            ]),
            ("Next", [
                "Learn the navigator from human paths instead of hand-tuning it.",
                "Use where a link sits on the page, as people do.",
                "Repeat on today's Wikipedia, which is over 1,000 times larger.",
                "Compare our communities with spectral (Laplacian) clustering.",
            ]),
        ],
        notes="""[tests/; notebook sections 1 and 5]
SAY: Limitations. People and navigators do not see the same information. Human numbers come from finished games only. Node2vec has seen the whole graph. And this is one snapshot of 4,604 articles from 2007.
SAY: Next we would learn the navigator from the 51,000 human paths, use the position of a link on the page, which people clearly use, and test on today's Wikipedia.
SAY: How we checked our numbers: 17 unit tests on small graphs where the answer is known, our distances are identical to the matrix shipped with the dataset, and the demo's navigators reproduce the Python routes in 160 of 160 checks.
IF ASKED about size: English Wikipedia has about 7 million articles, so roughly 1,500 times more.""",
    ),

    # ------------------------------------------------------- contributions
    dict(
        who="All", kind="contrib",
        kicker="Contributions",
        title="Who did what, and who presents which part",
        notes="""DILKSH (20 seconds): read the table. Each of us answers questions on our own part; the professor may ask anyone about any part.""",
    ),

    # ---------------------------------------------------------------- closing
    dict(
        who="All", kind="closing",
        kicker="Tools and citations",
        title="Thank you. Questions?",
        cols=[
            ("Tools (declaration)", [
                "**GenAI:** Claude (Anthropic), through Claude Code, to write and refactor code, build the demo and draft the documentation and slides. The group reviewed the design and the interpretation and is responsible for them.",
                "**Libraries:** numpy, scipy, pandas, networkx, matplotlib, scikit-learn, sentence-transformers (all-MiniLM-L6-v2), node2vec, gensim, PyTorch, pytest, jupytext, nbconvert, python-pptx.",
            ]),
            ("Data and papers", [
                "**Data:** Wikispeedia, Stanford SNAP (West, Pineau & Precup, IJCAI 2009; West & Leskovec, WWW 2012).",
                "Kleinberg, STOC 2000 · Easley & Kleinberg, ch. 20 · Watts & Strogatz, Nature 1998 · Blondel et al. (Louvain), 2008 · Liben-Nowell et al., PNAS 2005 · Grover & Leskovec, KDD 2016 · Reimers & Gurevych, EMNLP 2019 · Brandes 2001.",
            ]),
        ],
        demo=dict(label="Race the audience's pair", scene=dict(tab="race", show="sp,human,text,hub", ov=0),
                  do="Type the two topics in Start and Target, press Enter, then Space."),
        notes="""DILKSH closes; questions go to whoever presented that part.
SAY: Thank you. On the slide are the tools, data and papers we used, including the GenAI tool and what we used it for. We are happy to take questions, or to race any two topics you give us.
DO (press D): type the two topics in Start and Target (pick from the suggestions), press Enter, then Space.""",
    ),
]
