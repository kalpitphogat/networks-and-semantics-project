"""Content of the presentation: one entry per slide.

scripts/04_build_slides.py turns this into docs/slides.html (with the live demo built in, key D)
and docs/slides.pptx (with speaker notes). Numbers come from the executed notebook and from
scripts/05_network_structure.py; the source is given at the top of each slide's notes.

Style: plain topic titles, short factual bullets, one figure per slide. Speakers and demos are
not shown on the slides; they are in the notes ("who", "demo") and in docs/presentation_guide.md.
"""

MEMBERS = {'Lakshya': ('Lakshya Jain', 'BT2024044', '2A78D6'), 'Kalpit': ('Kalpit', 'BT2024093', 'EB6834'), 'Pushkar': ('Pushkar Yadav', 'BT2024153', '1BAF7A'), 'Dilksh': ('Dilksh', 'BT2024253', '6250D6')}
ORDER = ['Lakshya', 'Kalpit', 'Pushkar', 'Dilksh']
PARTS = {'Lakshya': 'The problem and the network', 'Kalpit': 'Network analysis', 'Pushkar': 'Method, results and demo', 'Dilksh': 'Findings, our contribution, limits'}
MINUTES_PER_PART = 6
COURSE = "AIM608 Networks and Semantics I · Mini project 1"
DATE = "IIIT Bangalore · 5 December 2026"

SLIDES = [
    dict(
        who='All',
        kind='title',
        title='Navigating Wikipedia',
        sub='Finding short paths with local information',
        fig='results/figures/15_semantic_map.png',
        notes="""LAKSHYA opens (20 seconds).
SAY: We are Lakshya, Kalpit, Pushkar and Dilksh. Our project is Navigating Wikipedia. Each of us presents one part of about six minutes, in the order on the slide, and each part has one live demo.""",
    ),
    dict(
        who='Lakshya',
        kind='problem',
        title='Problem statement',
        points=[
            ('The game', 'In Wikispeedia you start on one Wikipedia article and must reach a target article by clicking links only.'),
            ('Short paths exist', 'Seen on the whole map, two connected articles are only **3.2 clicks** apart on average.'),
            ('But a player sees one page', 'Only the links on the current page are visible, not the whole map: **local information**.'),
            ('Our question', 'Can short paths be **found** using only the links on the current page, by people and by algorithms?'),
            ('Data (Stanford SNAP)', '4,604 articles · 119,772 links · about 76,000 human games (51,307 finished, 24,846 abandoned).'),
        ],
        example={
            'head': 'Example: Brain → Telephone',
            'routes': [
                ('Shortest path', '3 clicks · needs the whole map', ['Brain', 'Algorithm', 'Computer', 'Telephone']),
                ('Most common human route', '4 clicks · 144 of 1,040 finished games', ['Brain', 'Computer science', 'Information', 'Communication', 'Telephone']),
            ],
            'notes': ['Only **12** of the 1,040 players who finished took the 3-click route through *Algorithm*.',
                      '**1,004** players gave up on this pair.'],
        },
        takeaway='Short paths exist, but finding them with local information is hard: that is the question of this project.',
        notes="""[notebook section 1; demo, pair Brain → Telephone]
SAY: In Wikispeedia you start on one Wikipedia article and have to reach another one by clicking links only.
SAY: If you could see the whole map, two connected articles are only 3.2 clicks apart on average. So short paths exist.
SAY: But a player only sees the page they are on: its links, nothing further ahead. That is local information. Our question: can the short paths be FOUND that way, by people and by algorithms?
SAY: Example on the right, Brain to Telephone. The shortest path is 3 clicks, through Algorithm. The route people took most often is 4 clicks, through Computer science. Only 12 of the 1,040 players who finished found the 3-click route, and 1,004 players gave up.
SAY: Our data, from Stanford: 4,604 articles, about 120,000 links and about 76,000 games that people played.
IF ASKED why so few articles: Wikispeedia uses the 2007 Wikipedia for Schools selection.
IF ASKED what we built: navigators that follow the same rule (they see only the current page), compared with the shortest path and with the human games. Pushkar presents them.""",
    ),
    dict(
        who='Lakshya',
        kind='two',
        title='Network model',
        cols=[('Definition', ['Node: an article (4,604).', 'Directed edge u → v: page u contains a link to v (119,772 edges, unweighted).', 'Node attributes: article text and position in the category tree.', 'Human games: about 76,000 walks on this graph.']), ('Rationale', ['The out-links of a page are exactly what a player can see.', 'Links are one-way; only 22% are reciprocated, so the graph is directed.'])],
        notes="""[notebook section 1; scripts/05_network_structure.py]
SAY: Our network: every article is a node, and there is a directed edge from u to v when the page of u contains a link to v. 4,604 nodes and 119,772 edges, after dropping 110 self-links. Unweighted: a link is either there or not.
SAY: Why this model: it is exactly what a player sees, the list of links on the current page. It must be directed, because a link is one-way; only 22% of links have a link back.
SAY: Each node also carries its text and its place in Wikipedia's category tree; our navigators use these to judge meaning. And the human games are walks on this graph, so we can compare people and algorithms on the same network.""",
    ),
    dict(
        who='Lakshya',
        kind='origins',
        title="Background: Kleinberg's small-world model",
        lead="We use **Kleinberg's small-world model** as the theory behind this project. It grew out of two earlier ideas:",
        steps=[
            ('Milgram', '1967', 'The letter experiment', [
                'Letters had to reach a stranger in Boston, passed from person to person only between acquaintances.',
                'The chains that arrived were short: about **6 steps** ("six degrees of separation").']),
            ('Watts & Strogatz', '1998', 'Why the world is small', [
                'Mostly local, clustered links plus **a few random long-range shortcuts**.',
                'Together: **short paths and high clustering**, a small world.']),
            ('Kleinberg', '2000', 'His question', [
                'Short chains exist, but how can people **find** them when each person knows only their own contacts?']),
        ],
        notes="""[Easley & Kleinberg ch. 20; Watts & Strogatz 1998; Kleinberg 2000]
SAY: The theory we use is Kleinberg's small-world model. It came out of two earlier steps.
SAY: Milgram, 1967: letters could only be passed between people who knew each other, and the ones that reached the stranger in Boston took about six steps. Six degrees of separation.
SAY: Watts and Strogatz, 1998, explained why the world is small: mostly local links, where your friends also know each other, plus a few random long shortcuts. That gives short paths and high clustering at the same time.
SAY: Kleinberg, 2000, noticed that Milgram's people did not just HAVE short chains, they FOUND them, each knowing only their own contacts. In the Watts-Strogatz model the shortcuts are random, so you cannot aim with them. So he asked: how can people find short chains with only local information?
SAY: That is exactly our question for Wikipedia, so his model is our starting point.
IF ASKED what clustering is: two of your friends also know each other; Kalpit measures it for Wikipedia (0.27 against 0.011 in a random graph).""",
    ),
    dict(
        who='Lakshya',
        kind='kmodel',
        title="Kleinberg's model",
        setup=[
            '**Grid:** n × n nodes. Each node links to its **4 neighbours** and has **one long-range link**.',
            '**Task:** get a message from a start node to **one target** among the n² nodes.',
            '**Greedy routing:** each node passes the message to its contact **closest to the target** (grid distance d).',
            '**α (alpha):** decides how far the long-range link usually reaches. Small α: it can go far. Large α: it stays close.',
        ],
        table={
            'head': ['α', 'Near · medium · far links¹', 'Greedy routing', 'Result'],
            'rows': [
                ['α = 0', '≈0% · 2% · 98%', 'big jumps, but cannot aim near the target', 'slow'],
                ['α = 2', '41% · 32% · 27%', 'always a link of about the right size: halves the distance', 'fast: O(log² n)'],
                ['α = 4', '99.6% · 0.4% · 0%', 'no shortcuts: crawls along the grid', 'slow'],
            ],
            'hi': [1],
        },
        footnote='¹ Share of long-range links 1–10, 11–100 and 101–1,000 steps long, on a 1,001 × 1,001 grid.',
        notes="""[notebook section 2; Kleinberg 2000; Easley & Kleinberg ch. 20]
SAY: Kleinberg's model is a grid. Each node knows its four neighbours and has one long-range link. A message must reach one target, and each node only knows its own contacts. Greedy routing: pass the message to the contact closest to the target.
SAY: Alpha decides how long the long links are: the chance of a link to a node at distance d goes like d to the minus alpha.
SAY: The table. Alpha 0: links go anywhere, 98% of them far. Big jumps, but you cannot aim near the target. Slow. Alpha 4: almost every link goes next door. No shortcuts, so the message crawls. Slow. Alpha 2: near, medium and far links are about equally common, so there is always a link of about the right size to halve the distance. Fast: about log squared n steps.
IF ASKED why exactly 2: two things balance. Each far node is less likely, d to the minus alpha. But in two dimensions there are more nodes far away, about 4d at distance d. Multiply them: 4d times d to the minus 2 is 4 over d, and that gives every distance band the same share. So the best alpha equals the dimension of the grid.
IF ASKED why log squared n: about log n halvings of the distance, and each halving needs about log n steps to find a link of the right size.
IF ASKED whether we tested it: yes, we simulated grids up to 30,001 × 30,001 (900 million nodes; each long link is drawn only when the message arrives there). Largest grid: 176 steps at alpha 2, against 988 at alpha 0 and 13,895 at alpha 4. On smaller grids the best alpha is a bit below 2 (1.25 to 1.75) and moves towards 2 as the grid grows.
IF ASKED where the percentages come from: the share of long-range links of each length on a 1,001 × 1,001 grid, computed from the formula.""",
    ),
    dict(
        who='Lakshya',
        kind='demo',
        title='Live demo',
        sub="Kleinberg's small-world lab",
        demo={'label': 'Small-world lab', 'scene': {'tab': 'lattice', 'ln': 30, 'la': 0}, 'do': 'α starts at 0: press Space. Drag α to 4, press Space. Drag α to 2, press Space.'},
        notes="""[demo: Small-world lab]
DO (press D): the lab opens on a 30 × 30 grid with alpha 0. Press Space: big jumps, but aimless. Drag alpha to 4, press Space: it crawls along the grid. Drag alpha to 2, press Space: long jumps first, shorter ones at the end. Press D (or Esc) to come back.
SAY: at alpha 2 there is first a long jump, then shorter and shorter ones: the distance keeps halving.
That ends my part. Kalpit now analyses the Wikipedia network itself.""",
    ),
    dict(
        who='Kalpit',
        kind='degree',
        title='Degree distribution',
        objective='Are Wikipedia hyperlinks distributed uniformly, or are they concentrated around a few highly connected articles?',
        fig='results/figures/16a_degree_ccdf_annotated.png',
        fig_alt='In-degree and out-degree CCDFs of Wikipedia against a random graph of the same size, annotated',
        concept='results/figures/16b_hubs_vs_random_concept.png',
        stats=[('26.01', 'mean in-degree and out-degree'), ('8', 'median in-degree'), ('19', 'median out-degree'),
               ('1,551', 'incoming links to United States'), ('474', 'unreachable articles: no incoming link'),
               ('≈19%', 'of incoming links go to the top 1% of articles')],
        bars=[('Top 1% of articles (46)', 1.0, '1%'), ('Incoming links they receive', 18.7, '19%')],
        caption=['CCDF: fraction of articles having at least k links. Both axes are logarithmic: each step is ×10.',
                 "Random baseline: the same 4,604 nodes and 119,772 directed edges (mean in- and out-degree 26.01), but edges placed at random. Wikipedia's links are written by editors and carry meaning."],
        conclusion='Wikipedia exhibits a heavy-tailed, hub-dominated structure, where a small fraction of articles receive a disproportionately large share of hyperlinks.',
        notes="""[scripts/05_network_structure.py, scripts/07_slide6_figures.py]
SAY: The question on this slide: are Wikipedia's links spread evenly, or concentrated on a few articles? To answer it we compare Wikipedia with a random graph that has exactly the same 4,604 nodes and 119,772 links, so the same mean degree, 26.01, but with the links placed at random.
SAY: The plots show, for each k, the fraction of articles with at least k links. Both axes are logarithmic, so each step is ten times the previous one. Grey, the random graph: it drops off a cliff just after the mean, because every article has about 26 links. Blue, Wikipedia: it keeps going for two more orders of magnitude. That long tail is the highly connected hubs. United States alone has 1,551 incoming links.
SAY: The small diagram on the left is only an illustration, not our data: a hub-dominated network next to a random one with the same number of nodes and links.
SAY: The numbers: the median article has only 8 incoming and 19 outgoing links, far below the mean, because a few hubs pull the mean up. The top 1% of articles, 46 of them, receive about 19% of all incoming links. And 474 articles have no incoming link at all, so nobody can reach them by clicking.
SAY: So Wikipedia is heavy-tailed and hub-dominated. Next: what this means for path lengths, the small-world structure.
IF ASKED if it is a power law: it is heavy-tailed and roughly straight on log-log axes, but we did not fit or test a power law, and with 4,604 nodes we would not claim one.
IF ASKED why the median is so far below the mean: a few articles with hundreds of links raise the mean; the typical article is small.""",
    ),
    dict(
        who='Kalpit',
        kind='smallworld',
        title='Small-world structure',
        objective='Do short paths exist in Wikipedia, and are they easy to discover?',
        concept='results/figures/s7_small_world_concept.png',
        table={'head': ['Metric', 'What it measures', 'Wikipedia', 'Random graph'],
               'rows': [['Mean shortest path', 'average minimum clicks among reachable pairs', '3.20', '2.88'],
                        ['Finite-pair diameter', 'longest finite shortest path', '9', '4'],
                        ['Clustering coefficient', 'how interconnected neighbouring articles are', '0.274', '0.0114'],
                        ['Largest SCC', 'share of articles that can all reach one another', '88%', '100%']],
               'hi': [0, 2]},
        table_note='Both networks: 4,604 nodes and 119,772 directed edges. Paths are measured on the directed graph, over reachable pairs only (87.7% of ordered pairs); clustering on its undirected projection.',
        sw=['Nearly as short paths (3.2 vs 2.9) + 24× higher clustering', '= Small-world structure (Watts & Strogatz, 1998)'],
        bars='results/figures/s7_small_world_bars.png',
        rw={'head': 'Random walk test: 3,000 reachable source–target pairs, at most 100 clicks',
            'stats': [('3.2', 'clicks: average shortest path'), ('2.2%', 'of random walks reach the target')],
            'bar': (2.2, '2.2% reached', '97.8% not reached within 100 clicks'),
            'cue': 'Live demo: Brain → Telephone, the shortest path against a random walk'},
        conclusion='Short paths exist, but discovering them is difficult.',
        conclusion2='This motivates intelligent navigation using network structure and semantic information.',
        demo={'label': 'Shortest path against a random walk', 'scene': {'tab': 'race', 's': 'Brain', 't': 'Telephone', 'ov': 0, 'show': 'sp,rw'}, 'do': 'Point at the shortest path (3 clicks) and the random walk (not reached in 100 clicks).'},
        notes="""[scripts/05_network_structure.py, scripts/08_slide7_figures.py; notebook section 5a]
SAY: The question here: do short paths exist in Wikipedia, and are they easy to find? A small world, in the sense of Watts and Strogatz, has two properties at once: paths about as short as in a random graph, and much higher clustering.
SAY: The picture on the left is only an illustration: groups of articles on one topic are densely linked among themselves, which is high clustering, and a few links between topics act as shortcuts, which keeps paths short.
SAY: The table compares Wikipedia with a random graph that has the same 4,604 nodes and 119,772 links. Mean shortest path, over pairs that can reach each other: 3.20 clicks against 2.88, nearly as short. Clustering: 0.274 against 0.0114, about 24 times higher. Those two highlighted rows together are the small-world signature. The diameter, the longest finite shortest path, is 9 against 4, and 88% of the articles form one strongly connected component in which every article can reach every other.
SAY: But can paths be found without the map? A random walk, clicking a random link each time, reaches the target within 100 clicks for only 2.2% of 3,000 reachable pairs; 97.8% fail. The 3.2 is the average shortest path, not the length of a random walk.
SAY: So short paths exist, but discovering them is difficult. That is why the next parts use network structure and meaning to navigate.
DO (press D): Brain to Telephone. The shortest path is 3 clicks, through Algorithm. The random walk wanders and does not arrive in 100 clicks.
IF ASKED why clustering is computed on the undirected graph: the usual clustering coefficient is defined for undirected graphs; we ignore link direction for it, but use directed links for all paths.
IF ASKED if every pair is 3 clicks apart: no. 3.2 is the average over the 87.7% of ordered pairs that are connected; the longest finite shortest path is 9, and 12% of pairs have no path at all.
IF ASKED which category is hardest to reach: IT and Science targets need about 3.5 clicks on average, countries only 2.5.""",
    ),
    dict(
        who='Kalpit',
        kind='centrality',
        title='Centrality and human navigation',
        objective='Do humans use the same hubs as shortest-path algorithms, or do they prefer semantically meaningful articles?',
        scatter='results/figures/s8_hubs_scatter.png',
        routes='results/figures/s8_routes.png',
        defs=['**Observed traffic:** share of completed human games that pass through an article.',
              '**Expected traffic:** share of the same games that would pass through it if players followed uniformly chosen shortest paths.'],
        us_bars='results/figures/s8_us_bars.png',
        corr_bars='results/figures/s8_corr_bars.png',
        corr_note='Higher correlation means stronger agreement with human traffic rankings.',
        over=['Animal', 'Plant', 'North America'],
        under=['Argentina', '19th and 21st century'],
        sem_note='Humans favour broad, semantically useful concepts; shortest paths only minimise the number of clicks.',
        conclusion='Human navigation reflects both network centrality and semantic understanding.',
        conclusion2='This motivates combining semantic similarity with hub awareness in our navigation algorithms.',
        notes="""[notebook section 7; results/hubs.csv; scripts/09_slide8_figures.py]
SAY: The question: do people pass through the same hub articles that shortest paths use, or do they prefer articles whose meaning helps them?
SAY: Two measures, shown with the small example: observed traffic is the share of completed human games that pass through an article. Expected traffic is the share of the same games that would pass through it if every player had taken a shortest path, chosen uniformly among the shortest ones. In the example the person goes through a broad concept, the shortest path through a shortcut article.
SAY: In the scatter plot each dot is one article: across is expected traffic, up is observed human traffic, both on log scales. On the dashed line people use an article exactly as often as shortest paths would. Above it, people over-use it; below it, they under-use it.
SAY: United States: 16.8% of human games against 9.2% expected, so people use it about 1.8 times as often as expected.
SAY: Over all articles, human traffic ranks articles much like the centrality measures do: Spearman correlation 0.86 with PageRank and with expected traffic, 0.85 with in-degree, 0.82 with betweenness, and only 0.52 with out-degree. A higher value means the rankings agree more; it is agreement, not a prediction or a cause.
SAY: Where they differ: people over-use broad concepts such as Animal, Plant and North America, and under-use Argentina and the century pages, which have many links but whose topic does not point to the target. People choose by meaning; shortest paths only count clicks.
SAY: So human navigation reflects both network centrality and semantic understanding, which is why our text plus hubs navigator combines the two. Next: what happens when the hubs are removed.
IF ASKED why not plain betweenness: it counts all pairs, but people played particular pairs, some over 1,000 times; expected traffic counts only the games that were played.
IF ASKED if people always prefer hubs: no. These are totals over completed games; individual players differ, and some hubs, such as Argentina, are used less than expected.
IF ASKED why the scatter has fewer dots than articles: on log scales only articles with some traffic in both measures can be drawn (3,289 of 4,604).""",
    ),
    dict(
        who='Kalpit',
        kind='robust',
        title='Robustness and community structure',
        left_head='Robustness',
        robust_fig='results/figures/s10_robustness.png',
        results=[('Random 5% removal', '3.2 → 3.2 clicks', 'grey'), ('Targeted 5% removal', '3.2 → 3.9 clicks', 'red'),
                 ('Targeted 20% removal', '3.2 → 5.5 clicks', 'red')],
        left_takeaway='Removing hubs destroys shortcuts and reduces connectivity.',
        right_head='Community structure',
        comm_fig='results/figures/s10_communities.png',
        stats=[('21', 'communities', 'groups found with Louvain'),
               ('0.37', 'modularity', 'many more links inside groups than chance'),
               ('0.24', 'NMI', "weak agreement with Wikipedia's categories")],
        right_takeaway='Hyperlinks group articles by regions and themes, not just subject categories.',
        notes="""[scripts/05_network_structure.py, results/robustness.csv, results/network_structure.json, scripts/10_slide10_figures.py]
SAY (60-90 s): Two questions about the structure. First, robustness: what happens if articles disappear? We remove articles in two ways. Random removal deletes articles chosen at random. Targeted removal deletes the best-connected articles first. Left plot: the share of pairs that can still reach each other. Right plot: the average number of clicks between pairs that are still connected. Random removal barely matters: after removing 5%, paths are still 3.2 clicks. Targeted removal hurts: 3.9 clicks after 5%, 5.5 after 20%, and connected pairs fall from 88% to 72%. So the hubs are the shortcuts. Second, communities: Louvain finds 21 groups of densely linked articles, with modularity 0.37. Each group forms around a hub such as United States, India or Earth, and the groups agree only weakly with Wikipedia's own categories, NMI 0.24. Hyperlinks group articles by regions and themes, not just by subject. That ends my part; Pushkar now shows how our navigators use this network.

RANDOM vs TARGETED REMOVAL: random removal models chance failures: every article is equally likely to go. Targeted removal models an attack on the most important articles: we sort articles by total degree once, at the start, and remove them in that order (the order is not recomputed after each removal). Random removal uses one random order (seed 0).
WHY TOTAL DEGREE (in + out): an article matters for paths in both directions, as a place many paths go into (in-degree) and as a place with many ways out (out-degree). Total degree is the standard, simple choice for a targeted attack (Albert, Jeong and Barabasi, 2000). Betweenness would be another choice; it is slower and gives a similar ordering for the top hubs.
HOW TO READ THE PLOTS: x-axis = percentage of articles removed (0, 1, 2, 5, 10, 20%). Left y-axis = share of ordered pairs of the remaining articles that are still connected by a directed path (87.7% before any removal). Right y-axis = mean shortest path, in clicks, over the remaining pairs that are still connected. Red = hubs first, grey = random. The steeper the red line compared with grey, the more the network depends on its hubs.
LOUVAIN, HOW IT WORKS: start with every article in its own group. Move each article to the neighbouring group that most increases modularity, until no move helps. Then merge each group into a single node and repeat on the smaller network. Stop when nothing improves. We ran the networkx implementation on the undirected version of the graph, default resolution, seed 0.
WHY LOUVAIN: it is fast enough for 120,000 links, it optimises a clear quantity (modularity) that we can report, and it does not need the number of communities in advance. Girvan-Newman recomputes betweenness after every edge removal and is far too slow here. Spectral clustering needs the number of clusters chosen in advance. Label propagation is fast but unstable and optimises no explicit objective. Infomap, which follows the flow of random walks, would be a natural comparison and is future work.
MODULARITY: the fraction of links that fall inside communities minus the fraction expected if links were placed at random while keeping every article's degree. 0 means no community structure; values above about 0.3 are usually taken as clear structure (Newman and Girvan). Ours is 0.37.
NMI (normalised mutual information): how much knowing an article's community tells you about its Wikipedia category, scaled from 0 (independent) to 1 (identical groupings). We compared the 21 communities with each article's first-listed top-level category (16 labels, including Uncategorised). 0.24 = weak agreement.
WHY NMI, NOT ACCURACY OR ARI: accuracy needs each community to correspond to one category, but community numbers are arbitrary labels and there are 21 communities against 16 categories, so there is no one-to-one matching. NMI compares two groupings without any matching and works with different numbers of groups; it is the usual measure in community detection. ARI (adjusted Rand index) would also be valid; we did not compute it.
LIMITATIONS: Louvain is randomised, and we report one run (seed 0); modularity has a resolution limit, so very small communities can be merged into bigger ones; communities are computed on the undirected graph, so link direction is ignored; we named each community after its best-linked article; NMI uses only the first-listed category of each article; robustness uses a fixed removal order and one random draw, and measures structure, not navigation success.
VIVA QUESTIONS: Why does path length grow when hubs go? Because many shortest paths run through hubs; without them paths must go the long way round. Would adaptive removal (recomputing degrees after each step) be worse? Yes, usually even more damaging. Is 0.37 high? It is above the usual 0.3 rule of thumb; we did not compare with a random graph. Does low NMI mean the categories are wrong? No; links and categories capture different things: links follow what articles are about together, categories follow the editors' subject taxonomy.""",
    ),
    dict(
        who='Pushkar',
        kind='table',
        title='Navigation method',
        bullets=['Greedy navigator: follow the unvisited link closest to the target; step back at a dead end.', 'Text + hubs (our variant): adds a bonus for pages with many out-links.', 'Baselines: random walk; reference: shortest path.'],
        table={'head': ['Closeness measure', 'Definition'], 'rows': [['Text', 'cosine similarity of sentence embeddings of the two articles'], ['Links', 'cosine similarity of node2vec embeddings of the link graph'], ['Category', 'distance between the articles in the category tree']]},
        notes="""[notebook sections 3 and 4]
SAY: A navigator standing on a page sees only that page's links, and must decide which one is closest to the target. We tried three ways to judge closeness. Text: similarity of the article texts, from a sentence-transformers model. Links: node2vec embeddings of the graph; this one has seen the whole graph, so it is only a reference. Category: distance in Wikipedia's category tree.
SAY: An embedding turns each article into a list of numbers (384 for text), so that similar articles get similar lists; closeness is the cosine similarity of the two lists.
SAY: The greedy navigator clicks the unvisited link closest to the target. It remembers where it has been, so it never goes round in circles. At a dead end it clicks back, which costs a click, as for a person. It gives up after 100 clicks.
SAY: Text plus hubs is our own: following Kalpit's hub result, it adds a bonus for pages with many links.""",
    ),
    dict(
        who='Pushkar',
        kind='table',
        title='Results on random pairs',
        bullets=['Greedy-text has a median of 6 clicks but a long tail of slow routes.', 'The hub bonus reduces the mean from 10.7 to 9.1 clicks.', 'node2vec is trained on the whole graph and serves only as a reference.'],
        table={'head': ['Method (3,000 random pairs)', 'Reached', 'Mean clicks'], 'rows': [['Shortest path', '100%', '3.2'], ['Greedy: text', '93.6%', '10.7'], ['Greedy: text + hubs', '94.6%', '9.1'], ['Greedy: links (node2vec)', '96.7%', '7.0'], ['Random walk', '2.2%', '49.6']], 'num': True},
        notes="""[notebook sections 5a and 4]
SAY: 3,000 random pairs. The shortest path needs 3.2 clicks, but it needs the whole map. The random walk reaches only 2%.
SAY: Greedy on text reaches 94% of pairs. Usually about 6 clicks (the median), but some routes wander, which pulls the average up to 10.7.
SAY: Adding the hub bonus brings it down to 9.1 clicks. We chose the size of the bonus on 2,000 separate practice pairs, so the test is fair.
IF ASKED why some routes are slow: the navigator wanders among articles that look related but are not near in the graph; on slow routes only about a fifth of the pages are within two clicks of the target.
IF ASKED for the bonus: beta x gamma^step x log(1 + links on the page), scaled to 0 to beta; best beta 0.4, gamma 1.""",
    ),
    dict(
        who='Pushkar',
        kind='fig',
        title='Comparison with human players',
        bullets=['28,706 pairs completed by people: people 5.3 clicks, greedy-text 6.7, text + hubs 5.6.', 'Greedy-text beats the median player on 43% of pairs, ties on 22% and loses on 35%.', 'People read the full page; the navigators see only an embedding of each link.'],
        fig='results/figures/03_navigators_vs_humans.png',
        fig_alt='Success rate and mean clicks of each navigator and of people',
        demo={'label': 'Race: people against the navigators', 'scene': {'tab': 'race', 's': 'Brain', 't': 'Telephone', 'ov': 0, 'show': 'sp,human,text,hub', 'race': 1}, 'do': 'The race starts by itself. Then type two topics from the audience, press Enter, then Space.'},
        notes="""[notebook section 5b]
SAY: Now the 28,706 pairs that people finished. People need 5.3 clicks on average, greedy-text 6.7, and our text plus hubs navigator 5.6, close to people. Greedy-text beats the typical player on 43% of pairs, ties on 22%, loses on 35%.
DO (press D): Brain to Telephone. The race starts by itself: each route moves one click at a time. People finish first in 4 clicks, text plus hubs second in 5, greedy-text third in 7. Then take two topics from the audience: type them, Enter, Space.
IF ASKED if it is fair: not fully. People read the page and know the world; the navigator only has a summary (embedding) of each linked article. And only finished games count for people.""",
    ),
    dict(
        who='Pushkar',
        kind='fig',
        title='Completed and abandoned games',
        bullets=['Only 67% of games were completed; completion falls from 92% to 17% as the target moves from one to six clicks away.', 'On the same games greedy-text still reaches 66% of the hardest pairs.', 'Abandoned games have targets with fewer incoming links (median 12 against 28).'],
        fig='results/figures/14_completion.png',
        fig_alt='Human completion rate and navigator success rate by shortest-path length',
        notes="""[notebook section 11]
SAY: Only 67% of games were finished. The further away the target, the more people give up: 92% finish when it is one click away, 17% when it is six.
SAY: We ran greedy-text on exactly the same games. It also fails more on hard pairs, but much less: it still arrives in 66% at six clicks.
SAY: What makes a pair hard is mostly the target's in-degree, as in Kalpit's part: abandoned games have targets with 12 incoming links (median), finished ones 28. In the worst-linked fifth of targets only 46% of games are finished, in the best-linked fifth 83%.
SAY: Quitting is not always failing: about a fifth of abandoned games end without a single click. Still, statistics from finished games flatter people.
That ends my part. Dilksh now presents what surprised us and our own experiment.""",
    ),
    dict(
        who='Dilksh',
        kind='fig',
        title='How people navigate',
        bullets=['First click: from a page with 21 links to one with 63 (median, 5-click games).', 'Similarity to the target rises slowly at first and quickly near the end.', 'Text similarity is informative only for nearby articles: 0.25 one click apart, 0.04 from three clicks on.'],
        fig='results/figures/10_drift_compare.png',
        fig_alt='Similarity to target and number of links along five-click paths',
        demo={'label': 'Topic drift: people against greedy-text', 'scene': {'tab': 'race', 's': 'Brain', 't': 'Telephone', 'ov': 0, 'show': 'sp,human,text', 'focus': 'drift'}, 'do': 'Point at the Topic drift chart: red (people) rises late, blue (greedy) rises early.'},
        notes="""[notebook sections 8 and 9]
SAY: What surprised us. We followed 9,327 human paths of exactly 5 clicks. Out: the first click goes to a much bigger page, from 21 links to 63. In: similarity to the target stays low at first and rises fast at the end. In 30% of games the first click even moves away from the target in meaning. People trade closeness for connectivity.
SAY: Greedy-text heads straight for the target and never deliberately visits a hub.
SAY: Also: text similarity is 0.25 for directly linked articles, 0.09 two clicks apart, and 0.04 from three clicks on, the same as unrelated articles. Meaning guides the next click, not the whole route.
DO (press D): Brain to Telephone. The chart shows similarity to Telephone after each click.""",
    ),
    dict(
        who='Dilksh',
        kind='fig',
        title='Long-range links on Wikipedia',
        bullets=['We added k extra links per article, chosen with probability ∝ rank^−α by text similarity.', 'k = 8, α = 0 (uniform): 9.9 clicks, the same as without extra links.', 'k = 8, α = 3 (similar articles): 6.0 clicks; 99.5% of routes succeed instead of 93.5%.'],
        fig='results/figures/05_overlay_clicks.png',
        fig_alt='Mean clicks against alpha for extra links by meaning and by click distance',
        notes="""[notebook section 6a]
SAY: Kleinberg says the right shortcuts make greedy routing fast. So we added extra links on top of Wikipedia. Alpha decides how similar the linked articles are: alpha 0 means completely random.
SAY: Without extra links: 9.9 clicks. Random extra links: still 9.9. Links to similar articles: 6.0 clicks, and 99.5% of routes arrive instead of 93.5%.
SAY: Why do random shortcuts not help? Wikipedia already has many long links, passing mentions like Henry Moore linking to Toronto. What a meaning-guided navigator lacks are links to close neighbours.""",
    ),
    dict(
        who='Dilksh',
        kind='fig',
        title="Kleinberg's model in semantic space (our extension)",
        bullets=["Wikipedia's links replaced by each article's m nearest semantic neighbours plus one long-range link.", 'm = 2: 99 clicks at α = 0, 67 at α = 1.25, 96 at α = 3.', 'The optimum lies near α = 1, as predicted for rank-based links (Liben-Nowell et al., 2005).'],
        fig='results/figures/07_semantic_lattice.png',
        fig_alt='Mean clicks against alpha for 2, 4 and 6 local links',
        notes="""[notebook section 6b]
SAY: Our own question: is Kleinberg's effect really absent, or does Wikipedia just lack the short links? We rebuilt his model in meaning-space: no Wikipedia links; each article linked to its 2 nearest neighbours in meaning (that is the "grid"), plus one long link with probability falling with rank.
SAY: Now there is a clear best alpha in the middle: 67 clicks at alpha 1.25, against 99 at alpha 0 and 96 at alpha 3. With 4 or 6 neighbours the best alpha is 0.75.
SAY: For unevenly spread points the theory (Liben-Nowell and others, 2005) says the best exponent of rank is 1. So Kleinberg's effect is real once short links are complete.
SAY: Our other own contributions: expected traffic as a fair baseline for hubs, and the text plus hubs navigator.
IF ASKED how failures count: a route that fails within 300 clicks counts as 300. Counting only routes that arrive gives the same best alpha (57 clicks at 1.25 against 76 and 77).""",
    ),
    dict(
        who='Dilksh',
        kind='two',
        title='Limitations and future work',
        cols=[('Limitations', ['Players and navigators have different information.', 'Human path lengths use completed games only.', 'node2vec is trained on the full graph.', 'A single 2007 snapshot of 4,604 articles.']), ('Future work', ['Learn the navigator from the 51,000 human paths.', 'Use the position of a link on the page.', 'Repeat on the current Wikipedia.', 'Compare the communities with spectral clustering.'])],
        notes="""[tests/; notebook sections 1 and 5]
SAY: Limitations. People and navigators do not see the same information. Human numbers come from finished games only. Node2vec has seen the whole graph. And this is one snapshot of 4,604 articles from 2007.
SAY: Next we would learn the navigator from the 51,000 human paths, use the position of a link on the page, which people clearly use, and test on today's Wikipedia.
SAY: How we checked our numbers: 17 unit tests on small graphs where the answer is known, our distances are identical to the matrix shipped with the dataset, and the demo's navigators reproduce the Python routes in 160 of 160 checks.
IF ASKED about size: English Wikipedia has about 7 million articles, so roughly 1,500 times more.""",
    ),
    dict(
        who='All',
        kind='refs',
        title='Tools and references',
        cols=[('Tools (declaration)', ['**GenAI:** Claude (Anthropic), through Claude Code, to write and refactor code, build the demo and draft the documentation and slides. The group reviewed the design and the interpretation and is responsible for them.', '**Libraries:** numpy, scipy, pandas, networkx, matplotlib, scikit-learn, sentence-transformers (all-MiniLM-L6-v2), node2vec, gensim, PyTorch, pytest, jupytext, nbconvert, python-pptx.']), ('Data and papers', ['**Data:** Wikispeedia, Stanford SNAP (West, Pineau & Precup, IJCAI 2009; West & Leskovec, WWW 2012).', 'Kleinberg, STOC 2000 · Easley & Kleinberg, ch. 20 · Watts & Strogatz, Nature 1998 · Blondel et al. (Louvain), 2008 · Liben-Nowell et al., PNAS 2005 · Grover & Leskovec, KDD 2016 · Reimers & Gurevych, EMNLP 2019 · Brandes 2001.'])],
        notes="""DILKSH: read the GenAI declaration and point to the data and papers. Then move to the last slide.""",
    ),
    dict(
        who='All',
        kind='end',
        title='Thank you',
        sub='Questions',
        demo={'label': "Race the audience's pair", 'scene': {'tab': 'race', 'show': 'sp,human,text,hub', 'ov': 0}, 'do': 'Type the two topics in Start and Target, press Enter, then Space.'},
        notes="""DILKSH closes; questions go to whoever presented that part.
SAY: Thank you. On the slide are the tools, data and papers we used, including the GenAI tool and what we used it for. We are happy to take questions, or to race any two topics you give us.
DO (press D): type the two topics in Start and Target (pick from the suggestions), press Enter, then Space.""",
    ),
]
