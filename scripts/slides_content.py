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
        notes="""Good afternoon everyone. Our project is called Navigating Wikipedia. I'm Lakshya, and with me are Kalpit, Pushkar and Dilksh. Each of us will present one part, with a short live demo in each. I'll start with the problem and the theory behind our project.""",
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

So let's start with the problem. There's a game called Wikispeedia. You start on one Wikipedia article, and you have to reach a target article only by clicking links.

As you can see here, if you could see the whole map of Wikipedia, any two connected articles are only about 3.2 clicks apart. So short paths do exist.

But when you actually play, you only see the links on the page you're on. You can't see the whole map. This is called local information.

So our question is: can these short paths actually be found using only the links on the current page, both by people and by algorithms?

Take the example on the right, Brain to Telephone. The shortest path is just 3 clicks, through Algorithm. But the most common route people took was 4 clicks, through Computer science. Out of 1,040 players who finished, only 12 found the 3-click route, and 1,004 players gave up. So the short path is there, but finding it is hard.

Our data comes from Stanford: 4,604 articles, about 120,000 links, and about 76,000 games played by real people.

IF ASKED why so few articles: Wikispeedia uses the 2007 Wikipedia for Schools selection.
IF ASKED what we built: navigators that follow the same rule (they see only the current page), compared with the shortest path and with the human games. Pushkar presents them.""",
    ),
    dict(
        who='Lakshya',
        kind='two',
        title='Network model',
        cols=[('Definition', ['Node: an article (4,604).', 'Directed edge u → v: page u contains a link to v (119,772 edges, unweighted).', 'Node attributes: article text and position in the category tree.', 'Human games: about 76,000 walks on this graph.']), ('Rationale', ['The out-links of a page are exactly what a player can see.', 'Links are one-way; only 22% are reciprocated, so the graph is directed.'])],
        notes="""[notebook section 1; scripts/05_network_structure.py]

Next, how we turned Wikipedia into a network.

Each article is a node, and every link from one page to another is an edge. So we have 4,604 nodes and 119,772 edges.

The network is directed, because links go one way. If page A links to page B, page B doesn't have to link back. In fact, only 22% of links go both ways. It's also unweighted, because every click counts the same.

Each node also stores the article's text and its category, and the human games are just walks on this network.

We chose this model because the links on a page are exactly what a player sees, so the network matches the game.""",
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

The theory we use is Kleinberg's small-world model. Let me quickly show where it comes from.

First, Milgram in 1967. People had to pass a letter to a stranger in Boston, but only through people they knew personally. The letters that arrived took only about 6 steps. That's where "six degrees of separation" comes from.

Then Watts and Strogatz in 1998 explained why the world is small. Most of our links are local, but a few random long-distance shortcuts make all the paths short. So you get short paths and tight groups at the same time. That's a small world.

Then Kleinberg in 2000 noticed something more. Milgram's people didn't just have short chains, they found them, knowing only their own friends. So he asked: how can people find these short paths using only local information? And that's exactly our question for Wikipedia.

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

So here's Kleinberg's model. We take a grid. Each node is connected to its 4 neighbours, and it also has one long-range link.

The task is to get a message from a start node to one target. Each node uses greedy routing, which means it passes the message to whichever contact is closest to the target.

The key part is alpha. Alpha decides how far the long-range link usually reaches. With a small alpha it can go far, and with a large alpha it stays close.

As you can see in the table, at alpha 0, 98% of the links go far. You get big jumps, but you can't aim them near the target, so it's slow. At alpha 4, almost all links go next door. There are no shortcuts, so the message just crawls, and that's slow too.

But at alpha 2, near, medium and far links are almost equally common. So at every stage there's a link of about the right size, and the distance keeps getting cut in half. That's why it's the fastest.

Now, where does log squared n come from? To get from the start to the target, we keep halving the distance, and that takes about log n halvings. For each halving, we need to find a node whose long link is the right size, and that takes about log n steps. So log n halvings times log n steps each gives us log squared n. And log squared n grows very slowly, so even on a huge grid the message arrives quickly.

And why exactly 2? Two things balance each other. First, each far node is less likely to get a link. If a node is 10 times further away, alpha 2 makes it 100 times less likely. Second, on a grid there are more nodes far away. If you go 10 times further, the area grows like a square, so there are about 100 times more nodes. So 100 times less likely, but 100 times more nodes, and they cancel out. That's why every distance gets an equal share, and that only happens at alpha 2, because the grid is two-dimensional.

IF ASKED why exactly 2: two things balance. Each far node is less likely, d to the minus alpha. But in two dimensions there are more nodes far away, about 4d at distance d. Multiply them: 4d times d to the minus 2 is 4 over d, and that gives every distance band the same share. So the best alpha equals the dimension of the grid.
IF ASKED why log squared n: about log n halvings of the distance, and each halving needs about log n steps to find a link of the right size.
IF ASKED whether we tested it: yes, we simulated grids up to 30,001 × 30,001 (900 million nodes; each long link is drawn only when the message arrives there). Largest grid: 176 steps at alpha 2, against 988 at alpha 0 and 13,895 at alpha 4. On smaller grids the best alpha is a bit below 2 (1.25 to 1.75) and moves towards 2 as the grid grows.
IF ASKED where the percentages come from: the share of long-range links of each length on a 1,001 × 1,001 grid, computed from the formula."""
    ),
    dict(
        who='Lakshya',
        kind='demo',
        title='Live demo',
        sub="Kleinberg's small-world lab",
        demo={'label': 'Small-world lab', 'scene': {'tab': 'lattice', 'ln': 30, 'la': 0}, 'do': 'α starts at 0: press Space. Drag α to 4, press Space. Drag α to 2, press Space.'},
        notes="""[demo: Small-world lab]

Let me show you this live.

Here we have a 30 by 30 grid, and alpha is set to 0. The blue line shows normal steps, and the orange curves are long-range jumps. Let me route a message. As you can see, there are big jumps, but they land in random places, so it still has to walk a lot at the end.

Now I'll move alpha to 4. Here you can see there's almost no orange. There are no shortcuts, so it just walks along the grid step by step.

Now alpha 2. Here it takes a long jump first, then shorter ones, and then a few steps at the end. The distance keeps getting halved, and that's why it's the fastest.

That ends my part. Now Kalpit will analyse the Wikipedia network itself

DO (press D): the lab opens on a 30 × 30 grid with alpha 0. Press Space: big jumps, but aimless. Drag alpha to 4, press Space: it crawls along the grid. Drag alpha to 2, press Space: long jumps first, shorter ones at the end. Press D (or Esc) to come back.""",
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

Now that we have seen the motivation behind the project, I will explain the structure of the Wikipedia network and how that structure influences navigation.

We first analysed the degree distribution of the network.

Since Wikipedia is represented as a directed graph, each article has an in-degree and an out-degree. In-degree is the number of hyperlinks pointing towards an article, whereas out-degree is the number of hyperlinks present on that article.

Our network contains 4,604 articles and 119,772 directed links, giving an average degree of approximately 26 in each direction.

However, the median in-degree is only 8 and the median out-degree is 19. This difference between the mean and median indicates that a few highly connected articles are pulling the average upwards.

To understand this distribution, we plotted the CCDF, or Complementary Cumulative Distribution Function, which tells us the fraction of articles having at least a particular number of links.

We chose CCDF with logarithmic axes because it makes highly skewed distributions and rare, highly connected articles easier to visualise.

For comparison, we generated a random graph with exactly the same number of nodes and edges, but with hyperlinks placed randomly.

The random graph has degrees concentrated around the average, whereas Wikipedia exhibits a heavy-tailed distribution, meaning that most articles have relatively few connections, while a small number have exceptionally many.

The top 1% of articles receive approximately 19% of all incoming links. United States alone receives 1,551 incoming links.

We also found that 474 articles have no incoming links, making them unreachable from other articles.

These highly connected articles are called hubs, and they are important because they can provide shortcuts between different topics.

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

Next, we investigated whether Wikipedia exhibits small-world properties.

A small-world network has two important characteristics: short average distances between nodes and high local clustering.

To investigate this, we compared Wikipedia with a random graph containing exactly the same number of nodes and edges.

The first metric is mean shortest-path length, which represents the average minimum number of clicks required to reach one article from another, considering only reachable pairs.

In Wikipedia, this is 3.2 clicks, compared with 2.9 in the random graph.

We also measured diameter, which represents the longest shortest path among reachable pairs. Wikipedia has a diameter of 9, compared with 4 for the random graph.

The next metric is the clustering coefficient, which measures how interconnected the neighbours of an article are.

For example, if Cricket is connected to IPL, Batsman and World Cup, clustering measures whether these neighbouring articles are also connected to one another.

We calculate clustering on the undirected version of the graph because we are interested in local interconnectedness, regardless of hyperlink direction.

The clustering coefficient of Wikipedia is 0.274, compared with 0.0114 for the random graph, making it approximately 24 times higher.

This combination of short paths and high clustering indicates small-world structure.

We also identified a strongly connected component containing approximately 88% of all articles. A strongly connected component is a group of articles where every article can reach every other article by following directed hyperlinks.

However, an interesting question is whether these short paths are actually easy to find.

To investigate this, we used a random walk, which simply selects an outgoing hyperlink at random without considering the meaning or location of the target.

Even though short paths exist, our random walk reaches the target within 100 clicks for only 2.2% of the 3,000 reachable random pairs.

DO: Open demo using D.

For example, when navigating from Brain to Telephone, the shortest path requires only three clicks, through Algorithm and Computer.

In contrast, the random walk fails even after 100 clicks.

This demonstrates the difference between the existence of short paths and our ability to discover them.

DO: Close demo using Esc.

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

We then investigated whether humans actually use these central articles during navigation.

Centrality measures the importance of a node within a network. However, importance can be measured in different ways.

In-degree measures how many articles link to a particular article.

Betweenness centrality measures how frequently an article lies on the shortest paths between other articles, indicating its importance as an intermediate bridge.

PageRank measures the importance of an article by considering not only the number of incoming links but also the importance of the articles providing those links.

We compared these centrality measures with actual human traffic, which represents the number of completed Wikispeedia games that pass through an article, excluding the starting and target articles.

However, traditional betweenness treats all source-target pairs equally, whereas players encounter some pairs much more frequently than others.

To address this, we introduced expected traffic, which measures how much traffic an article would receive if players played the same games but followed shortest paths, accounting for all equally short routes.

In this scatter plot, each dot represents an article. The horizontal axis represents expected traffic, while the vertical axis represents actual human traffic.

The diagonal represents equal observed and expected traffic. Articles above the diagonal are used more frequently by humans than shortest paths would predict, whereas articles below it are used less frequently.

For example, United States appears in 16.8% of completed games, compared with an expected 9.2%.

To measure the relationship between centrality and human traffic, we used Spearman rank correlation.

We chose Spearman instead of Pearson because our distributions are highly skewed, with a few extremely popular hubs. Spearman compares the rankings of articles rather than requiring a linear relationship between their numerical values.

We obtained a Spearman correlation of approximately 0.86 for both PageRank and expected traffic, indicating strong agreement between the rankings.

However, humans particularly favour broad concepts such as Animal and Plant, whereas shortest paths sometimes use less intuitive articles, such as Argentina or century pages.

This suggests that humans navigate using both network structure and semantic understanding, while shortest-path algorithms only minimise the number of clicks.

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

Finally, we investigated how important these hubs are for maintaining the network.

Robustness refers to the ability of a network to maintain its connectivity and functionality when some of its nodes are removed.

We performed two experiments: random article removal and targeted article removal.

In targeted removal, we rank articles according to their total degree, which is the sum of their incoming and outgoing links, and remove the most connected articles first.

In the left graph, we measure connectivity, which represents the percentage of remaining article pairs between which a directed path still exists.

In the right graph, we measure the average shortest-path length among those reachable pairs.

Random removal of articles has very little effect on the average shortest-path length.

However, removing the most connected 5% increases it from 3.2 to 3.9 clicks, and removing 20% increases it to 5.5 clicks.

At 20% targeted removal, connectivity also decreases from approximately 88% to 72%.

This happens because removing hubs eliminates important shortcuts, forcing players to take longer alternative routes or making some destinations completely unreachable.

Therefore, the network is relatively robust against random failures but vulnerable to targeted removal of hubs.

Next, we investigated community structure. A community is a group of articles that have relatively dense connections within the group and fewer connections with other groups.

To identify these communities, we used the Louvain algorithm.

Louvain initially treats every article as a separate community. It then moves articles into neighbouring communities whenever doing so improves a metric called modularity. It compresses the resulting communities and repeats this process until there is no significant improvement.

We chose Louvain because it directly uses graph connectivity and does not require us to specify the number of communities beforehand.

Modularity measures how much more connected articles are within their communities compared with what we would expect under a degree-based random model.

Using Louvain, we identified 21 communities with a modularity of 0.37, indicating meaningful community structure.

Finally, we wanted to determine whether these naturally discovered communities match Wikipedia's existing subject categories.

For this, we used NMI, or Normalized Mutual Information, which measures agreement between two different groupings independently of their category names. Its value ranges from zero, indicating no shared information, to one, indicating identical partitions.

We obtained an NMI of 0.24, indicating relatively weak agreement.

For example, Wikipedia might classify India under Geography, Gandhi under People and Indian independence under History. However, Louvain could group these articles together because they are closely connected through hyperlinks.

This suggests that hyperlinks organise knowledge around regions and themes rather than strictly following predefined subject categories.

Together, these structural observations motivated the design of our intelligent navigators, which Pushkar will explain next.

HOW TO READ THE PLOTS: x-axis = percentage of articles removed (0, 1, 2, 5, 10, 20%). Left y-axis = share of ordered pairs of the remaining articles that are still connected by a directed path (87.7% before any removal). Right y-axis = mean shortest path, in clicks, over the remaining pairs that are still connected. Red = hubs first, grey = random. The steeper the red line compared with grey, the more the network depends on its hubs.
LOUVAIN, HOW IT WORKS: start with every article in its own group. Move each article to the neighbouring group that most increases modularity, until no move helps. Then merge each group into a single node and repeat on the smaller network. Stop when nothing improves. We ran the networkx implementation on the undirected version of the graph, default resolution, seed 0.
WHY LOUVAIN: it is fast enough for 120,000 links, it optimises a clear quantity (modularity) that we can report, and it does not need the number of communities in advance. Girvan-Newman recomputes betweenness after every edge removal and is far too slow here. Spectral clustering needs the number of clusters chosen in advance. Label propagation is fast but unstable and optimises no explicit objective. Infomap, which follows the flow of random walks, would be a natural comparison and is future work.
MODULARITY: the fraction of links that fall inside communities minus the fraction expected if links were placed at random while keeping every article's degree. 0 means no community structure; values above about 0.3 are usually taken as clear structure (Newman and Girvan). Ours is 0.37.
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

Good morning everyone.

Now I will explain the navigation method used in our project.

The main objective of our project is to navigate from one Wikipedia article to another using hyperlinks, without directly searching for the target article.

For this, we tested three approaches.

First is Text Similarity. Here, we use Sentence Transformers to convert article text into numbers called embeddings. These embeddings help us understand how similar two articles are in meaning. We use cosine similarity to compare them.

Second is Link Similarity, where we use Node2Vec. It creates numerical representations based on how articles are connected in the network.

Third is Category Similarity, where we calculate how close two articles are in Wikipedia's category structure.

Based on these approaches, we developed a Greedy Navigator. It selects the linked article that appears closest to our target. If it gets stuck, it goes back and tries another route.

We also introduced Text plus Hubs, which gives an additional bonus to articles having more outgoing links.""",
    ),
    dict(
        who='Pushkar',
        kind='table',
        title='Results on random pairs',
        bullets=['Greedy-text has a median of 6 clicks but a long tail of slow routes.', 'The hub bonus reduces the mean from 10.7 to 9.1 clicks.', 'node2vec is trained on the whole graph and serves only as a reference.'],
        table={'head': ['Method (3,000 random pairs)', 'Reached', 'Mean clicks'], 'rows': [['Shortest path', '100%', '3.2'], ['Greedy: text', '93.6%', '10.7'], ['Greedy: text + hubs', '94.6%', '9.1'], ['Greedy: links (node2vec)', '96.7%', '7.0'], ['Random walk', '2.2%', '49.6']], 'num': True},
        notes="""[notebook sections 5a and 4]

Now coming to our results.

We tested our methods on 3,000 randomly selected start and target pairs.

Our basic Greedy Text method achieved a 93.6 percent success rate, with an average of 10.7 clicks.

After adding the hub bonus, the success rate increased to 94.6 percent, and the average clicks decreased to 9.1.

Node2Vec performed even better, with an average of 7 clicks.

On the other hand, Random Walk performed very poorly, reaching only 2.2 percent of targets.

This shows that intelligent navigation is much better than randomly clicking links.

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

Next, we compared our methods with actual human players.

We used 28,706 pairs that humans had successfully completed.

Humans took an average of 5.3 clicks, while our Greedy Text method took 6.7 clicks.

Our improved Text plus Hubs method took only 5.6 clicks.

So, our improved method comes quite close to human performance.

In our Brain to Telephone demonstration, humans completed the route in 4 clicks, Text plus Hubs took 5 clicks, and Greedy Text took 7 clicks.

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

Finally, we analysed completed and abandoned games.

We found that only 67 percent of games were completed.

We also observed that when the target was just one click away, 92 percent of games were completed. But when the target was six clicks away, only 17 percent were completed.

Another important finding was that abandoned games generally had targets with fewer incoming links.

The median incoming links were 12 for abandoned targets, compared with 28 for completed targets.

This suggests that articles with fewer incoming links are generally harder to discover.

So, to conclude, our project shows how semantic similarity and network structure can help us navigate Wikipedia more intelligently.

Thank you.""",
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
