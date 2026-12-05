/* Navigating Wikipedia - interactive demo.
 *
 * Everything runs in the browser. The navigators below are line-for-line ports
 * of src/wikinav/navigators.py: standing on an article they see only that
 * article's out-links (plus its overlay links when the overlay is on).
 */
"use strict";
const W = window.WIKI;
const $ = (id) => document.getElementById(id);
const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const BUDGET = 100;

/* ------------------------------------------------------------ data ---- */
function dec(b64, T) {
  const s = atob(b64), u = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i);
  return new T(u.buffer);
}
const N = W.n;
const adjOff = dec(W.adjOff, Uint32Array), adjTgt = dec(W.adjTgt, Uint16Array);
const TEXT = dec(W.text, Int8Array), LINK = dec(W.link, Int8Array);
const XY = dec(W.xy, Uint16Array), TOPCAT = dec(W.topCat, Uint8Array);
const out = (u) => adjTgt.subarray(adjOff[u], adjOff[u + 1]);
const outDeg = new Float64Array(N);
let maxDeg = 0;
for (let u = 0; u < N; u++) { outDeg[u] = adjOff[u + 1] - adjOff[u]; maxDeg = Math.max(maxDeg, outDeg[u]); }

function norms(E, dim) {
  const r = new Float64Array(N);
  for (let u = 0; u < N; u++) { let s = 0; for (let j = u * dim, e = j + dim; j < e; j++) s += E[j] * E[j]; r[u] = Math.sqrt(s); }
  return r;
}
const nText = norms(TEXT, W.textDim), nLink = norms(LINK, W.linkDim);
function cosine(E, dim, nrm, a, b) {
  if (!nrm[a] || !nrm[b]) return 0;
  let s = 0;
  for (let i = a * dim, j = b * dim, e = i + dim; i < e; i++, j++) s += E[i] * E[j];
  return s / (nrm[a] * nrm[b]);
}
const simText = (a, b) => cosine(TEXT, W.textDim, nText, a, b);
const simLink = (a, b) => cosine(LINK, W.linkDim, nLink, a, b);

function treeDist(a, b) {
  let c = 0;
  while (c < a.length && c < b.length && a[c] === b[c]) c++;
  return a.length + b.length - 2 * c;
}
const ROOT = [[]];
const catsOf = (u) => (W.artCats[u].length ? W.artCats[u].map((i) => W.catPaths[i]) : ROOT);
function catDist(u, v) {
  let best = 99;
  for (const a of catsOf(u)) for (const b of catsOf(v)) best = Math.min(best, treeDist(a, b));
  return best;
}

/* human games, indexed by (source, target) */
const fin = { off: dec(W.fin.off, Uint32Array), pages: dec(W.fin.pages, Uint16Array) };
const aba = { off: dec(W.aba.off, Uint32Array), pages: dec(W.aba.pages, Uint16Array),
              target: dec(W.aba.target, Uint16Array), type: dec(W.aba.type, Uint8Array) };
const games = new Map();
function slot(key) { let g = games.get(key); if (!g) { g = { fin: [], aba: [] }; games.set(key, g); } return g; }
for (let i = 0; i + 1 < fin.off.length; i++) {
  const p = fin.pages.subarray(fin.off[i], fin.off[i + 1]);
  slot(p[0] * N + p[p.length - 1]).fin.push(p);
}
for (let i = 0; i + 1 < aba.off.length; i++) {
  const p = aba.pages.subarray(aba.off[i], aba.off[i + 1]);
  slot(p[0] * N + aba.target[i]).aba.push({ pages: p, restart: aba.type[i] === 1 });
}
const popular = [...games.entries()].filter(([, g]) => g.fin.length >= 3).map(([k]) => k);

/* ------------------------------------------------------- utilities ---- */
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function bfs(s) {            // click distance from s to everything, with parents
  const d = new Int16Array(N).fill(-1), par = new Int32Array(N).fill(-1);
  const q = new Uint16Array(N); let h = 0, t = 0;
  d[s] = 0; q[t++] = s;
  while (h < t) { const u = q[h++]; for (const v of out(u)) if (d[v] < 0) { d[v] = d[u] + 1; par[v] = u; q[t++] = v; } }
  return { d, par };
}
function shortestPath(s, t) {
  const { d, par } = bfs(s);
  if (d[t] < 0) return null;
  const p = [t];
  while (p[0] !== s) p.unshift(par[p[0]]);
  return p;
}
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const median = (a) => { const s = [...a].sort((x, y) => x - y), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/* ------------------------------------------------------ navigators ---- */
/** Greedy routing with memory (port of navigators.greedy). */
function greedy(s, t, score, opt = {}) {
  const rng = opt.rng || mulberry32(1), overlay = opt.overlay, bonus = opt.bonus, budget = opt.budget || BUDGET;
  const pages = [s], stack = [s], visited = new Set([s]), ovHops = [];
  let clicks = 0, back = 0;
  while (clicks < budget) {
    const u = stack[stack.length - 1];
    if (u === t) break;
    const organic = out(u), extra = overlay ? overlay(u) : [];
    let nxt = -1, via = false;
    if (organic.includes(t)) nxt = t;
    else if (extra.includes(t)) { nxt = t; via = true; }
    else {
      let best = -Infinity, ties = [];
      const consider = (v, isOv) => {
        if (visited.has(v)) return;
        let sc = score(v);
        if (bonus) sc += bonus(stack.length - 1, v);
        if (sc > best + 1e-12) { best = sc; ties = [[v, isOv]]; }
        else if (sc >= best - 1e-12) ties.push([v, isOv]);
      };
      for (const v of organic) consider(v, false);
      for (const v of extra) consider(v, true);
      if (!ties.length) {
        stack.pop();
        if (!stack.length) break;
        pages.push(stack[stack.length - 1]); clicks++; back++;
        continue;
      }
      [nxt, via] = ties.length === 1 ? ties[0] : ties[Math.floor(rng() * ties.length)];
    }
    if (via) ovHops.push(pages.length - 1);
    pages.push(nxt); stack.push(nxt); visited.add(nxt); clicks++;
  }
  return { pages, success: pages[pages.length - 1] === t, clicks, ovHops, back };
}
function randomWalk(s, t, rng, budget = BUDGET) {
  const pages = [s]; let prev = s, clicks = 0;
  while (clicks < budget && pages[pages.length - 1] !== t) {
    const u = pages[pages.length - 1], nb = out(u);
    let nxt;
    if (!nb.length) { if (u === prev) break; nxt = prev; } else nxt = nb[Math.floor(rng() * nb.length)];
    prev = u; pages.push(nxt); clicks++;
  }
  return { pages, success: pages[pages.length - 1] === t, clicks, ovHops: [], back: 0 };
}
const F = W.fusion;
const scorers = {
  text: (t) => (v) => simText(v, t),
  link: (t) => (v) => simLink(v, t),
  cat: (t) => (v) => -catDist(v, t),
  ens: (t) => (v) => ((simText(v, t) - F.text[0]) / F.text[1] + (simLink(v, t) - F.link[0]) / F.link[1]
                      + (-catDist(v, t) - F.cat[0]) / F.cat[1]) / 3,
};
const hubBonus = (step, v) => W.hub.beta * Math.pow(W.hub.decay, step) * Math.log1p(outDeg[v]) / Math.log1p(maxDeg);

/* Long-range overlay: k extra links per article, drawn lazily and cached. */
const ovCache = new Map(), cdfCache = new Map();
function rankCdf(alpha) {
  let c = cdfCache.get(alpha);
  if (!c) {
    c = new Float64Array(N - 1); let s = 0;
    for (let r = 1; r < N; r++) { s += Math.pow(r, -alpha); c[r - 1] = s; }
    for (let i = 0; i < c.length; i++) c[i] /= s;
    cdfCache.set(alpha, c);
  }
  return c;
}
function searchSorted(c, x) { let lo = 0, hi = c.length - 1; while (lo < hi) { const m = (lo + hi) >> 1; if (c[m] < x) lo = m + 1; else hi = m; } return lo; }
function makeOverlay(mode, k, alpha, seed) {
  return function (u) {
    const key = `${mode}|${k}|${alpha}|${seed}|${u}`;
    let links = ovCache.get(key);
    if (links) return links;
    const rng = mulberry32(seed * 100003 + u * 7919 + 13), taken = new Set(out(u)); taken.add(u);
    links = [];
    if (mode === "rank") {       // P(v) ~ rank_u(v)^-alpha, rank by text similarity to u
      const sims = new Float64Array(N);
      for (let v = 0; v < N; v++) sims[v] = v === u ? Infinity : simText(u, v);
      const order = Array.from({ length: N }, (_, i) => i).sort((a, b) => sims[b] - sims[a]);   // order[0] === u
      const cdf = rankCdf(alpha);
      for (let tries = 0; links.length < k && tries < 400; tries++) {
        const v = order[searchSorted(cdf, rng()) + 1];
        if (!taken.has(v)) { taken.add(v); links.push(v); }
      }
    } else {                     // P(v) ~ d(u, v)^-alpha over reachable v with d >= 2
      const { d } = bfs(u), w = new Float64Array(N); let tot = 0;
      for (let v = 0; v < N; v++) if (d[v] >= 2) { w[v] = Math.pow(d[v], -alpha); tot += w[v]; }
      for (let tries = 0; tot > 0 && links.length < k && tries < 400; tries++) {
        let x = rng() * tot, v = 0;
        while (v < N - 1 && (x -= w[v]) > 0) v++;
        if (w[v] > 0 && !taken.has(v)) { taken.add(v); links.push(v); }
      }
    }
    ovCache.set(key, links);
    return links;
  };
}

/* ------------------------------------------------------- race tab ---- */
const APPROACHES = [
  { id: "sp", name: "Shortest path", color: "--ink", note: "reference: needs the whole graph", on: true },
  { id: "text", name: "Greedy: text", color: "--s1", note: "sentence-transformers similarity", on: true },
  { id: "link", name: "Greedy: links (node2vec)", color: "--s2", note: "similarity learned from the link graph", on: false },
  { id: "cat", name: "Greedy: category", color: "--s3", note: "steps apart in the category tree", on: false },
  { id: "ens", name: "Greedy: ensemble", color: "--s7", note: "text + links + category", on: false },
  { id: "hub", name: "Greedy: text + hubs", color: "--s5", note: "text similarity plus a bonus for well-connected articles", on: false },
  { id: "ov", name: "Greedy: text + overlay", color: "--s4", note: "", on: true },
  { id: "rw", name: "Random walk", color: "--muted", note: "baseline: a random link each step", on: false },
];
const state = { s: -1, t: -1, routes: {}, shown: new Set(APPROACHES.filter((a) => a.on).map((a) => a.id).concat("human")),
                ovSeed: 1, hover: -1, anim: null, raced: false };
let animTimer = null;
const rem = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 15;
/* While the race is animated only the first state.anim clicks of every route are shown. */
const vis = (route) => (state.anim === null || !route ? route : { ...route, pages: route.pages.slice(0, state.anim + 1) });

function compute() {
  const { s, t } = state, r = {};
  const sp = shortestPath(s, t);
  r.sp = sp ? { pages: sp, success: true, clicks: sp.length - 1, ovHops: [], back: 0 } : null;
  r.text = greedy(s, t, scorers.text(t));
  r.link = greedy(s, t, scorers.link(t));
  r.cat = greedy(s, t, scorers.cat(t), { rng: mulberry32(7) });
  r.ens = greedy(s, t, scorers.ens(t));
  r.hub = greedy(s, t, scorers.text(t), { bonus: hubBonus });
  if ($("ovOn").checked) {
    const ov = makeOverlay($("ovMode").value, +$("ovK").value, +$("ovA").value, state.ovSeed);
    r.ov = greedy(s, t, scorers.text(t), { overlay: ov });
  } else r.ov = undefined;
  r.rw = randomWalk(s, t, mulberry32(s * 31 + t));
  state.routes = r;
  const g = games.get(s * N + t);
  state.games = g || { fin: [], aba: [] };
  state.human = null;
  if (g && g.fin.length) {            // the most common completed human path
    const cnt = new Map();
    for (const p of g.fin) { const k = Array.from(p).join(","); cnt.set(k, (cnt.get(k) || 0) + 1); }
    const top = [...cnt.entries()].sort((a, b) => b[1] - a[1] || a[0].length - b[0].length);
    state.humanPaths = top.map(([k, c]) => ({ pages: k.split(",").map(Number), count: c }));
    state.human = { pages: state.humanPaths[0].pages, success: true, clicks: state.humanPaths[0].pages.length - 1, ovHops: [], back: 0 };
  } else state.humanPaths = [];
}

function chips(route, color, maxShow = 14) {
  const p = route.pages, parts = [], fresh = state.anim !== null && route.live ? p.length - 1 : -1;
  const hide = p.length > maxShow ? [8, p.length - 4] : null;
  for (let i = 0; i < p.length; i++) {
    if (hide && i === hide[0]) parts.push(`<span class="more">&hellip; ${hide[1] - hide[0]} more pages &hellip;</span>`);
    if (hide && i >= hide[0] && i < hide[1]) continue;
    if (i > 0) {
      const ov = route.ovHops.includes(i - 1);
      parts.push(`<span class="hop${ov ? " ov" : ""}" title="${ov ? "overlay link" : "link"}">${ov ? "&#10230; overlay &#10230;" : "&rarr;"}</span>`);
    }
    parts.push(`<span class="chip${i === 0 || i === p.length - 1 ? " end" : ""}${i === fresh && i > 0 ? " new" : ""}" data-n="${p[i]}" style="--c:${color}">${esc(W.names[p[i]])}</span>`);
  }
  return parts.join("");
}

function render() {
  const { s, t, routes } = state;
  const sp = routes.sp, g = state.games;
  $("summary").innerHTML = `<span class="pair">${esc(W.names[s])} &rarr; ${esc(W.names[t])}</span>` +
    `<span class="stat"><b>${sp ? sp.clicks : "–"}</b> clicks at best</span>` +
    `<span class="stat">text similarity of the pair <b>${simText(s, t).toFixed(2)}</b></span>` +
    `<span class="stat">people: <b>${g.fin.length}</b> completed, <b>${g.aba.length}</b> abandoned</span>`;

  let html = "";
  const places = racePlaces();
  const card = (id, name, color, note, full) => {
    if (full === undefined) return "";
    const col = `var(${color})`;
    const on = state.shown.has(id);
    const running = on && full && state.anim !== null && full.pages.length - 1 > state.anim;
    const route = on && full ? { ...vis(full), live: running } : full;
    const place = on && !running && places.has(id) ? `<span class="place">${places.get(id)}</span>` : "";
    const status = !route ? `<span class="clicks fail">no path exists</span>`
      : running ? `<span class="clicks run">click ${state.anim}&hellip;</span>`
      : route.success ? place + `<span class="clicks">${route.clicks} click${route.clicks === 1 ? "" : "s"}${route.back ? ` <span class="note">(${route.back} back)</span>` : ""}</span>`
      : `<span class="clicks fail">not reached in ${route.clicks} clicks</span>`;
    return `<div class="route${on ? "" : " off"}" style="--c:${col}"><div class="head">` +
      `<label class="check"><input type="checkbox" data-show="${id}" ${on ? "checked" : ""}><span class="name">${name}</span></label>` +
      `<span class="note">${note}</span>${status}</div>` +
      (route ? `<div class="path">${chips(route, col)}</div>` : "") + `</div>`;
  };
  // presenter mode shows only the ticked routes; one button brings back the others
  const stage = document.documentElement.classList.contains("stage"), brief = stage && !state.allCards;
  let hidden = 0;
  for (const a of APPROACHES) {
    if (brief && !state.shown.has(a.id) && routes[a.id] !== undefined) { hidden++; if (a.id !== "sp") continue; }
    let note = a.note;
    if (a.id === "ov") note = `k = ${$("ovK").value} extra links per article, &alpha; = ${(+$("ovA").value).toFixed(2)}, by ${$("ovMode").selectedOptions[0].text}`;
    if (!(brief && !state.shown.has(a.id))) html += card(a.id, a.name, a.color, note, routes[a.id]);
    if (a.id === "sp" && state.human && brief && !state.shown.has("human")) hidden++;
    else if (a.id === "sp" && state.human)
      html += card("human", "People: most common path", "--s8",
                   `${state.humanPaths[0].count} of ${g.fin.length} completed games`, state.human);
  }
  if (stage && (hidden || state.allCards))
    html += `<button class="morenav" data-more="1">${state.allCards ? "Show only the ticked routes" : `+ ${hidden} other route${hidden === 1 ? "" : "s"} (tick to add)`}</button>`;
  $("routes").innerHTML = html;
  $("race").classList.toggle("ovshown", state.shown.has("ov"));

  // human games: completed and abandoned are reported separately
  let h = `<div class="cardhead"><h2>What people did on this pair</h2></div>`;
  if (!g.fin.length && !g.aba.length) h += `<p class="hint">Nobody played this exact pair. Try &ldquo;Pair people played&rdquo;.</p>`;
  if (g.fin.length) {
    const cl = g.fin.map((p) => p.length - 1);
    h += `<h3>Completed games: ${g.fin.length} &middot; median ${median(cl)} clicks &middot; best ${Math.min(...cl)} &middot; worst ${Math.max(...cl)}</h3>`;
    for (const hp of state.humanPaths.slice(0, 5))
      h += `<div class="hp"><span class="cnt">${hp.count}&times;</span><div class="path">${chips({ pages: hp.pages, ovHops: [] }, "var(--s8)", 12)}</div></div>`;
    if (state.humanPaths.length > 5) h += `<p class="hint">&hellip; and ${state.humanPaths.length - 5} other distinct paths.</p>`;
  }
  if (g.aba.length) {
    const rs = g.aba.filter((a) => a.restart).length;
    h += `<h3>Abandoned games: ${g.aba.length} &middot; ${rs} restarted, ${g.aba.length - rs} timed out</h3>`;
    const longest = [...g.aba].sort((a, b) => b.pages.length - a.pages.length).slice(0, 3);
    for (const a of longest)
      h += `<div class="hp"><span class="cnt">gave up after ${a.pages.length - 1}</span><div class="path">${chips({ pages: Array.from(a.pages), ovHops: [] }, "var(--muted)", 10)}</div></div>`;
  }
  $("humans").innerHTML = h;
  drawMap(); drawDrift();
}

function shownRoutes(full = false) {
  const list = [], v = full ? (r) => r : vis;
  for (const a of APPROACHES) {
    if (state.shown.has(a.id) && state.routes[a.id]) list.push({ id: a.id, name: a.name, color: css(a.color), route: v(state.routes[a.id]) });
    if (a.id === "sp" && state.shown.has("human") && state.human) list.push({ id: "human", name: "People (most common)", color: css("--s8"), route: v(state.human) });
  }
  return list;
}

/* The race: every ticked route advances one click per beat, drawn on the map and in the cards.
   Finishing order is shown once a race has been run (the shortest path is the reference, not a runner). */
function racePlaces() {
  const m = new Map();
  if (!state.raced) return m;
  const done = shownRoutes(true).filter((r) => r.id !== "sp" && r.route && r.route.success);
  for (const r of done) {
    const k = 1 + done.filter((o) => o.route.clicks < r.route.clicks).length;
    m.set(r.id, k === 1 ? "1st" : k === 2 ? "2nd" : k === 3 ? "3rd" : k + "th");
  }
  return m;
}
function stopRace() { clearTimeout(animTimer); state.anim = null; }
function race() {
  stopRace();
  if (state.s < 0 || state.t < 0) return;
  const longest = Math.max(0, ...shownRoutes(true).filter((r) => r.route).map((r) => r.route.pages.length - 1));
  if (!longest) return;
  state.anim = 0; state.raced = true; render();
  const tick = () => {
    state.anim++;
    if (state.anim >= longest) { state.anim = null; render(); return; }
    render();
    animTimer = setTimeout(tick, state.anim < 12 ? 650 : 70);     // slow while it matters, then fast-forward
  };
  animTimer = setTimeout(tick, 650);
}

/* map */
const map = $("map"), mctx = map.getContext("2d");
let base = null, mapW = 0, mapH = 0, box = { x: 0, y: 0, w: 0, h: 0 };
const PAD = 14, ASPECT = 1.25;
const px = (u) => [box.x + XY[2 * u] / 65535 * box.w, box.y + XY[2 * u + 1] / 65535 * box.h];
const catCount = new Array(W.topNames.length).fill(0);
for (let u = 0; u < N; u++) catCount[TOPCAT[u]]++;
const mainCats = catCount.map((c, i) => [c, i]).sort((a, b) => b[0] - a[0]).slice(0, 7).map((x) => x[1]);
const catVar = (c) => { const k = mainCats.indexOf(c); return k < 0 ? "--dot" : `--s${k + 1}`; };
function drawBase() {
  const dpr = window.devicePixelRatio || 1, r = map.getBoundingClientRect();
  mapW = r.width; mapH = r.height;
  const aw = Math.max(0, mapW - 2 * PAD), ah = Math.max(0, mapH - 2 * PAD), bw = Math.min(aw, ah * ASPECT);
  box = { x: PAD + (aw - bw) / 2, y: PAD + (ah - bw / ASPECT) / 2, w: bw, h: bw / ASPECT };
  map.width = mapW * dpr; map.height = mapH * dpr;
  base = document.createElement("canvas"); base.width = map.width; base.height = map.height;
  const b = base.getContext("2d"); b.scale(dpr, dpr);
  b.fillStyle = css("--surface"); b.fillRect(0, 0, mapW, mapH);
  b.globalAlpha = 0.5;
  for (const pass of [false, true]) for (let u = 0; u < N; u++) {
    const isMain = mainCats.includes(TOPCAT[u]);
    if (isMain !== pass) continue;
    b.fillStyle = css(catVar(TOPCAT[u]));
    const [x, y] = px(u); b.beginPath(); b.arc(x, y, Math.max(1.9, box.w / 330), 0, 6.3); b.fill();
  }
  $("legend").innerHTML = mainCats.map((c) => `<span><i style="background:var(${catVar(c)})"></i>${esc(W.topNames[c])}</span>`).join("") +
    `<span><i style="background:var(--dot)"></i>other categories</span>`;
}
function drawMap() {
  const mr = map.getBoundingClientRect();
  if (!base || Math.abs(mr.width - mapW) > 1 || Math.abs(mr.height - mapH) > 1) drawBase();
  const dpr = window.devicePixelRatio || 1;
  mctx.setTransform(1, 0, 0, 1, 0, 0); mctx.drawImage(base, 0, 0); mctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const surf = css("--surface"), ink = css("--ink");
  for (const { color, route } of shownRoutes().reverse()) {
    const pts = route.pages.map(px);
    for (const [w, c] of [[5.5, surf], [2.6, color]]) {
      mctx.strokeStyle = c; mctx.lineWidth = w; mctx.lineJoin = "round";
      for (let i = 0; i + 1 < pts.length; i++) {
        mctx.setLineDash(route.ovHops.includes(i) && c === color ? [7, 5] : []);
        mctx.beginPath(); mctx.moveTo(...pts[i]); mctx.lineTo(...pts[i + 1]); mctx.stroke();
      }
    }
    mctx.setLineDash([]);
    for (const [x, y] of pts) { mctx.fillStyle = color; mctx.strokeStyle = surf; mctx.lineWidth = 1.5; mctx.beginPath(); mctx.arc(x, y, 4, 0, 6.3); mctx.fill(); mctx.stroke(); }
  }
  const label = (u, text) => {
    if (u < 0) return;
    const [x, y] = px(u);
    mctx.fillStyle = ink; mctx.strokeStyle = surf; mctx.lineWidth = 2;
    mctx.beginPath(); mctx.arc(x, y, 6, 0, 6.3); mctx.fill(); mctx.stroke();
    mctx.font = `600 ${Math.round(rem() * 0.87)}px system-ui, sans-serif`; mctx.lineWidth = 4;
    const tw = mctx.measureText(text).width, tx = x + 10 + tw > mapW ? x - 10 - tw : x + 10;
    mctx.strokeText(text, tx, y - 8); mctx.fillText(text, tx, y - 8);
  };
  label(state.s, state.s >= 0 ? "start: " + W.names[state.s] : "");
  label(state.t, state.t >= 0 ? "target: " + W.names[state.t] : "");
  if (state.hover >= 0) {
    const [x, y] = px(state.hover);
    mctx.strokeStyle = ink; mctx.lineWidth = 2; mctx.beginPath(); mctx.arc(x, y, 8, 0, 6.3); mctx.stroke();
  }
}
function nearest(ev) {
  const r = map.getBoundingClientRect(), mx = ev.clientX - r.left, my = ev.clientY - r.top;
  let best = -1, bd = 144;
  for (let u = 0; u < N; u++) { const [x, y] = px(u), d = (x - mx) ** 2 + (y - my) ** 2; if (d < bd) { bd = d; best = u; } }
  return [best, mx, my];
}
map.addEventListener("mousemove", (ev) => {
  const [u, mx, my] = nearest(ev), tip = $("tip");
  if (u < 0) { tip.style.display = "none"; if (state.hover >= 0) { state.hover = -1; drawMap(); } return; }
  tip.textContent = `${W.names[u]} · ${W.topNames[TOPCAT[u]]}`;
  tip.style.display = "block"; tip.style.left = mx + "px"; tip.style.top = my + "px";
  if (state.hover !== u) { state.hover = u; drawMap(); }
});
map.addEventListener("mouseleave", () => { $("tip").style.display = "none"; state.hover = -1; drawMap(); });
map.addEventListener("click", (ev) => {
  const [u] = nearest(ev); if (u < 0) return;
  if (ev.shiftKey) setPair(state.s, u); else setPair(u, state.t);
});

/* small SVG line chart with a hover read-out */
function lineChart(el, series, o = {}) {
  const tall = el.classList.contains("tall"), stage = document.documentElement.classList.contains("stage");
  const Wd = el.clientWidth || 600, H = stage ? Math.max(150, Math.round(innerHeight * (tall ? 0.42 : 0.2))) : (tall ? 340 : 230);
  const m = { l: 46, r: o.right || 16, t: 12, b: 34 };
  const xs = series.flatMap((s) => s.pts.map((p) => p[0])), ys = series.flatMap((s) => s.pts.map((p) => p[1]));
  if (!xs.length) { el.innerHTML = `<p class="hint">${o.empty || "Nothing to show yet."}</p>`; return; }
  const tr = o.logY ? Math.log10 : (v) => v;
  const x0 = o.x0 ?? Math.min(...xs), x1 = Math.max(o.x1 ?? -Infinity, ...xs, x0 + 1);
  let y0 = o.y0 ?? tr(Math.min(...ys)), y1 = o.y1 ?? tr(Math.max(...ys));
  if (y1 - y0 < 1e-9) y1 = y0 + 1;
  if (o.logY) { y0 = Math.floor(y0 * 4) / 4; y1 = Math.ceil(y1 * 4) / 4; }
  const X = (v) => m.l + (v - x0) / (x1 - x0) * (Wd - m.l - m.r), Y = (v) => H - m.b - (tr(v) - y0) / (y1 - y0) * (H - m.t - m.b);
  let g = "";
  const yt = o.logY ? [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000].filter((v) => tr(v) >= y0 && tr(v) <= y1)
                    : Array.from({ length: 6 }, (_, i) => y0 + (y1 - y0) * i / 5);
  for (const v of yt) g += `<line class="gridl" x1="${m.l}" x2="${Wd - m.r}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${m.l - 6}" y="${Y(v) + 4}" text-anchor="end">${o.logY ? v : v.toFixed(o.yDigits ?? 1)}</text>`;
  const xt = o.xTicks || Array.from({ length: Math.min(12, Math.round(x1 - x0)) + 1 }, (_, i) => Math.round(x0 + (x1 - x0) * i / Math.min(12, Math.round(x1 - x0))));
  for (const v of [...new Set(xt)]) g += `<text x="${X(v)}" y="${H - m.b + 16}" text-anchor="middle">${v}</text>`;
  g += `<line class="axisl" x1="${m.l}" x2="${Wd - m.r}" y1="${H - m.b}" y2="${H - m.b}"/>`;
  if (o.vline !== undefined) g += `<line class="axisl" stroke-dasharray="3 4" x1="${X(o.vline)}" x2="${X(o.vline)}" y1="${m.t}" y2="${H - m.b}"/>`;
  g += `<text x="${(m.l + Wd - m.r) / 2}" y="${H - 3}" text-anchor="middle">${o.xLabel || ""}</text>`;
  g += `<text transform="translate(12 ${(H - m.b + m.t) / 2}) rotate(-90)" text-anchor="middle">${o.yLabel || ""}</text>`;
  for (const s of series) {
    g += `<polyline fill="none" stroke="${s.color}" stroke-width="2" ${s.dash ? 'stroke-dasharray="6 4"' : ""} points="${s.pts.map((p) => `${X(p[0])},${Y(p[1])}`).join(" ")}"/>`;
    for (const p of s.pts) g += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="${s.pts.length > 30 ? 2 : 4}" fill="${s.color}" stroke="${css("--surface")}" stroke-width="1.5"><title>${esc(s.name)}${p[2] ? " · " + esc(p[2]) : ""}: ${(+p[1]).toFixed(o.logY ? 1 : 2)}</title></circle>`;
    if (o.endLabels) { const p = s.pts[s.pts.length - 1]; g += `<text x="${X(p[0]) + 7}" y="${Y(p[1]) + 4}">${esc(s.name)}</text>`; }
  }
  let leg = "";
  if (series.length > 1 && !o.endLabels) leg = `<div class="legend">${series.map((s) => `<span><i style="background:${s.color}"></i>${esc(s.name)}</span>`).join("")}</div>`;
  el.innerHTML = `<svg viewBox="0 0 ${Wd} ${H}" style="height:${H}px" preserveAspectRatio="none">${g}</svg>${leg}`;
}
function drawDrift() {
  const series = shownRoutes().filter((r) => r.route.pages.length <= 40).map(({ name, color, route }) => ({
    name, color, dash: name === "Shortest path",
    pts: route.pages.map((p, i) => [i, simText(p, state.t), W.names[p]]),
  }));
  lineChart($("drift"), series, { xLabel: "click", yLabel: "similarity to target", y0: Math.min(0, ...series.flatMap((s) => s.pts.map((p) => p[1]))), y1: 1, x0: 0,
    empty: "Tick a route on the right to see how its topic drifts towards the target." });
}

/* controls */
function setPair(s, t) {
  stopRace(); state.raced = false;
  state.s = s; state.t = t;
  $("src").value = s >= 0 ? W.names[s] : ""; $("dst").value = t >= 0 ? W.names[t] : "";
  if (s >= 0 && t >= 0 && s !== t) { compute(); render(); } else drawMap();
}
const lower = new Map(W.names.map((n, i) => [n.toLowerCase(), i]));
function lookup(text) {
  const q = text.trim().toLowerCase();
  if (lower.has(q)) return lower.get(q);
  const hit = W.names.findIndex((n) => n.toLowerCase().startsWith(q));
  return q ? (hit >= 0 ? hit : W.names.findIndex((n) => n.toLowerCase().includes(q))) : -1;
}
function fromInputs() {
  const s = lookup($("src").value), t = lookup($("dst").value);
  if (s < 0 || t < 0) { $("summary").innerHTML = `<span class="hint">Could not find ${s < 0 ? "the start" : "the target"} article. Pick one from the suggestions.</span>`; return; }
  if (s === t) { $("summary").innerHTML = `<span class="hint">Start and target are the same article.</span>`; return; }
  setPair(s, t);
}
function randomPair() {
  for (;;) {
    const s = Math.floor(Math.random() * N), t = Math.floor(Math.random() * N);
    if (s !== t && outDeg[s] > 0 && shortestPath(s, t)) return [s, t];
  }
}
$("articles").innerHTML = W.names.map((n) => `<option value="${esc(n)}">`).join("");
$("examples").innerHTML += W.examples.map(([s, t]) => `<option value="${s},${t}">${esc(W.names[s])} → ${esc(W.names[t])}</option>`).join("");
$("go").onclick = fromInputs;
$("runRace").onclick = race;
for (const id of ["src", "dst"]) $(id).addEventListener("keydown", (e) => { if (e.key === "Enter") fromInputs(); });
$("swap").onclick = () => setPair(state.t, state.s);
$("rnd").onclick = () => setPair(...randomPair());
$("rndHuman").onclick = () => { const k = popular[Math.floor(Math.random() * popular.length)]; setPair(Math.floor(k / N), k % N); };
$("examples").onchange = (e) => { if (e.target.value) setPair(...e.target.value.split(",").map(Number)); e.target.value = ""; };
const reOverlay = () => { stopRace(); $("ovAout").textContent = (+$("ovA").value).toFixed(2); if (state.s >= 0 && state.t >= 0) { compute(); render(); } };
for (const id of ["ovOn", "ovK", "ovMode", "ovA"]) $(id).addEventListener("input", reOverlay);
$("ovSeed").onclick = () => { state.ovSeed++; reOverlay(); };
$("routes").addEventListener("click", (e) => { if (e.target.dataset.more) { state.allCards = !state.allCards; render(); } });
$("routes").addEventListener("change", (e) => {
  const id = e.target.dataset.show; if (!id) return;
  if (e.target.checked) state.shown.add(id); else state.shown.delete(id);
  stopRace(); render();
});
document.addEventListener("mouseover", (e) => {
  const n = e.target.dataset && e.target.dataset.n;
  if (n !== undefined && $("race").classList.contains("on")) { state.hover = +n; drawMap(); }
});

/* ------------------------------------------------------- play tab ---- */
const play = { s: -1, t: -1, stack: [], pages: [], done: false };
function playStart(s, t) {
  Object.assign(play, { s, t, stack: [s], pages: [s], done: false });
  $("pSrc").textContent = W.names[s]; $("pDst").textContent = W.names[t];
  $("pResult").innerHTML = `<h2>How it compares</h2><p class="hint">Reach the target to see your path next to the shortest path, the navigators and other people.</p>`;
  playRender();
}
function playRender() {
  const u = play.stack[play.stack.length - 1], q = $("pFilter").value.trim().toLowerCase(), hint = $("pHint").checked;
  $("pTrail").innerHTML = chips({ pages: play.pages, ovHops: [] }, "var(--s1)", 30);
  $("pTitle").textContent = W.names[u];
  $("pCount").textContent = `${play.pages.length - 1} click${play.pages.length === 2 ? "" : "s"} so far · ${outDeg[u]} links on this page`;
  $("pBack").disabled = play.stack.length < 2 || play.done;
  let links = Array.from(out(u)).sort((a, b) => W.names[a].localeCompare(W.names[b]));
  if (q) links = links.filter((v) => W.names[v].toLowerCase().includes(q));
  $("pLinks").innerHTML = play.done ? `<p class="hint">Done. Start a new pair to play again.</p>` :
    links.map((v) => `<button data-v="${v}" class="${v === play.t ? "target" : ""}">${esc(W.names[v])}` +
      (hint ? `<span class="bar" style="width:${Math.max(0, simText(v, play.t)) * 100}%"></span>` : "") + `</button>`).join("") ||
    `<p class="hint">No links here. Press Back.</p>`;
}
function playFinish() {
  play.done = true;
  const { s, t } = play, sp = shortestPath(s, t), g = games.get(s * N + t);
  const rows = [["You", play.pages.length - 1, play.pages], ["Shortest path", sp.length - 1, sp]];
  const add = (name, r) => rows.push([name, r.success ? r.clicks : "failed", r.pages]);
  add("Greedy: text", greedy(s, t, scorers.text(t)));
  add("Greedy: links (node2vec)", greedy(s, t, scorers.link(t)));
  add("Greedy: text + hubs", greedy(s, t, scorers.text(t), { bonus: hubBonus }));
  const rw = randomWalk(s, t, mulberry32(s * 31 + t));
  rows.push(["Random walk", rw.success ? rw.clicks : `not reached in ${rw.clicks}`, null]);
  let h = `<h2>How it compares</h2><table class="cmp"><tr><th>Who</th><th>Clicks</th><th>Path</th></tr>`;
  for (const [name, c, p] of rows)
    h += `<tr><td>${name}</td><td class="num">${c}</td><td>${p ? `<div class="path">${chips({ pages: p, ovHops: [] }, "var(--s1)", 10)}</div>` : ""}</td></tr>`;
  if (g && g.fin.length) h += `<tr><td>Other people</td><td class="num">${median(g.fin.map((p) => p.length - 1))}</td><td>median of ${g.fin.length} completed games (${g.aba.length} abandoned)</td></tr>`;
  $("pResult").innerHTML = h + `</table>`;
  playRender();
}
$("pLinks").addEventListener("click", (e) => {
  const b = e.target.closest("button"); if (!b || play.done) return;
  const v = +b.dataset.v; play.stack.push(v); play.pages.push(v); $("pFilter").value = "";
  if (v === play.t) playFinish(); else playRender();
});
$("pBack").onclick = () => { play.stack.pop(); play.pages.push(play.stack[play.stack.length - 1]); playRender(); };
$("pNew").onclick = () => { const k = popular[Math.floor(Math.random() * popular.length)]; playStart(Math.floor(k / N), k % N); };
$("pSame").onclick = () => { if (state.s >= 0 && state.t >= 0) playStart(state.s, state.t); };
$("pFilter").oninput = playRender; $("pHint").onchange = playRender;

/* ---------------------------------------------------- lattice tab ---- */
const lat = { n: 30, alpha: 2, lr: null, s: -1, t: -1, path: [], shown: 0, seed: 1, timer: null };
const lc = $("lat"), lctx = lc.getContext("2d");
function latBuild() {       // one long-range contact per node, P ~ d^-alpha (grid without wrap-around)
  const n = lat.n, rng = mulberry32(lat.seed), w = new Float64Array(n * n);
  lat.lr = new Int32Array(n * n);
  for (let u = 0; u < n * n; u++) {
    const ux = u % n, uy = (u / n) | 0; let tot = 0;
    for (let v = 0; v < n * n; v++) { const d = Math.abs(v % n - ux) + Math.abs(((v / n) | 0) - uy); w[v] = d ? Math.pow(d, -lat.alpha) : 0; tot += w[v]; }
    let x = rng() * tot, v = 0;
    while (v < n * n - 1 && (x -= w[v]) > 0) v++;
    lat.lr[u] = v;
  }
}
const ld = (a, b) => Math.abs(a % lat.n - b % lat.n) + Math.abs(((a / lat.n) | 0) - ((b / lat.n) | 0));
function latRoute(s, t) {
  const n = lat.n, path = [s]; let u = s;
  while (u !== t) {
    const ux = u % n, uy = (u / n) | 0, cand = [lat.lr[u]];
    if (ux > 0) cand.push(u - 1); if (ux < n - 1) cand.push(u + 1); if (uy > 0) cand.push(u - n); if (uy < n - 1) cand.push(u + n);
    let best = cand[1], bd = ld(cand[1], t);
    for (const v of cand) { const d = ld(v, t); if (d < bd || (d === bd && v !== lat.lr[u] && best === lat.lr[u])) { bd = d; best = v; } }
    u = best; path.push(u);
  }
  return path;
}
function latDraw() {
  const dpr = window.devicePixelRatio || 1, r = lc.getBoundingClientRect(), S = r.width, n = lat.n, pad = 16, step = (S - 2 * pad) / (n - 1);
  lc.width = S * dpr; lc.height = S * dpr; lctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const P = (u) => [pad + (u % n) * step, pad + ((u / n) | 0) * step];
  lctx.fillStyle = css("--surface"); lctx.fillRect(0, 0, S, S);
  lctx.strokeStyle = css("--grid"); lctx.lineWidth = 1; lctx.beginPath();
  for (let i = 0; i < n; i++) { lctx.moveTo(pad, pad + i * step); lctx.lineTo(S - pad, pad + i * step); lctx.moveTo(pad + i * step, pad); lctx.lineTo(pad + i * step, S - pad); }
  lctx.stroke();
  const arc = (a, b) => { const [x1, y1] = P(a), [x2, y2] = P(b), mx = (x1 + x2) / 2 - (y2 - y1) * 0.18, my = (y1 + y2) / 2 + (x2 - x1) * 0.18;
    lctx.beginPath(); lctx.moveTo(x1, y1); lctx.quadraticCurveTo(mx, my, x2, y2); lctx.stroke(); };
  if ($("lAll").checked) { lctx.strokeStyle = css("--s2"); lctx.globalAlpha = 0.16; lctx.lineWidth = 1; for (let u = 0; u < n * n; u++) arc(u, lat.lr[u]); lctx.globalAlpha = 1; }
  lctx.fillStyle = css("--muted");
  for (let u = 0; u < n * n; u++) { const [x, y] = P(u); lctx.beginPath(); lctx.arc(x, y, n > 40 ? 1.3 : 2.2, 0, 6.3); lctx.fill(); }
  const p = lat.path.slice(0, lat.shown + 1);
  let jumps = 0;
  for (let i = 0; i + 1 < p.length; i++) {
    const long = ld(p[i], p[i + 1]) > 1;
    if (!long && lat.lr[p[i]] !== p[i]) { lctx.strokeStyle = css("--s2"); lctx.lineWidth = 1.2; lctx.setLineDash([4, 4]); lctx.globalAlpha = 0.7; arc(p[i], lat.lr[p[i]]); lctx.setLineDash([]); lctx.globalAlpha = 1; }
    lctx.lineWidth = 3;
    if (long) { jumps++; lctx.strokeStyle = css("--s2"); arc(p[i], p[i + 1]); }
    else { lctx.strokeStyle = css("--s1"); const [x1, y1] = P(p[i]), [x2, y2] = P(p[i + 1]); lctx.beginPath(); lctx.moveTo(x1, y1); lctx.lineTo(x2, y2); lctx.stroke(); }
  }
  const mark = (u, text) => { if (u < 0) return; const [x, y] = P(u); lctx.fillStyle = css("--ink"); lctx.strokeStyle = css("--surface"); lctx.lineWidth = 2;
    lctx.beginPath(); lctx.arc(x, y, 6, 0, 6.3); lctx.fill(); lctx.stroke(); lctx.font = `600 ${Math.round(rem() * 0.87)}px system-ui`; lctx.lineWidth = 4;
    const tx = x + 9 + lctx.measureText(text).width > S ? x - 9 - lctx.measureText(text).width : x + 9, ty = y < 20 ? y + 18 : y - 8;
    lctx.strokeText(text, tx, ty); lctx.fillText(text, tx, ty); };
  mark(lat.s, "start"); mark(lat.t, "target");
  if (lat.path.length) $("lInfo").textContent = `step ${Math.min(lat.shown, lat.path.length - 1)} of ${lat.path.length - 1} · ${jumps} long-range jump${jumps === 1 ? "" : "s"} so far · grid distance start to target ${ld(lat.s, lat.t)}`;
  else $("lInfo").textContent = lat.s >= 0 ? "now click the target" : "";
}
function latGo(s, t) {
  clearInterval(lat.timer);
  lat.s = s; lat.t = t; lat.path = latRoute(s, t); lat.shown = 0;
  lat.timer = setInterval(() => { lat.shown++; latDraw(); if (lat.shown >= lat.path.length - 1) clearInterval(lat.timer); }, Math.max(40, 1500 / lat.path.length));
  latDraw();
}
function latReset(keepPair) {
  clearInterval(lat.timer);
  lat.n = +$("lN").value; lat.alpha = +$("lA").value; $("lAout").textContent = lat.alpha.toFixed(2);
  latBuild();
  if (keepPair && lat.s >= 0 && lat.t >= 0 && lat.s < lat.n * lat.n && lat.t < lat.n * lat.n) latGo(lat.s, lat.t);
  else { lat.s = lat.t = -1; lat.path = []; latDraw(); }
}
$("lN").onchange = () => latReset(false);
$("lA").oninput = () => latReset(true);
$("lNew").onclick = () => { lat.seed++; latReset(true); };
$("lAll").onchange = latDraw;
$("lRoute").onclick = () => {
  const n2 = lat.n * lat.n; let s, t;
  do { s = Math.floor(Math.random() * n2); t = Math.floor(Math.random() * n2); } while (ld(s, t) < lat.n * 0.8);
  latGo(s, t);
};
lc.addEventListener("click", (ev) => {
  const r = lc.getBoundingClientRect(), pad = 16, step = (r.width - 2 * pad) / (lat.n - 1);
  const x = Math.round((ev.clientX - r.left - pad) / step), y = Math.round((ev.clientY - r.top - pad) / step);
  if (x < 0 || y < 0 || x >= lat.n || y >= lat.n) return;
  const u = y * lat.n + x;
  if (lat.s < 0 || lat.path.length) { clearInterval(lat.timer); lat.s = u; lat.t = -1; lat.path = []; latDraw(); }
  else if (u !== lat.s) latGo(lat.s, u);
});

/* batch experiment on an n x n torus (same model as src/wikinav/lattice.py) */
function torusSteps(n, alpha, routes, rng) {
  const half = n >> 1, m = n * n, cdf = new Float64Array(m); let tot = 0;
  for (let i = 0; i < m; i++) {
    let dx = i % n, dy = (i / n) | 0; if (dx > half) dx = n - dx; if (dy > half) dy = n - dy;
    const d = dx + dy; tot += d ? Math.pow(d, -alpha) : 0; cdf[i] = tot;
  }
  const td = (a, b) => { const d = Math.abs(a - b); return Math.min(d, n - d); };
  let sum = 0;
  for (let r = 0; r < routes; r++) {
    let x = (rng() * n) | 0, y = (rng() * n) | 0; const tx = (rng() * n) | 0, ty = (rng() * n) | 0;
    let steps = 0;
    while (x !== tx || y !== ty) {
      const dxx = td(x, tx), dyy = td(y, ty), dist = dxx + dyy;
      const k = searchSorted(cdf, rng() * tot), lx = (x + k % n) % n, ly = (y + ((k / n) | 0)) % n;
      if (td(lx, tx) + td(ly, ty) < dist - 1) { x = lx; y = ly; }
      else if (dxx > 0) x = (x + (((tx - x + n) % n) <= half ? 1 : n - 1)) % n;
      else y = (y + (((ty - y + n) % n) <= half ? 1 : n - 1)) % n;
      steps++;
    }
    sum += steps;
  }
  return sum / routes;
}
const expSeries = [];
$("eRun").onclick = () => {
  const n = +$("eN").value, routes = +$("eR").value, alphas = Array.from({ length: 17 }, (_, i) => i * 0.25);
  const colors = ["--s1", "--s2", "--s3", "--s7", "--s5"], cv = colors[expSeries.length % colors.length], s = { name: `n = ${n}`, colorVar: cv, color: css(cv), pts: [] };
  expSeries.push(s); $("eRun").disabled = true;
  const rng = mulberry32(42 + expSeries.length); let i = 0;
  const tick = () => {
    if (i >= alphas.length) {
      const best = s.pts.reduce((a, b) => (b[1] < a[1] ? b : a));
      $("eStatus").textContent = `n = ${n}: fastest at α = ${best[0].toFixed(2)} (${best[1].toFixed(1)} steps on average)`;
      $("eRun").disabled = false; return;
    }
    s.pts.push([alphas[i], torusSteps(n, alphas[i], routes, rng)]); i++;
    $("eStatus").textContent = `running… α = ${alphas[i - 1].toFixed(2)}`;
    drawExp(); setTimeout(tick, 10);
  };
  tick();
};
function drawExp() {
  lineChart($("eChart"), expSeries, { logY: true, xLabel: "clustering exponent α", yLabel: "mean greedy steps (log scale)", x0: 0, x1: 4,
    xTicks: [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4], vline: 2, empty: "Press “Run experiment”. Each run adds a curve, so you can compare lattice sizes." });
}

/* --------------------------------------------------- findings tab ---- */
function drawFindings() {
  const f = window.FINDINGS;
  if (!f) { $("figs").innerHTML = `<div class="card"><p class="hint">Run the notebook and scripts/03_build_demo.py to fill this tab.</p></div>`; return; }
  $("tiles").innerHTML = f.headline.map((h) => `<div class="tile"><b>${esc(h.value)}</b><span>${esc(h.label)}</span></div>`).join("");
  $("figs").innerHTML = f.figures.map((x) => `<div class="card fig"><h2>${esc(x.title)}</h2><p>${esc(x.caption)}</p><img loading="lazy" src="figures/${x.file}" alt="${esc(x.title)}"></div>`).join("");
}

/* ----------------------------------------------------------- tabs ---- */
function showTab(id) {
  for (const b of $("tabs").children) b.classList.toggle("on", b.dataset.tab === id);
  for (const s of document.querySelectorAll(".tab")) s.classList.toggle("on", s.id === id);
  if (id === "race") drawMap();
  if (id === "lattice") { if (!lat.lr) { latReset(false); $("lRoute").click(); } else latDraw(); drawExp(); }
  if (id === "play" && play.s < 0) playStart(state.s, state.t);
}
$("tabs").addEventListener("click", (e) => { if (e.target.dataset.tab) showTab(e.target.dataset.tab); });
if (/light|dark/.test(location.search)) document.documentElement.dataset.theme = location.search.includes("dark") ? "dark" : "light";
let rz; window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(() => { base = null; drawMap(); drawDrift(); if ($("lattice").classList.contains("on")) { latDraw(); drawExp(); } }, 150); });
const repaint = () => { base = null; if (state.s >= 0) render(); if (lat.lr) latDraw(); if (expSeries.length) drawExp(); };
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", repaint);
$("theme").onclick = () => {
  const root = document.documentElement, dark = root.dataset.theme ? root.dataset.theme === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = dark ? "light" : "dark";
  for (const s of expSeries) s.color = css(s.colorVar);
  repaint();
};

/* ------------------------------------------------------ self-test ---- */
function selfTest() {       // do the JavaScript navigators reproduce the Python routes?
  let ok = 0, total = 0; const bad = [];
  for (const c of W.selftest) {
    const got = { text: greedy(c.s, c.t, scorers.text(c.t)).pages, link: greedy(c.s, c.t, scorers.link(c.t)).pages,
                  hub: greedy(c.s, c.t, scorers.text(c.t), { bonus: hubBonus }).pages, sp: shortestPath(c.s, c.t) };
    for (const k of ["text", "link", "hub"]) { total++; if (got[k].join() === c[k].join()) ok++; else bad.push(`${k}:${c.s}->${c.t}`); }
    total++; if (got.sp.length - 1 === c.shortest) ok++; else bad.push(`sp:${c.s}->${c.t}`);
  }
  const msg = `SELFTEST ${ok}/${total} checks pass (navigator routes identical to Python, shortest-path lengths equal)${bad.length ? " · differ: " + bad.join(" ") : ""}`;
  $("selftest").textContent = msg; document.title = msg;
}

/* ------------------------------------------- presenter mode, keys, scenes ---- */
const params = new URLSearchParams(location.search), EMBED = params.has("embed");
const redrawAll = () => {
  base = null; drawMap(); drawDrift();
  if ($("lattice").classList.contains("on")) { latDraw(); drawExp(); }
};
const driftCard = $("drift").closest(".card"), driftHome = driftCard.parentElement;
function setStage(on) {
  document.documentElement.classList.toggle("stage", on);
  $("stageBtn").classList.toggle("on", on);
  // presenter mode: the map gets the whole left column, the drift chart sits under the route cards
  if (on) $("routes").after(driftCard); else driftHome.appendChild(driftCard);
  requestAnimationFrame(() => { if (state.s >= 0 && state.t >= 0) render(); redrawAll(); });   // cards follow the mode
}
$("stageBtn").onclick = () => setStage(!document.documentElement.classList.contains("stage"));
if (EMBED) document.documentElement.classList.add("embed");

const TABS = ["race", "play", "lattice", "findings"];
document.addEventListener("keydown", (e) => {
  const t = e.target, typing = (t.tagName === "INPUT" && !["checkbox", "range", "button"].includes(t.type)) || t.tagName === "SELECT" || t.tagName === "TEXTAREA";
  if (EMBED && (["PageDown", "PageUp"].includes(e.key) || (!typing && t.type !== "range" && ["ArrowRight", "ArrowLeft", "Escape", "d", "D"].includes(e.key)))) {
    parent.postMessage({ type: "deck-key", key: e.key }, "*"); e.preventDefault(); return;      // the slides move on
  }
  if (typing || e.ctrlKey || e.metaKey || e.altKey) return;
  const k = e.key.toLowerCase(), tab = TABS.find((id) => $(id).classList.contains("on"));
  if (k === " ") { if (t.tagName === "BUTTON") t.blur(); e.preventDefault(); if (tab === "race") race(); else if (tab === "lattice") $("lRoute").click(); }
  else if (k === "r") { if (tab === "play") $("pNew").click(); else if (tab === "lattice") $("lRoute").click(); else { showTab("race"); $("rnd").click(); } }
  else if (k === "h") { showTab("race"); $("rndHuman").click(); }
  else if (["1", "2", "3", "4"].includes(k)) showTab(TABS[+k - 1]);
  else if (k === "t") $("theme").click();
  else if (k === "p" && !EMBED) $("stageBtn").click();
  else if (k === "f" && EMBED) parent.postMessage({ type: "deck-key", key: "f" }, "*");
});

/* A scene sets the page up for one moment of the talk: which tab, which pair, which routes, overlay
   and lattice settings, and whether to run the race. Used by ?tab=...&s=...&t=... and by the slides. */
function applyScene(sc) {
  stopRace();
  if (sc.theme) document.documentElement.dataset.theme = sc.theme;
  if (sc.ov !== undefined) $("ovOn").checked = !!+sc.ov;
  if (sc.k) $("ovK").value = String(sc.k);
  if (sc.mode) $("ovMode").value = sc.mode;
  if (sc.a !== undefined) { $("ovA").value = String(sc.a); $("ovAout").textContent = (+sc.a).toFixed(2); }
  if (sc.show) state.shown = new Set(Array.isArray(sc.show) ? sc.show : String(sc.show).split(","));
  const s = sc.s ? lookup(sc.s) : state.s, t = sc.t ? lookup(sc.t) : state.t;
  if (s >= 0 && t >= 0 && s !== t) setPair(s, t);
  if (sc.ln) $("lN").value = String(sc.ln);
  if (sc.la !== undefined) { $("lA").value = String(sc.la); $("lAout").textContent = (+sc.la).toFixed(2); }
  if (sc.eclear) { expSeries.length = 0; $("eStatus").textContent = ""; }
  if ((sc.ln || sc.la !== undefined) && lat.lr) latReset(false);
  if (sc.tab) showTab(sc.tab);
  if (sc.tab === "lattice" && (sc.ln || sc.la !== undefined)) $("lRoute").click();
  if (sc.tab === "play") playStart(state.s, state.t);
  requestAnimationFrame(() => {
    redrawAll();
    const col = $("routes").parentElement;
    if (sc.focus === "drift" || sc.focus === "humans") (sc.focus === "drift" ? driftCard : $("humans")).scrollIntoView({ block: "start" });
    else if (sc.tab === "race") col.scrollTop = 0;
    if (sc.race && +sc.race) setTimeout(race, 300);
  });
}
/* Canvases redraw whenever their box changes (presenter mode, theme, window, a tab becoming visible). */
let roTimer;
const ro = new ResizeObserver(() => { clearTimeout(roTimer); roTimer = setTimeout(() => {
  if ($("race").classList.contains("on")) { drawMap(); drawDrift(); }
  if ($("lattice").classList.contains("on")) latDraw();
}, 40); });
ro.observe(map); ro.observe(lc);
window.addEventListener("message", (e) => { if (e.data && e.data.type === "scene") applyScene(e.data.scene); });

drawFindings();
setPair(...W.examples[2]);
if (params.has("stage") || EMBED) setStage(true);
{
  const sc = {};
  for (const key of ["tab", "s", "t", "show", "ov", "k", "mode", "a", "ln", "la", "race", "focus"]) if (params.has(key)) sc[key] = params.get(key);
  if (Object.keys(sc).length) applyScene(sc);
}
if (EMBED) parent.postMessage({ type: "demo-ready" }, "*");
if (location.hash === "#selftest") selfTest();
if (["#play", "#lattice", "#findings"].includes(location.hash)) showTab(location.hash.slice(1));
if (location.hash === "#lattice-run") { showTab("lattice"); $("eN").value = "100"; $("eR").value = "500"; $("eRun").click(); }
