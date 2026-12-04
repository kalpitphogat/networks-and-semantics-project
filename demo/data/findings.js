window.FINDINGS = {
 "headline": [
  {
   "value": "4,604",
   "label": "articles, 119,772 links, 51,307 completed and 24,846 abandoned human games"
  },
  {
   "value": "3.20",
   "label": "clicks between two connected articles on average: a small world"
  },
  {
   "value": "2.2%",
   "label": "of random pairs reached by a random walk within 100 clicks"
  },
  {
   "value": "93.6%",
   "label": "reached by greedy routing on text similarity, in 10.66 clicks on average"
  },
  {
   "value": "5.30 vs 6.66",
   "label": "mean clicks of people (completed games) against greedy-text, on the pairs people played"
  },
  {
   "value": "α = 0.75 to 1.25",
   "label": "best long-range exponent in our semantic lattice: an interior optimum around the α = 1 that the rank-based theory predicts"
  },
  {
   "value": "17%",
   "label": "of completed human games pass through United States, the busiest hub"
  },
  {
   "value": "67%",
   "label": "of human games were completed; the rest were abandoned and are analysed separately"
  }
 ],
 "figures": [
  {
   "file": "01_kleinberg.png",
   "title": "Warm-up: Kleinberg's lattice",
   "caption": "Greedy routing with one long-range link per node, P ∝ d^-α. Delivery is fastest near α = 2, and the best α moves towards 2 as the lattice grows. Right: measured growth exponents against Kleinberg's bound."
  },
  {
   "file": "02_navigators_random_pairs.png",
   "title": "Path length on 3,000 random pairs",
   "caption": "Share of pairs solved within 100 clicks, and mean clicks of the successful routes. The dashed line is the shortest path, which needs the whole graph."
  },
  {
   "file": "03_navigators_vs_humans.png",
   "title": "Navigators against people",
   "caption": "On every pair that at least one person completed. Human bars use the median clicks per pair over completed games; abandoned games are analysed separately."
  },
  {
   "file": "04_click_cdf.png",
   "title": "How quickly pairs get solved",
   "caption": "Cumulative share of the human-played pairs solved within a given number of clicks."
  },
  {
   "file": "05_overlay_clicks.png",
   "title": "Overlay on top of Wikipedia: path length",
   "caption": "Greedy-text routing with k extra links per article, P ∝ d^-α, against the organic network alone (dashed). Left: distance = semantic rank. Right: distance = clicks. Random long-range links (α = 0) do not help; links to near neighbours in meaning (large α, left) do."
  },
  {
   "file": "06_overlay_success.png",
   "title": "Overlay on top of Wikipedia: success rate",
   "caption": "Same experiment, share of pairs reached within 100 clicks."
  },
  {
   "file": "07_semantic_lattice.png",
   "title": "Our control: Kleinberg's model rebuilt in meaning-space",
   "caption": "Local links = the m nearest semantic neighbours; one long-range link per article with P ∝ rank^-α. Delivery is fastest near α = 1, the value the rank-based theory predicts: neither uniformly random links nor purely local ones."
  },
  {
   "file": "08_hubs.png",
   "title": "Hubs: where people go against where shortest paths go",
   "caption": "One dot per article. Above the dashed line, people use the article more than random shortest paths for the same games would; below, less."
  },
  {
   "file": "09_drift_humans.png",
   "title": "Topic drift in human paths",
   "caption": "Completed human games, by path length. People first click to a well-connected general article, then close in on the target."
  },
  {
   "file": "10_drift_compare.png",
   "title": "Topic drift: people, navigators and shortest paths",
   "caption": "Paths of exactly five clicks. Greedy-text homes in immediately; people and shortest paths pass through a hub first."
  },
  {
   "file": "11_similarity_by_distance.png",
   "title": "Meaning against click distance",
   "caption": "Text similarity of article pairs by their shortest-path length. Similarity separates one click from the rest and little else."
  },
  {
   "file": "12_topical_diameter.png",
   "title": "Topical diameter",
   "caption": "The most clicks needed to get from an article in the row category to one in the column category, over connected pairs."
  },
  {
   "file": "13_topical_mean_distance.png",
   "title": "Mean clicks between categories",
   "caption": "Columns differ more than rows: how hard a pair is depends mostly on the category of the target."
  },
  {
   "file": "14_completion.png",
   "title": "Completed against abandoned games",
   "caption": "Share of human games completed, by the shortest-path length of the assigned pair, next to the share of the same games (completed or abandoned) whose pair the greedy-text navigator solves within 100 clicks."
  },
  {
   "file": "15_semantic_map.png",
   "title": "The map of meaning",
   "caption": "All 4,604 articles placed by the meaning of their text, with three routes from Brain to Telephone."
  }
 ],
 "numbers": {
  "data": {
   "articles": 4604,
   "links (distinct, without self-links)": 119772,
   "completed games": 51307,
   "abandoned games": 24846,
   "games dropped while parsing": 40,
   "share of ordered pairs connected by a path": 0.8769,
   "mean shortest path over connected pairs (clicks)": 3.203,
   "longest shortest path (clicks)": 9,
   "median out-degree": 19.0,
   "articles with no out-link": 17,
   "articles with no in-link": 474,
   "median clicks, completed games": 5.0,
   "mean clicks, completed games": 5.76,
   "median clicks before quitting, abandoned games": 3.0
  },
  "random_walk_long_budget": {
   "n_pairs": 300,
   "budget": 20000,
   "success_rate": 0.69,
   "median_clicks_successful": 2967.0,
   "mean_clicks_successful": 5196.888888888889,
   "success_within_100": 0.02666666666666667
  },
  "hub_params": {
   "beta": 0.4,
   "decay": 1.0
  },
  "hub_correlations": {
   "betweenness": 0.8156832130705791,
   "expected_traffic": 0.8629728502355599,
   "out_degree": 0.5158016714828116,
   "in_degree": 0.8530103775418125,
   "pagerank": 0.8635557838938135,
   "top20_overlap_with_betweenness": 13,
   "top20_overlap_with_expected": 12
  },
  "machine_beats_median_human_share": 0.42771527704762907,
  "difficulty_rank_correlation": 0.45948018664704704,
  "overlay_no_overlay_mean_clicks": 9.920883820384889,
  "overlay_best": {
   "mode": "rank",
   "k": 8,
   "alpha": 3.0,
   "mean_clicks": 6.022971384756553
  },
  "semantic_lattice_best_alpha_by_m": {
   "2": 1.25,
   "4": 0.75,
   "6": 0.75
  },
  "human_completion_rate": 0.6738022693843244,
  "kleinberg_best_alpha_by_n": {
   "101": 1.25,
   "301": 1.5,
   "1001": 1.75,
   "3001": 1.75,
   "10001": 1.75,
   "30001": 1.75
  }
 }
};
