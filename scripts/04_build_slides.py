"""Build the presentation from scripts/slides_content.py.

    python scripts/04_build_slides.py

writes
  docs/slides.html   the deck for presenting: 16:9, scales to any screen, live demo built in (key D),
                     speaker notes (key N), a timer per speaker. Open it in a browser; no server needed.
  docs/slides.pptx   the same slides for PowerPoint / Google Slides, with the speaker notes.
                     Needs python-pptx (pip install python-pptx).
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from slides_content import CONTRIB, MEMBERS, MINUTES_PER_PART, ORDER, PARTS, SLIDES  # noqa: E402

DOCS = ROOT / "docs"
INK, INK2, MUTED, RULE, NAVY, NAVY2 = "14171F", "454B57", "838994", "E3E5EA", "0F1B2D", "1A2A42"


def _ar(path: str) -> float:
    from PIL import Image
    w, h = Image.open(ROOT / path).size
    return w / h


def wide(s: dict) -> bool:
    return s["kind"] == "fig" and _ar(s["fig"]) >= 2.2


def slide_range(who: str) -> tuple[int, int]:
    idx = [i + 1 for i, s in enumerate(SLIDES) if s["who"] == who]
    return idx[0], idx[-1]


def part_no(who: str) -> int:
    return ORDER.index(who) + 1


# ---------------------------------------------------------------- markup ----
TOKEN = re.compile(r"(\*\*|\*|\^[^\s,.;:)]+)")


def runs(text: str):
    """'**b** *i* x^2' -> [(text, bold, italic, superscript)]"""
    out, bold, ital = [], False, False
    for t in TOKEN.split(text):
        if t == "**":
            bold = not bold
        elif t == "*":
            ital = not ital
        elif t.startswith("^"):
            out.append((t[1:], bold, ital, True))
        elif t:
            out.append((t, bold, ital, False))
    return out


def h(text: str) -> str:
    parts = []
    for t, b, i, sup in runs(text):
        t = html.escape(t)
        if sup:
            t = f"<sup>{t}</sup>"
        if i:
            t = f"<i>{t}</i>"
        if b:
            t = f"<b>{t}</b>"
        parts.append(t)
    return "".join(parts)


# ------------------------------------------------------------------ HTML ----
def html_src(path: str) -> str:
    return path[len("docs/"):] if path.startswith("docs/") else "../" + path


def html_slide(n: int, s: dict) -> str:
    who, kind, total = s["who"], s["kind"], len(SLIDES)
    m = MEMBERS.get(who)
    color = f"#{m[2]}" if m else "#2a78d6"
    demo = ""
    if s.get("demo"):
        demo = (f'<button class="demobtn" data-demo="{n - 1}"><span class="play">&#9654;</span> Live demo: '
                f'{h(s["demo"]["label"])} <kbd>D</kbd></button>')
    if kind == "title":
        cards = "".join(
            f'<div class="member" style="--m:#{MEMBERS[k][2]}"><div class="num">{part_no(k)}</div>'
            f'<div class="name">{html.escape(MEMBERS[k][0])}</div><div class="roll">{MEMBERS[k][1]}</div>'
            f'<div class="part">{html.escape(PARTS[k])}</div>'
            f'<div class="roll">slides {slide_range(k)[0]}&ndash;{slide_range(k)[1]} &middot; {MINUTES_PER_PART} min</div></div>'
            for k in ORDER)
        return (f'<section class="slide dark title" data-who="All">'
                f'<div class="kicker">{h(s["kicker"])}</div><h1>{h(s["title"])}</h1><p class="sub">{h(s["sub"])}</p>'
                f'<div class="members">{cards}</div></section>')
    if kind == "closing":
        cols = "".join(f'<div><h3>{h(t)}</h3>' + "".join(f"<p>{h(p)}</p>" for p in ps) + "</div>" for t, ps in s["cols"])
        return (f'<section class="slide dark closing" data-who="All">'
                f'<div class="kicker">{h(s["kicker"])}</div><h1>{h(s["title"])}</h1>{demo}'
                f'<div class="cols">{cols}</div><div class="foot"><span></span><span>{n} / {total}</span></div></section>')

    if who in MEMBERS:
        kick = (f'<div class="kicker"><span class="who" style="--m:{color}"><i></i>{html.escape(MEMBERS[who][0])}</span>'
                f'<span class="sep">Part {part_no(who)}</span><span class="sep">{h(s["kicker"])}</span></div>')
    else:
        kick = f'<div class="kicker">{h(s["kicker"])}</div>'
    bl = lambda items: "<ul>" + "".join(f"<li>{h(b)}</li>" for b in items) + "</ul>"  # noqa: E731
    img = lambda: f'<img src="{html_src(s["fig"])}" alt="{html.escape(s.get("fig_alt", ""))}">'  # noqa: E731
    if kind == "fig" and wide(s):
        half = (len(s["bullets"]) + 1) // 2
        body = (f'<div class="body widefig"><div class="figbox">{img()}</div>'
                f'<div class="twocol">{bl(s["bullets"][:half])}{bl(s["bullets"][half:])}</div></div>')
    elif kind == "fig":
        body = f'<div class="body side"><div class="text">{bl(s["bullets"])}</div><div class="figbox">{img()}</div></div>'
    elif kind == "statsfig":
        tiles = "".join(f'<div class="stat"><b>{h(v)}</b><span>{h(l)}</span></div>' for v, l in s["stats"])
        body = (f'<div class="body statsfig"><div class="stats" style="--n:{len(s["stats"])}">{tiles}</div>'
                f'<div class="side"><div class="text">{bl(s["bullets"])}</div><div class="figbox">{img()}</div></div></div>')
    elif kind == "stats":
        tiles = "".join(f'<div class="stat"><b>{h(v)}</b><span>{h(l)}</span></div>' for v, l in s["stats"])
        body = f'<div class="body stacked"><div class="stats" style="--n:{len(s["stats"])}">{tiles}</div><div class="text">{bl(s["bullets"])}</div></div>'
    elif kind == "table":
        t = s["table"]
        num = lambda j: ' class="n"' if j > 0 and len(t["head"]) == 3 and t["head"][1] == "reached" else ""  # noqa: E731
        rows = "".join(f'<tr{" class=hi" if i in t.get("hi", []) else ""}>' + "".join(f"<td{num(j)}>{h(c)}</td>" for j, c in enumerate(r)) + "</tr>"
                       for i, r in enumerate(t["rows"]))
        head = "".join(f"<th{num(j)}>{h(c)}</th>" for j, c in enumerate(t["head"]))
        body = f'<div class="body side tbl"><div><table><tr>{head}</tr>{rows}</table></div><div class="text">{bl(s["bullets"])}</div></div>'
    elif kind == "contrib":
        rows = "".join(
            f'<tr><td><span class="mdot" style="background:#{MEMBERS[k][2]}"></span>{html.escape(MEMBERS[k][0])}</td>'
            f'<td>{part_no(k)}. {html.escape(PARTS[k])} <span class="sl">(slides {slide_range(k)[0]}&ndash;{slide_range(k)[1]})</span></td>'
            f'<td>{h(CONTRIB[k])}</td></tr>' for k in ORDER)
        body = f'<div class="body"><table class="contrib"><tr><th>Member</th><th>Presents</th><th>Contributed</th></tr>{rows}</table></div>'
    elif kind == "two":
        body = '<div class="body cols2">' + "".join(f'<div class="text"><h3>{h(t)}</h3>{bl(ps)}</div>' for t, ps in s["cols"]) + "</div>"
    else:
        raise ValueError(kind)
    parts = "".join(f'<span class="{"on" if k == who else ""}" style="--m:#{MEMBERS[k][2]}">{html.escape(k)}</span>' for k in ORDER)
    return (f'<section class="slide" data-who="{who}" style="--m:{color}"><div class="top">{kick}{demo}</div>'
            f'<h2>{h(s["title"])}</h2>{body}'
            f'<div class="foot"><span class="parts">{parts}</span><span class="timer"></span><span>{n} / {total}</span></div></section>')


CSS = """
:root { --ink:#14171f; --ink2:#454b57; --muted:#838994; --rule:#e3e5ea; --navy:#0f1b2d; --navy2:#1a2a42; }
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; background: #0b0d12; overflow: hidden; font-family: "Segoe UI", system-ui, -apple-system, sans-serif; }
#deck { position: absolute; left: 50%; top: 50%; width: 1600px; height: 900px; transform-origin: 0 0; }
.slide { position: absolute; inset: 0; display: none; flex-direction: column; padding: 46px 64px 0; background: #fff; color: var(--ink); }
.slide.on { display: flex; }
.top { display: flex; justify-content: space-between; align-items: center; gap: 24px; min-height: 44px; }
.kicker { font-size: 19px; color: var(--muted); font-weight: 600; display: flex; align-items: center; }
.kicker .who { color: var(--m); font-weight: 700; display: inline-flex; align-items: center; gap: 9px; }
.kicker .who i { width: 13px; height: 13px; border-radius: 50%; background: var(--m); display: inline-block; }
.kicker .sep::before { content: "\\00b7"; margin: 0 12px; color: #c4c8d0; }
h1 { margin: 0; font-size: 84px; letter-spacing: -.025em; line-height: 1.05; }
h2 { margin: 14px 0 0; font-size: 44px; line-height: 1.14; letter-spacing: -.015em; max-width: 1450px; }
h3 { margin: 0 0 14px; font-size: 24px; color: var(--m, #fff); }
.body { flex: 1; min-height: 0; margin: 30px 0 18px; }
ul { margin: 0; padding-left: 1.05em; display: grid; gap: 22px; }
li { font-size: 29px; line-height: 1.36; color: var(--ink2); }
li::marker { color: var(--m); }
b { color: var(--ink); font-weight: 700; }
sup { font-size: .62em; line-height: 0; }
.side { display: grid; grid-template-columns: minmax(0, 37fr) minmax(0, 63fr); gap: 44px; align-items: center; height: 100%; }
.side.tbl { grid-template-columns: minmax(0, 55fr) minmax(0, 45fr); }
.figbox { height: 100%; min-height: 0; display: flex; align-items: center; justify-content: center; }
.figbox img { max-width: 100%; max-height: 100%; object-fit: contain; border-radius: 10px; border: 1px solid var(--rule); }
.widefig { display: grid; grid-template-rows: minmax(0, 1fr) auto; gap: 26px; }
.widefig .figbox img { max-height: 380px; }
.twocol { display: grid; grid-template-columns: 1fr 1fr; gap: 48px; }
.twocol li, .cols2 li { font-size: 27px; }
.statsfig { display: grid; grid-template-rows: auto minmax(0, 1fr); gap: 24px; }
.statsfig .side { grid-template-columns: minmax(0, 42fr) minmax(0, 58fr); }
.stats { display: grid; grid-template-columns: repeat(var(--n, 4), 1fr); gap: 20px; }
.stat { background: color-mix(in srgb, var(--m) 8%, white); border-radius: 14px; padding: 18px 22px; }
.stat b { display: block; font-size: 44px; letter-spacing: -.02em; line-height: 1.1; color: var(--ink); }
.stat span { font-size: 19px; color: var(--ink2); }
.stacked { display: grid; grid-template-rows: auto 1fr; gap: 34px; }
.stacked .stat b { font-size: 46px; }
table { border-collapse: collapse; width: 100%; font-size: 25px; }
th { text-align: left; color: var(--muted); font-weight: 600; font-size: 18px; padding: 8px 12px; border-bottom: 2px solid var(--rule); }
td { padding: 11px 12px; border-bottom: 1px solid var(--rule); color: var(--ink2); vertical-align: top; }
td:first-child { color: var(--ink); font-weight: 600; }
.n { text-align: right; font-variant-numeric: tabular-nums; }
tr.hi td { background: color-mix(in srgb, var(--m) 10%, white); color: var(--ink); font-weight: 700; }
table.contrib td { padding: 22px 14px; font-size: 27px; }
.mdot { display: inline-block; width: 16px; height: 16px; border-radius: 50%; margin-right: 12px; }
.sl { color: var(--muted); font-size: .8em; }
.cols2 { display: grid; grid-template-columns: 1fr 1fr; gap: 56px; align-content: start; }
.cols2 .text { background: #f6f7f9; border-radius: 16px; padding: 28px 32px; }
.foot { margin-top: auto; height: 58px; display: flex; align-items: center; justify-content: space-between; gap: 20px; color: var(--muted); font-size: 17px; border-top: 1px solid var(--rule); }
.parts { display: flex; gap: 22px; }
.parts span { display: inline-flex; align-items: center; gap: 8px; }
.parts span::before { content: ""; width: 9px; height: 9px; border-radius: 50%; background: #d3d6dc; }
.parts span.on { color: var(--m); font-weight: 700; }
.parts span.on::before { background: var(--m); }
.timer { margin-left: auto; font-variant-numeric: tabular-nums; }
.timer.over { color: #d03b3b; font-weight: 700; }
.demobtn { font: inherit; font-size: 18px; font-weight: 600; color: var(--m); background: color-mix(in srgb, var(--m) 9%, white);
  border: 1.5px solid color-mix(in srgb, var(--m) 45%, white); border-radius: 999px; padding: 9px 18px; cursor: pointer; white-space: nowrap; }
.demobtn:hover { background: color-mix(in srgb, var(--m) 16%, white); }
.demobtn .play { font-size: 14px; margin-right: 4px; }
.demobtn kbd { font: inherit; font-size: 14px; border: 1px solid currentColor; border-radius: 5px; padding: 0 6px; margin-left: 8px; opacity: .75; }
.dark { background: var(--navy); color: #fff; }
.dark .kicker { color: #9fb0c8; }
.title { justify-content: center; padding: 0 96px; gap: 22px; }
.title .sub { font-size: 30px; color: #c9d4e3; margin: 0; max-width: 1400px; line-height: 1.35; }
.members { display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px; margin-top: 46px; }
.member { background: var(--navy2); border-radius: 16px; padding: 24px 26px; }
.member .num { width: 38px; height: 38px; border-radius: 50%; background: var(--m); display: grid; place-items: center; font-weight: 800; font-size: 20px; margin-bottom: 14px; }
.member .name { font-size: 27px; font-weight: 700; }
.member .part { font-size: 20px; color: #dde6f2; margin: 10px 0 6px; line-height: 1.3; }
.member .roll { font-size: 17px; color: #8fa1ba; }
.closing { padding: 70px 96px 0; gap: 26px; }
.closing h1 { font-size: 60px; max-width: 1300px; }
.closing .demobtn { --m: #8fc1ff; background: transparent; align-self: flex-start; }
.closing .cols { display: grid; grid-template-columns: 1fr 1fr; gap: 56px; margin-top: 18px; }
.closing h3 { color: #9fb0c8; font-size: 20px; text-transform: uppercase; letter-spacing: .06em; }
.closing p { font-size: 20px; line-height: 1.45; color: #c9d4e3; margin: 0 0 14px; }
.closing b { color: #fff; }
.closing .foot { border-top-color: #22344f; color: #6f819b; }
#live { position: fixed; inset: 0; background: #0b0d12; display: flex; flex-direction: column; visibility: hidden; z-index: 5; }
#live.on { visibility: visible; }
#live .bar { display: flex; align-items: center; gap: 14px; padding: 8px 18px; color: #fff; font-size: 16px; background: #0f1b2d; }
#live .bar .rec { width: 10px; height: 10px; border-radius: 50%; background: #e34948; box-shadow: 0 0 0 4px rgba(227,73,72,.25); }
#live .bar .who { font-weight: 700; }
#live .bar .hint { margin-left: auto; color: #9fb0c8; font-size: 14px; }
#live .bar .do { background: #ffd65c; color: #14171f; font-weight: 700; border-radius: 6px; padding: 4px 12px; }
#live .bar .do:empty { display: none; }
#live .bar button { font: inherit; font-size: 14px; color: #fff; background: #22344f; border: 0; border-radius: 6px; padding: 6px 12px; cursor: pointer; }
#live iframe { flex: 1; border: 0; width: 100%; background: #fff; }
#notes { position: fixed; left: 0; right: 0; bottom: 0; max-height: 42vh; overflow: auto; background: rgba(15,27,45,.96); color: #e8eef7;
  font: 17px/1.5 "Segoe UI", system-ui, sans-serif; padding: 16px 26px 20px; white-space: pre-wrap; display: none; z-index: 6; }
#notes.on { display: block; }
#notes .h { color: #9fb0c8; font-size: 14px; margin-bottom: 6px; }
#help { position: fixed; right: 14px; bottom: 10px; color: #5c6677; font: 13px "Segoe UI", system-ui, sans-serif; z-index: 4; }
@media print {
  html, body { background: #fff; overflow: visible; height: auto; }
  #deck { position: static; transform: none !important; width: 1600px; height: auto; }
  .slide { display: flex !important; position: relative; width: 1600px; height: 900px; break-after: page; }
  .demobtn, #live, #notes, #help, .timer { display: none !important; }
  @page { size: 1600px 900px; margin: 0; }
}
"""

JS = """
const slides = [...document.querySelectorAll(".slide")], META = __META__, TOTAL_MIN = __TOTAL__;
const deck = document.getElementById("deck"), live = document.getElementById("live"), frame = document.getElementById("demo");
const notes = document.getElementById("notes");
let i = Math.min(Math.max((parseInt(location.hash.slice(1)) || 1) - 1, 0), slides.length - 1);
let demoReady = false, pending = null, started = null; const partStart = {};
function fit() {
  const s = Math.min(innerWidth / 1600, innerHeight / 900);
  deck.style.transform = `translate(${-800 * s}px, ${-450 * s}px) scale(${s})`;
}
addEventListener("resize", fit); fit();
function show(k) {
  i = Math.min(Math.max(k, 0), slides.length - 1);
  slides.forEach((s, j) => s.classList.toggle("on", j === i));
  history.replaceState(null, "", "#" + (i + 1));
  const who = META[i].who;
  if (i > 0 && started === null) started = Date.now();
  if (who !== "All" && !(who in partStart)) partStart[who] = Date.now();
  renderNotes(); tick();
  document.getElementById("help").style.display = i === 0 ? "" : "none";   // key help only on the title slide
}
function tick() {
  const el = slides[i].querySelector(".timer"); if (!el) return;
  const who = META[i].who, t0 = who === "All" ? started : partStart[who];
  if (!t0) { el.textContent = ""; return; }
  const sec = Math.floor((Date.now() - t0) / 1000), mm = Math.floor(sec / 60), ss = String(sec % 60).padStart(2, "0");
  const lim = who === "All" ? TOTAL_MIN : __MIN__;
  el.textContent = `${who === "All" ? "Total" : who} ${mm}:${ss} / ${lim}:00`;
  el.classList.toggle("over", sec > lim * 60);
}
setInterval(tick, 1000);
function renderNotes() {
  const m = META[i];
  notes.innerHTML = `<div class="h">Slide ${i + 1} · ${m.who === "All" ? "everyone" : m.who} · speaker notes (N to hide)</div>` +
    m.notes.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
}
function send(scene) {
  const msg = { type: "scene", scene: Object.assign({ theme: "light" }, scene) };
  if (demoReady) frame.contentWindow.postMessage(msg, "*"); else pending = msg;
}
function openLive(k = i) {
  const m = META[k]; if (!m.demo) return;
  live.querySelector(".who").textContent = m.who === "All" ? "Everyone" : m.who;
  live.querySelector(".label").textContent = m.demo.label;
  live.querySelector(".do").textContent = m.demo.do || "";
  live.classList.add("on"); send(m.demo.scene); frame.focus();
}
function closeLive() { live.classList.remove("on"); window.focus(); }
const isLive = () => live.classList.contains("on");
addEventListener("message", (e) => {
  const d = e.data || {};
  if (d.type === "demo-ready") { demoReady = true; if (pending) { frame.contentWindow.postMessage(pending, "*"); pending = null; } }
  if (d.type === "deck-key") key(d.key);
});
function key(k) {
  if (isLive()) {
    if (k === "Escape" || k === "d" || k === "D") return closeLive();
    if (["ArrowRight", "PageDown"].includes(k)) { closeLive(); return show(i + 1); }
    if (["ArrowLeft", "PageUp"].includes(k)) return closeLive();
    if (k === "f" || k === "F") return fullscreen();
    return;
  }
  if (["ArrowRight", "PageDown", " ", "Enter"].includes(k)) show(i + 1);
  else if (["ArrowLeft", "PageUp", "Backspace"].includes(k)) show(i - 1);
  else if (k === "Home") show(0);
  else if (k === "End") show(slides.length - 1);
  else if (k === "d" || k === "D") openLive();
  else if (k === "n" || k === "N") notes.classList.toggle("on");
  else if (k === "f" || k === "F") fullscreen();
  else if (k === "0") { started = null; for (const w in partStart) delete partStart[w]; tick(); }
  else if (k === "Escape") notes.classList.remove("on");
}
function fullscreen() { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); }
addEventListener("keydown", (e) => { if (e.ctrlKey || e.metaKey || e.altKey) return; key(e.key); if ([" ", "PageDown", "PageUp"].includes(e.key)) e.preventDefault(); });
document.addEventListener("click", (e) => {
  const b = e.target.closest(".demobtn"); if (b) { openLive(+b.dataset.demo); return; }
  if (e.target.closest("#live, #notes, button, a")) return;
  show(i + (e.clientX > innerWidth / 2 ? 1 : -1));
});
document.getElementById("back").onclick = closeLive;
show(i);
if (new URLSearchParams(location.search).has("live")) openLive();   // slides.html?live#7 opens slide 7's demo
"""


def build_html() -> str:
    meta = [{"who": s["who"], "notes": s.get("notes", "").strip(), "demo": s.get("demo")} for s in SLIDES]
    body = "\n".join(html_slide(n, s) for n, s in enumerate(SLIDES, 1))
    js = JS.replace("__META__", json.dumps(meta, ensure_ascii=False)).replace("__MIN__", str(MINUTES_PER_PART)).replace("__TOTAL__", str(MINUTES_PER_PART * len(ORDER) + 1))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Navigating Wikipedia: slides</title>
<!-- Generated by scripts/04_build_slides.py from scripts/slides_content.py. Edit those, not this file. -->
<style>{CSS}</style>
</head>
<body>
<div id="deck">
{body}
</div>
<div id="live"><div class="bar"><span class="rec"></span><span>LIVE DEMO</span><span class="who"></span><span class="label"></span><span class="do"></span>
<span class="hint">Esc: back</span><button id="back">Back to slides</button></div>
<iframe id="demo" src="../demo/index.html?embed" title="Live demo"></iframe></div>
<div id="notes"></div>
<div id="help">&larr; &rarr; move &middot; D live demo &middot; N notes &middot; F full screen &middot; 0 reset timers</div>
<script>{js}</script>
</body>
</html>
"""


# ------------------------------------------------------------------ PPTX ----
def build_pptx(path: Path) -> None:
    from lxml import etree
    from PIL import Image
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Inches, Pt

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    prs.core_properties.title = "Navigating Wikipedia"
    prs.core_properties.subject = "AIM608 Networks and Semantics I, mini project 1"
    prs.core_properties.author = ", ".join(MEMBERS[k][0] for k in ORDER)
    blank = prs.slide_layouts[6]
    FONT = "Calibri"
    rgb = RGBColor.from_string

    def tint(hexc: str, a: float) -> str:          # mix colour with white
        c = [int(hexc[j:j + 2], 16) for j in (0, 2, 4)]
        return "".join(f"{round(255 - (255 - v) * a):02X}" for v in c)

    def bulletize(p, color, indent=0.24):
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(indent)))); pPr.set("indent", str(-int(Inches(indent))))
        clr = etree.SubElement(pPr, qn("a:buClr")); etree.SubElement(clr, qn("a:srgbClr")).set("val", color)
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")

    def text(slide, x, y, w, hgt, paras, size=17, color=INK2, bold=False, bullets=None, after=7, align=None,
             anchor=MSO_ANCHOR.TOP, name=None, line=None, strong=INK):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(hgt))
        if name:
            tb.name = name
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for j, para in enumerate(paras):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            for t, b, it, sup in runs(para):
                r = p.add_run(); r.text = t
                f = r.font; f.size = Pt(size); f.name = FONT; f.bold = bold or b; f.italic = it
                f.color.rgb = rgb(strong if (b and not bold) else color)
                if sup:
                    r._r.get_or_add_rPr().set("baseline", "30000")
            p.space_after = Pt(after)
            if line:
                p.line_spacing = line
            if align is not None:
                p.alignment = align
            if bullets:
                bulletize(p, bullets)
        return tb

    def box(slide, x, y, w, hgt, fill, radius=0.08, name=None, line_color=None):
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(hgt))
        sh.adjustments[0] = radius
        sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        if line_color:
            sh.line.color.rgb = rgb(line_color); sh.line.width = Pt(1.25)
        else:
            sh.line.fill.background()
        sh.shadow.inherit = False
        if name:
            sh.name = name
        return sh

    def picture(slide, path, x, y, w, hgt):
        iw, ih = Image.open(ROOT / path).size
        scale = min(w / iw, hgt / ih)
        pw, ph = iw * scale, ih * scale
        pic = slide.shapes.add_picture(str(ROOT / path), Inches(x + (w - pw) / 2), Inches(y + (hgt - ph) / 2), Inches(pw), Inches(ph))
        pic.line.color.rgb = rgb(RULE); pic.line.width = Pt(0.75)
        return pic

    def demo_pill(slide, s, color, x_right, y, dark=False, x_left=None):
        label = "▶  LIVE DEMO  ·  " + s["demo"]["label"]
        w = min(6.3, 0.105 * len(label) + 0.5)
        sh = box(slide, x_left if x_left is not None else x_right - w, y, w, 0.42, NAVY2 if dark else tint(color, 0.09), radius=0.5,
                 line_color=None if dark else tint(color, 0.45), name="Live demo cue")
        tf = sh.text_frame; tf.margin_left = tf.margin_right = Inches(0.12); tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE; tf.word_wrap = False
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = label; r.font.size = Pt(12); r.font.bold = True; r.font.name = FONT
        r.font.color.rgb = rgb("8FC1FF" if dark else color)

    total = len(SLIDES)
    for n, s in enumerate(SLIDES, 1):
        slide = prs.slides.add_slide(blank)
        who, kind = s["who"], s["kind"]
        color = MEMBERS[who][2] if who in MEMBERS else "2A78D6"
        if s.get("notes"):
            slide.notes_slide.notes_text_frame.text = s["notes"].strip()

        if kind in ("title", "closing"):
            slide.background.fill.solid(); slide.background.fill.fore_color.rgb = rgb(NAVY)
        if kind == "title":
            text(slide, 0.9, 1.0, 11.5, 0.4, [s["kicker"]], size=15, color="9FB0C8", bold=True)
            text(slide, 0.9, 1.45, 11.5, 1.1, [s["title"]], size=54, color="FFFFFF", bold=True, name="Title")
            text(slide, 0.9, 2.6, 11.6, 0.9, [s["sub"]], size=20, color="C9D4E3")
            cw, gap, y0 = 2.82, 0.26, 4.15
            for j, k in enumerate(ORDER):
                x = 0.9 + j * (cw + gap)
                box(slide, x, y0, cw, 2.45, NAVY2, radius=0.07, name=f"Member {j + 1}")
                c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.25), Inches(y0 + 0.25), Inches(0.42), Inches(0.42))
                c.fill.solid(); c.fill.fore_color.rgb = rgb(MEMBERS[k][2]); c.line.fill.background(); c.shadow.inherit = False
                tf = c.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
                r = p.add_run(); r.text = str(j + 1); r.font.size = Pt(15); r.font.bold = True; r.font.name = FONT; r.font.color.rgb = rgb("FFFFFF")
                a, b = slide_range(k)
                text(slide, x + 0.25, y0 + 0.82, cw - 0.45, 0.4, [MEMBERS[k][0]], size=19, color="FFFFFF", bold=True)
                text(slide, x + 0.25, y0 + 1.2, cw - 0.45, 0.3, [MEMBERS[k][1]], size=12, color="8FA1BA")
                text(slide, x + 0.25, y0 + 1.5, cw - 0.45, 0.6, [PARTS[k]], size=13, color="DDE6F2")
                text(slide, x + 0.25, y0 + 2.05, cw - 0.45, 0.3, [f"Slides {a}–{b} · {MINUTES_PER_PART} min"], size=11.5, color="8FA1BA")
            continue
        if kind == "closing":
            text(slide, 0.9, 0.75, 11.5, 0.4, [s["kicker"]], size=15, color="9FB0C8", bold=True)
            text(slide, 0.9, 1.15, 11.6, 1.2, [s["title"]], size=34, color="FFFFFF", bold=True, name="Title")
            if s.get("demo"):
                demo_pill(slide, s, color, 0, 2.55, dark=True, x_left=0.9)
            for j, (head, paras) in enumerate(s["cols"]):
                x = 0.9 + j * 6.0
                text(slide, x, 3.35, 5.6, 0.35, [head.upper()], size=12.5, color="9FB0C8", bold=True)
                text(slide, x, 3.75, 5.6, 3.0, paras, size=13, color="C9D4E3", after=9, strong="FFFFFF")
            text(slide, 11.2, 7.0, 1.5, 0.3, [f"{n} / {total}"], size=10, color="6F819B", align=PP_ALIGN.RIGHT)
            continue

        # ---- content slides: header, title, body, footer
        kick = slide.shapes.add_textbox(Inches(0.6), Inches(0.42), Inches(6.4), Inches(0.4)); kick.name = "Kicker"
        tf = kick.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        parts_ = ([("●  ", color, True), (MEMBERS[who][0], color, True), (f"   ·   Part {part_no(who)}   ·   ", MUTED, False), (s["kicker"], MUTED, True)]
                  if who in MEMBERS else [(s["kicker"], MUTED, True)])
        for t, c, b in parts_:
            r = p.add_run(); r.text = t; r.font.size = Pt(13); r.font.bold = b; r.font.name = FONT; r.font.color.rgb = rgb(c)
        if s.get("demo"):
            demo_pill(slide, s, color, 12.73, 0.41)
        text(slide, 0.6, 0.92, 12.1, 1.05, [s["title"]], size=30, color=INK, bold=True, name="Title", anchor=MSO_ANCHOR.TOP, line=0.95)
        y0, y1 = 2.2, 6.7

        if kind == "fig" and wide(s):
            half = (len(s["bullets"]) + 1) // 2
            fh = 2.9 if half <= 2 else 2.35
            picture(slide, s["fig"], 0.6, y0, 12.1, fh)
            for j, part in enumerate([s["bullets"][:half], s["bullets"][half:]]):
                text(slide, 0.6 + j * 6.25, y0 + fh + 0.3, 5.85, y1 - y0 - fh - 0.3, part, size=17, bullets=color, after=6)
        elif kind == "fig":
            text(slide, 0.6, y0 + 0.05, 4.75, y1 - y0, s["bullets"], size=19, bullets=color, after=14)
            picture(slide, s["fig"], 5.65, y0, 7.05, y1 - y0)
        elif kind in ("statsfig", "stats"):
            ns = len(s["stats"]); gap = 0.22; tw = (12.1 - (ns - 1) * gap) / ns
            for j, (v, lab) in enumerate(s["stats"]):
                x = 0.6 + j * (tw + gap)
                box(slide, x, y0, tw, 1.3, tint(color, 0.08), radius=0.1, name=f"Stat {j + 1}")
                text(slide, x + 0.2, y0 + 0.14, tw - 0.4, 0.5, [v], size=26 if kind == "stats" else 30, color=INK, bold=True)
                text(slide, x + 0.2, y0 + 0.7, tw - 0.4, 0.55, [lab], size=12, color=INK2)
            if kind == "statsfig":
                text(slide, 0.6, y0 + 1.65, 5.0, y1 - y0 - 1.65, s["bullets"], size=18, bullets=color, after=12)
                picture(slide, s["fig"], 5.95, y0 + 1.6, 6.75, y1 - y0 - 1.6)
            else:
                text(slide, 0.6, y0 + 1.75, 12.1, y1 - y0 - 1.75, s["bullets"], size=20, bullets=color, after=14)
        elif kind == "table":
            t = s["table"]; nr, nc = len(t["rows"]) + 1, len(t["head"])
            tw = 6.85
            widths = [2.8, 2.05, 2.0] if t["head"][1] == "reached" else [1.6, 5.25] if nc == 2 else [1.25, 3.75, 1.85]
            rh = 0.5 if nr > 4 else 0.7
            shp = slide.shapes.add_table(nr, nc, Inches(0.6), Inches(y0 + 0.05), Inches(tw), Inches(rh * nr))
            shp.name = "Table"
            tbl = shp.table; tbl.first_row = True; tbl.horz_banding = False
            for j, wdt in enumerate(widths):
                tbl.columns[j].width = Inches(wdt)
            numeric = t["head"][1] == "reached"
            for r_ in range(nr):
                tbl.rows[r_].height = Inches(rh)
                for c_ in range(nc):
                    cell = tbl.cell(r_, c_)
                    hi = r_ > 0 and (r_ - 1) in t.get("hi", [])
                    cell.fill.solid(); cell.fill.fore_color.rgb = rgb("FFFFFF" if r_ == 0 else tint(color, 0.12) if hi else ("F6F7F9" if r_ % 2 == 0 else "FFFFFF"))
                    cell.margin_left = cell.margin_right = Inches(0.1); cell.margin_top = cell.margin_bottom = Inches(0.04)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    val = t["head"][c_] if r_ == 0 else t["rows"][r_ - 1][c_]
                    tf = cell.text_frame; tf.word_wrap = True
                    p = tf.paragraphs[0]
                    if numeric and c_ > 0:
                        p.alignment = PP_ALIGN.RIGHT
                    r = p.add_run(); r.text = val; r.font.name = FONT
                    r.font.size = Pt(12.5 if r_ == 0 else 16)
                    r.font.bold = r_ == 0 or c_ == 0 or hi
                    r.font.color.rgb = rgb(MUTED if r_ == 0 else INK if (c_ == 0 or hi) else INK2)
            text(slide, 7.85, y0 + 0.05, 4.85, y1 - y0, s["bullets"], size=18, bullets=color, after=14)
        elif kind == "contrib":
            widths = [2.5, 4.7, 4.9]
            shp = slide.shapes.add_table(5, 3, Inches(0.6), Inches(y0 + 0.1), Inches(sum(widths)), Inches(0.75 * 5)); shp.name = "Contributions"
            tbl = shp.table; tbl.first_row = True; tbl.horz_banding = False
            for j, wdt in enumerate(widths):
                tbl.columns[j].width = Inches(wdt)
            rows_ = [["Member", "Presents", "Contributed"]] + [
                [MEMBERS[k][0], f"{part_no(k)}. {PARTS[k]} (slides {slide_range(k)[0]}–{slide_range(k)[1]})", CONTRIB[k]] for k in ORDER]
            for r_, row in enumerate(rows_):
                tbl.rows[r_].height = Inches(0.75)
                for c_, val in enumerate(row):
                    cell = tbl.cell(r_, c_)
                    cell.fill.solid(); cell.fill.fore_color.rgb = rgb("FFFFFF" if r_ % 2 == 0 else "F6F7F9")
                    cell.margin_left = cell.margin_right = Inches(0.12); cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    r = cell.text_frame.paragraphs[0].add_run(); r.text = val; r.font.name = FONT
                    r.font.size = Pt(13 if r_ == 0 else 18); r.font.bold = r_ == 0 or c_ == 0
                    r.font.color.rgb = rgb(MUTED if r_ == 0 else (MEMBERS[ORDER[r_ - 1]][2] if c_ == 0 else INK2))
        elif kind == "two":
            cw = 5.9
            for j, (head, paras) in enumerate(s["cols"]):
                x = 0.6 + j * (cw + 0.3)
                box(slide, x, y0, cw, y1 - y0, "F6F7F9", radius=0.04, name=f"Column {j + 1}")
                text(slide, x + 0.3, y0 + 0.25, cw - 0.6, 0.4, [head], size=17, color=color, bold=True)
                text(slide, x + 0.3, y0 + 0.75, cw - 0.6, y1 - y0 - 0.95, paras, size=18, bullets=color, after=12)
        else:
            raise ValueError(kind)

        # footer: who is speaking among the four parts, and the slide number
        ft = slide.shapes.add_textbox(Inches(0.6), Inches(6.98), Inches(9), Inches(0.3)); ft.name = "Parts"
        tf = ft.text_frame; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        for j, k in enumerate(ORDER):
            on = k == who
            r = p.add_run(); r.text = ("● " if on else "○ ") + k + ("" if j == len(ORDER) - 1 else "      ")
            r.font.size = Pt(10.5); r.font.name = FONT; r.font.bold = on; r.font.color.rgb = rgb(MEMBERS[k][2] if on else "A3A8B1")
        text(slide, 10.7, 6.98, 2.0, 0.3, [f"{n} / {total}"], size=10.5, color=MUTED, align=PP_ALIGN.RIGHT)
        ln = slide.shapes.add_connector(1, Inches(0.6), Inches(6.85), Inches(12.73), Inches(6.85))
        ln.line.color.rgb = rgb(RULE); ln.line.width = Pt(0.75)

    prs.save(path)


def main() -> None:
    out = DOCS / "slides.html"
    out.write_text(build_html(), encoding="utf-8", newline="\n")
    print("wrote", out.relative_to(ROOT))
    try:
        import pptx  # noqa: F401
    except ImportError:
        print("python-pptx not installed: skipped docs/slides.pptx (pip install python-pptx)")
        return
    build_pptx(DOCS / "slides.pptx")
    print("wrote", (DOCS / "slides.pptx").relative_to(ROOT))
    for who in ORDER:
        a, b = slide_range(who)
        print(f"  {who:8s} slides {a}-{b}")


if __name__ == "__main__":
    main()
