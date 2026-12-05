"""Build the presentation from scripts/slides_content.py.

    python scripts/04_build_slides.py

writes
  docs/slides.html   the deck to present from: 16:9, scales to any screen. Keys: arrows / clicker to move,
                     F full screen, D live demo for the current slide (Esc returns), N speaker notes.
  docs/slides.pptx   the same slides for PowerPoint or Google Slides, with the speaker notes
                     (needs python-pptx).

Design: white background, plain topic titles, one accent colour, a figure on most slides,
a small footer with the project name and slide number. Nothing about speakers or demos
appears on the slides themselves.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from slides_content import COURSE, DATE, MEMBERS, ORDER, SLIDES  # noqa: E402

DOCS = ROOT / "docs"
INK, BODY, MUTED, RULE, ACCENT, HEAD_BG = "1A1A1A", "333333", "7A7A7A", "D9D9D9", "1F4E79", "F2F2F2"
FOOTER = "Navigating Wikipedia  |  AIM608 Networks and Semantics I"


def _ar(path: str) -> float:
    from PIL import Image
    w, h = Image.open(ROOT / path).size
    return w / h


def wide(s: dict) -> bool:
    return s["kind"] == "fig" and _ar(s["fig"]) >= 2.2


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


def html_table(t: dict) -> str:
    num = t.get("num", False)
    cls = lambda j: ' class="n"' if num and j > 0 else ""  # noqa: E731
    head = "".join(f"<th{cls(j)}>{h(c)}</th>" for j, c in enumerate(t["head"]))
    rows = "".join("<tr>" + "".join(f"<td{cls(j)}>{h(c)}</td>" for j, c in enumerate(r)) + "</tr>" for r in t["rows"])
    return f"<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>"


def html_slide(n: int, s: dict) -> str:
    kind = s["kind"]
    ul = lambda items: "<ul>" + "".join(f"<li>{h(b)}</li>" for b in items) + "</ul>"  # noqa: E731
    img = lambda: f'<img src="{html_src(s["fig"])}" alt="{html.escape(s.get("fig_alt", s["title"]))}">'  # noqa: E731
    foot = f'<div class="foot"><span>{html.escape(FOOTER)}</span><span>{n}</span></div>'
    if kind == "title":
        return (f'<section class="slide title"><div class="tl"><h1>{h(s["title"])}</h1><p class="sub">{h(s["sub"])}</p>'
                f'<p class="course">{html.escape(COURSE)}</p><p class="names">'
                + "<br>".join(f"{html.escape(MEMBERS[k][0])} <span>{MEMBERS[k][1]}</span>" for k in ORDER)
                + f'</p><p class="date">{html.escape(DATE)}</p></div><div class="tr">{img()}</div></section>')
    if kind == "end":
        return (f'<section class="slide end"><h1>{h(s["title"])}</h1><p class="sub">{h(s["sub"])}</p>'
                f'<p class="course">{html.escape(COURSE)}</p></section>')
    if kind == "degree":       # slide 6 only: objective, annotated plots, concept diagram, statistics, bars, conclusion
        stats = "".join(f'<div class="st"><b>{h(v)}</b><span>{h(lab)}</span></div>' for v, lab in s["stats"])
        bars = "".join(f'<div class="br"><span class="bl">{h(lab)}</span><span class="bt"><i style="width:{pct}%"></i></span>'
                       f'<span class="bv">{h(txt)}</span></div>' for lab, pct, txt in s["bars"])
        cap = "".join(f"<p>{h(c)}</p>" for c in s["caption"])
        return (f'<section class="slide deg"><h2>{h(s["title"])}</h2>'
                f'<p class="obj">{h(s["objective"])}</p>'
                f'<img class="concept" src="{html_src(s["concept"])}" alt="Conceptual illustration: hub-dominated and random networks">'
                f'<div class="stats">{stats}</div><div class="bars">{bars}</div>'
                f'<img class="ccdf" src="{html_src(s["fig"])}" alt="{html.escape(s.get("fig_alt", ""))}">'
                f'<div class="cap">{cap}</div><p class="concl">{h(s["conclusion"])}</p>{foot}</section>')
    if kind == "smallworld":   # slide 7 only: objective, concept diagram, table, small-world finding, random walk, conclusion
        t = s["table"]
        head = "".join(f"<th{' class=n' if j > 1 else ''}>{h(c)}</th>" for j, c in enumerate(t["head"]))
        rows = "".join(f'<tr{" class=hi" if i in t["hi"] else ""}><td>{h(r[0])}</td><td class="ex">{h(r[1])}</td>'
                       f'<td class="n">{h(r[2])}</td><td class="n">{h(r[3])}</td></tr>' for i, r in enumerate(t["rows"]))
        rw = s["rw"]
        rst = "".join(f'<div><b>{h(v)}</b><span>{h(lab)}</span></div>' for v, lab in rw["stats"])
        pct, ok, bad = rw["bar"]
        return (f'<section class="slide sw"><h2>{h(s["title"])}</h2><p class="obj">{h(s["objective"])}</p>'
                f'<img class="concept" src="{html_src(s["concept"])}" alt="Conceptual illustration of a small-world network">'
                f'<table class="swt"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'
                f'<p class="note">{h(s["table_note"])}</p>'
                f'<div class="find"><p>{h(s["sw"][0])}<br><b>{h(s["sw"][1])}</b></p>'
                f'<img src="{html_src(s["bars"])}" alt="Mean shortest path and clustering, Wikipedia against the random graph"></div>'
                f'<div class="rw"><p class="rh">{h(rw["head"])}</p><div class="rs">{rst}</div>'
                f'<div class="rb"><i style="width:{pct}%"></i></div><div class="rl"><span>{h(ok)}</span><span>{h(bad)}</span></div>'
                f'<p class="cue">{h(rw["cue"])}</p></div>'
                f'<p class="c1">{h(s["conclusion"])}</p><p class="c2">{h(s["conclusion2"])}</p>{foot}</section>')
    if kind == "centrality":   # slide 9 only: question, scatter, traffic definitions, United States, correlations, semantics
        defs = "".join(f"<p>{h(d)}</p>" for d in s["defs"])
        return (f'<section class="slide cen"><h2>{h(s["title"])}</h2><p class="obj">{h(s["objective"])}</p>'
                f'<img class="sc" src="{html_src(s["scatter"])}" alt="Observed human traffic against expected shortest-path traffic, one dot per article">'
                f'<img class="rt" src="{html_src(s["routes"])}" alt="Illustrative example: a human route and a shortest path">'
                f'<div class="defs">{defs}</div>'
                f'<img class="us" src="{html_src(s["us_bars"])}" alt="United States: observed 16.8% against expected 9.2%">'
                f'<img class="cb" src="{html_src(s["corr_bars"])}" alt="Spearman correlation of human traffic with five measures">'
                f'<p class="cn">{h(s["corr_note"])}</p>'
                f'<div class="sem"><p class="ov">Over-used by humans</p><p class="li">{" · ".join(html.escape(x) for x in s["over"])}</p>'
                f'<p class="un">Under-used by humans</p><p class="li">{" · ".join(html.escape(x) for x in s["under"])}</p>'
                f'<p class="sn">{h(s["sem_note"])}</p></div>'
                f'<p class="c1">{h(s["conclusion"])}</p><p class="c2">{h(s["conclusion2"])}</p>{foot}</section>')
    if kind == "problem":      # slide 2 only: the question in short points, a written example, the takeaway
        pts = "".join(f'<div class="pt"><b>{h(lab)}</b><p>{h(txt)}</p></div>' for lab, txt in s["points"])
        ex = s["example"]
        chain = lambda ps: '<span class="ar">→</span>'.join(  # noqa: E731
            f'<span class="c{" e" if j in (0, len(ps) - 1) else ""}">{h(p)}</span>' for j, p in enumerate(ps))
        routes = "".join(f'<div class="rt"><div class="rh"><b>{h(lab)}</b><span>{h(meta)}</span></div>'
                         f'<div class="ch">{chain(ps)}</div></div>' for lab, meta, ps in ex["routes"])
        nts = "".join(f"<li>{h(t)}</li>" for t in ex["notes"])
        return (f'<section class="slide prob"><h2>{h(s["title"])}</h2><div class="pl">{pts}</div>'
                f'<div class="ex"><h3>{h(ex["head"])}</h3>{routes}<ul class="nt">{nts}</ul></div>'
                f'<p class="tk">{h(s["takeaway"])}</p>{foot}</section>')
    if kind == "origins":      # slide 4 only: one line, then Milgram -> Watts & Strogatz -> Kleinberg as a flow
        boxes = []
        for j, (name, year, tag, pts) in enumerate(s["steps"]):
            last = j == len(s["steps"]) - 1
            inner = (f'<p class="q">{h(pts[0])}</p>' if last else ul(pts))
            boxes.append(f'<div class="bx{" kq" if last else ""}"><span class="yr">{h(year)}</span><h3>{h(name)}</h3>'
                         f'<p class="tg">{h(tag)}</p>{inner}</div>')
        flow = '<div class="arw">→</div>'.join(boxes)
        return (f'<section class="slide orig"><h2>{h(s["title"])}</h2><p class="lead">{h(s["lead"])}</p>'
                f'<div class="flow">{flow}</div>{foot}</section>')
    if kind == "kmodel":       # slide 5 only: the model and a table of three alpha values
        t = s["table"]
        head = "".join(f"<th>{h(c)}</th>" for c in t["head"])
        rows = "".join(f'<tr{" class=hi" if i in t["hi"] else ""}>' + "".join(f"<td>{h(c)}</td>" for c in r) + "</tr>"
                       for i, r in enumerate(t["rows"]))
        return (f'<section class="slide km"><h2>{h(s["title"])}</h2>{ul(s["setup"]).replace("<ul>", "<ul class=su>", 1)}'
                f'<table class="kt"><colgroup><col style="width:12%"><col style="width:23%"><col style="width:43%">'
                f'<col style="width:22%"></colgroup><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>'
                f'<p class="fn">{h(s["footnote"])}</p>{foot}</section>')
    if kind == "demo":         # slide 6 only: just the title; D opens the live demo
        return (f'<section class="slide dm"><div class="dmc"><h1>{h(s["title"])}</h1><p class="sub">{h(s["sub"])}</p></div>'
                f'{foot}</section>')
    if kind == "robust":       # slide 10 only: robustness (left) and community structure (right)
        res = "".join(f'<div class="rr"><span>{h(lab)}</span><b class="{col}">{h(val)}</b></div>' for lab, val, col in s["results"])
        st = "".join(f'<div><b>{h(v)}</b><span class="nm">{h(n)}</span><span class="ex">{h(e)}</span></div>' for v, n, e in s["stats"])
        return (f'<section class="slide rob"><h2>{h(s["title"])}</h2>'
                f'<h3 class="lh">{h(s["left_head"])}</h3><h3 class="rh">{h(s["right_head"])}</h3>'
                f'<img class="rf" src="{html_src(s["robust_fig"])}" alt="Pairs still connected and mean shortest path as articles are removed">'
                f'<div class="res">{res}</div><p class="lt">{h(s["left_takeaway"])}</p>'
                f'<img class="cf" src="{html_src(s["comm_fig"])}" alt="Illustrative example of three link communities">'
                f'<div class="cst">{st}</div><p class="rt">{h(s["right_takeaway"]).replace(", not ", ",<br>not ")}</p>{foot}</section>')
    if kind == "fig" and wide(s):
        half = (len(s["bullets"]) + 1) // 2
        body = f'<div class="body wide"><div class="figbox">{img()}</div><div class="cols">{ul(s["bullets"][:half])}{ul(s["bullets"][half:])}</div></div>'
    elif kind == "fig":
        body = f'<div class="body side"><div>{ul(s["bullets"])}</div><div class="figbox">{img()}</div></div>'
    elif kind == "table":
        body = f'<div class="body side tbl"><div>{html_table(s["table"])}</div><div>{ul(s["bullets"])}</div></div>'
    elif kind == "two":
        body = '<div class="body cols two">' + "".join(f"<div><h3>{h(t)}</h3>{ul(ps)}</div>" for t, ps in s["cols"]) + "</div>"
    elif kind == "refs":
        body = '<div class="body cols refs">' + "".join(
            f"<div><h3>{h(t)}</h3>" + "".join(f"<p>{h(p)}</p>" for p in ps) + "</div>" for t, ps in s["cols"]) + "</div>"
    else:
        raise ValueError(kind)
    return f'<section class="slide"><h2>{h(s["title"])}</h2>{body}{foot}</section>'


CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; height: 100%; background: #202020; overflow: hidden; font-family: Calibri, "Segoe UI", Carlito, sans-serif; }
#deck { position: absolute; left: 50%; top: 50%; width: 1600px; height: 900px; transform-origin: 0 0; }
.slide { position: absolute; inset: 0; display: none; flex-direction: column; padding: 54px 72px 0; background: #fff; color: #1a1a1a; }
.slide.on { display: flex; }
h1 { margin: 0; font-size: 64px; font-weight: 700; color: #1a1a1a; letter-spacing: -.01em; }
h2 { margin: 0; font-size: 42px; font-weight: 700; color: #1f4e79; line-height: 1.15; }
h3 { margin: 0 0 16px; font-size: 27px; color: #1a1a1a; }
.body { flex: 1; min-height: 0; margin: 34px 0 22px; }
ul { margin: 0; padding-left: 1.1em; display: grid; gap: 20px; }
li { font-size: 27px; line-height: 1.38; color: #333; }
li::marker { color: #1f4e79; }
sup { font-size: .62em; line-height: 0; }
.side { display: grid; grid-template-columns: minmax(0, 40fr) minmax(0, 60fr); gap: 52px; align-items: center; height: 100%; }
.side.tbl { grid-template-columns: minmax(0, 56fr) minmax(0, 44fr); }
.figbox { height: 100%; min-height: 0; display: flex; align-items: center; justify-content: center; }
.figbox img { max-width: 100%; max-height: 100%; object-fit: contain; }
.wide { display: grid; grid-template-rows: minmax(0, 1fr) auto; gap: 28px; }
.wide .figbox img { max-height: 400px; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 64px; }
.wide li, .two li { font-size: 26px; }
.two { align-content: start; margin-top: 46px; }
table { border-collapse: collapse; width: 100%; font-size: 25px; }
th { text-align: left; font-weight: 700; padding: 12px 14px; background: #f2f2f2; border-bottom: 2px solid #1a1a1a; border-top: 2px solid #1a1a1a; }
td { padding: 12px 14px; border-bottom: 1px solid #d9d9d9; color: #333; vertical-align: top; }
tbody tr:last-child td { border-bottom: 2px solid #1a1a1a; }
.n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.refs { margin-top: 40px; }
.refs p { font-size: 22px; line-height: 1.45; color: #333; margin: 0 0 16px; }
.foot { margin-top: auto; height: 54px; display: flex; align-items: center; justify-content: space-between; color: #7a7a7a; font-size: 17px; }
.title { flex-direction: row; align-items: center; gap: 56px; padding: 0 72px; }
.title .tl { flex: 1.05; }
.title .tr { flex: 1; height: 78%; display: flex; align-items: center; }
.title .tr img { max-width: 100%; max-height: 100%; object-fit: contain; }
.title .sub { font-size: 32px; color: #1f4e79; margin: 14px 0 46px; }
.title .course { font-size: 23px; color: #333; margin: 0 0 22px; }
.title .names { font-size: 24px; line-height: 1.6; color: #1a1a1a; margin: 0 0 22px; }
.title .names span { color: #7a7a7a; margin-left: 6px; }
.title .date { font-size: 20px; color: #7a7a7a; margin: 0; }
.end { justify-content: center; align-items: center; text-align: center; }
.end .sub { font-size: 36px; color: #1f4e79; margin: 18px 0 40px; }
.end .course { font-size: 20px; color: #7a7a7a; }
/* slide 6 (degree distribution): fixed positions, 120 px = 1 inch of the PowerPoint version */
.deg .obj { position: absolute; left: 90px; top: 138px; width: 1420px; margin: 0; font-size: 27px; font-style: italic; color: #333; }
.deg .concept { position: absolute; left: 90px; top: 206px; width: 546px; }
.deg .stats { position: absolute; left: 90px; top: 462px; width: 546px; display: grid; grid-template-columns: repeat(3, 1fr); row-gap: 10px; column-gap: 16px; }
.deg .st b { display: block; font-size: 34px; line-height: 1.1; color: #1f4e79; }
.deg .st span { display: block; font-size: 17px; line-height: 1.25; color: #333; }
.deg .bars { position: absolute; left: 90px; top: 650px; width: 546px; display: grid; gap: 10px; }
.deg .br { display: grid; grid-template-columns: 228px 1fr 52px; align-items: center; gap: 10px; font-size: 17px; color: #333; }
.deg .bt { height: 18px; background: #e6e6e6; display: block; }
.deg .bt i { display: block; height: 100%; background: #1f4e79; min-width: 3px; }
.deg .bv { font-weight: 700; color: #1f4e79; }
.deg .ccdf { position: absolute; left: 672px; top: 200px; width: 838px; }
.deg .cap { position: absolute; left: 672px; top: 632px; width: 838px; }
.deg .cap p { margin: 0 0 6px; font-size: 18px; line-height: 1.35; color: #555; }
.deg .concl { position: absolute; left: 90px; top: 752px; width: 1420px; margin: 0; font-size: 23px; font-weight: 700; color: #1a1a1a; line-height: 1.3; }
/* slide 7 (small-world structure): fixed positions, 120 px = 1 inch of the PowerPoint version */
.sw .obj { position: absolute; left: 90px; top: 138px; width: 1420px; margin: 0; font-size: 27px; font-style: italic; color: #333; }
.sw .concept { position: absolute; left: 86px; top: 192px; width: 336px; }
.sw .swt { position: absolute; left: 450px; top: 198px; width: 1060px; font-size: 21px; }
.sw .swt td, .sw .swt th { vertical-align: middle; }
.sw .swt th { padding: 8px 12px; font-size: 19px; }
.sw .swt td { padding: 9px 12px; color: #1a1a1a; font-weight: 600; }
.sw .swt td.ex { font-weight: 400; color: #555; font-size: 18px; }
.sw .swt td.n { font-size: 23px; }
.sw .swt tr.hi td { background: #e8f0f8; font-weight: 700; color: #1f4e79; }
.sw .swt tr.hi td.ex { font-weight: 400; color: #333; }
.sw .note { position: absolute; left: 450px; top: 474px; width: 1060px; margin: 0; font-size: 16.5px; line-height: 1.35; color: #555; }
.sw .find { position: absolute; left: 90px; top: 536px; width: 702px; }
.sw .find p { margin: 0 0 8px; font-size: 22px; line-height: 1.3; color: #1a1a1a; }
.sw .find b { color: #1f4e79; }
.sw .find img { width: 702px; display: block; }
.sw .rw { position: absolute; left: 834px; top: 536px; width: 676px; }
.sw .rh { margin: 0 0 8px; font-size: 18px; font-weight: 700; color: #1a1a1a; }
.sw .rs { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.sw .rs b { display: block; font-size: 38px; line-height: 1.05; color: #1f4e79; }
.sw .rs span { font-size: 17px; color: #333; }
.sw .rb { margin-top: 12px; height: 22px; background: #c9c9c9; }
.sw .rb i { display: block; height: 100%; background: #1f4e79; min-width: 4px; }
.sw .rl { display: flex; justify-content: space-between; font-size: 16px; color: #333; margin-top: 4px; }
.sw .rl span:first-child { color: #1f4e79; font-weight: 700; }
.sw .cue { margin: 8px 0 0; font-size: 15.5px; font-style: italic; color: #777; }
.sw .c1 { position: absolute; left: 90px; top: 734px; width: 1420px; margin: 0; font-size: 29px; font-weight: 700; color: #1a1a1a; }
.sw .c2 { position: absolute; left: 90px; top: 776px; width: 1420px; margin: 0; font-size: 21px; font-style: italic; color: #444; }
/* slide 9 (centrality and human navigation): fixed positions, 120 px = 1 inch of the PowerPoint version */
.cen .obj { position: absolute; left: 90px; top: 138px; width: 1420px; margin: 0; font-size: 27px; font-style: italic; color: #333; }
.cen .sc { position: absolute; left: 86px; top: 194px; width: 654px; }
.cen .rt { position: absolute; left: 774px; top: 196px; width: 360px; }
.cen .defs { position: absolute; left: 1146px; top: 200px; width: 364px; }
.cen .defs p { margin: 0 0 10px; font-size: 17.5px; line-height: 1.3; color: #333; }
.cen .us { position: absolute; left: 774px; top: 376px; width: 732px; }
.cen .cb { position: absolute; left: 774px; top: 498px; width: 372px; }
.cen .cn { position: absolute; left: 774px; top: 694px; width: 400px; margin: 0; font-size: 16px; font-style: italic; color: #555; }
.cen .sem { position: absolute; left: 1198px; top: 500px; width: 312px; }
.cen .sem p { margin: 0; }
.cen .ov { font-size: 19px; font-weight: 700; color: #e34948; }
.cen .un { font-size: 19px; font-weight: 700; color: #7a7a7a; margin-top: 10px !important; }
.cen .li { font-size: 21px; color: #1a1a1a; margin-top: 2px !important; }
.cen .sn { font-size: 16.5px; line-height: 1.3; color: #444; margin-top: 12px !important; }
.cen .c1 { position: absolute; left: 90px; top: 738px; width: 1420px; margin: 0; font-size: 29px; font-weight: 700; color: #1a1a1a; }
.cen .c2 { position: absolute; left: 90px; top: 780px; width: 1420px; margin: 0; font-size: 21px; font-style: italic; color: #444; }
/* slide 2 (problem statement): fixed positions, 120 px = 1 inch of the PowerPoint version */
.prob .pl { position: absolute; left: 90px; top: 150px; width: 690px; display: grid; gap: 20px; }
.prob .pt > b { display: block; font-size: 21px; color: #1f4e79; letter-spacing: .01em; }
.prob .pt p { margin: 3px 0 0; font-size: 24px; line-height: 1.32; color: #333; }
.prob .pt p b { color: #1a1a1a; }
.prob .ex { position: absolute; left: 840px; top: 150px; width: 670px; background: #f5f8fb; border: 1px solid #d6e2ee;
  border-left: 6px solid #1f4e79; padding: 24px 30px 18px; }
.prob .ex h3 { font-size: 28px; color: #1a1a1a; margin: 0 0 18px; }
.prob .rt { margin: 0 0 20px; }
.prob .rh { display: flex; align-items: baseline; gap: 12px; margin-bottom: 8px; }
.prob .rh b { font-size: 21px; color: #1f4e79; }
.prob .rh span { font-size: 18px; color: #666; }
.prob .ch { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 6px; }
.prob .ch .c { background: #fff; border: 1px solid #c9d6e3; border-radius: 6px; padding: 4px 11px; font-size: 21px; color: #333; }
.prob .ch .c.e { font-weight: 700; color: #1a1a1a; }
.prob .ch .ar { color: #7a7a7a; font-size: 20px; }
.prob .nt { margin: 6px 0 0; padding: 14px 0 0 1.1em; border-top: 1px solid #d6e2ee; gap: 8px; }
.prob .nt li { font-size: 20px; line-height: 1.35; }
.prob .tk { position: absolute; left: 90px; top: 760px; width: 1420px; margin: 0; font-size: 25px; font-weight: 700; color: #1a1a1a; }
/* slide 4 (background): a horizontal flow of three boxes */
.orig .lead { position: absolute; left: 90px; top: 150px; width: 1420px; margin: 0; font-size: 28px; line-height: 1.35; color: #333; }
.orig .flow { position: absolute; left: 90px; top: 262px; width: 1420px; display: grid; grid-template-columns: 1fr 64px 1fr 64px 1fr; align-items: stretch; }
.orig .bx { border: 2px solid #1f4e79; border-radius: 10px; padding: 24px 26px 26px; background: #fff; min-height: 430px; }
.orig .yr { display: inline-block; font-size: 19px; color: #fff; background: #1f4e79; border-radius: 4px; padding: 2px 10px; }
.orig .bx h3 { font-size: 31px; color: #1f4e79; margin: 14px 0 2px; }
.orig .tg { margin: 0 0 18px; font-size: 21px; font-style: italic; color: #666; }
.orig .bx ul { gap: 14px; }
.orig .bx li { font-size: 23px; line-height: 1.36; }
.orig .bx.kq { background: #1f4e79; }
.orig .bx.kq .yr { background: #fff; color: #1f4e79; }
.orig .bx.kq h3 { color: #fff; }
.orig .bx.kq .tg { color: #c9d9ea; }
.orig .q { margin: 8px 0 0; font-size: 28px; line-height: 1.4; color: #fff; }
.orig .q b { color: #fff; text-decoration: underline; text-underline-offset: 4px; }
.orig .arw { align-self: center; text-align: center; font-size: 52px; color: #1f4e79; }
/* slide 5 (Kleinberg's model): setup and a table of alpha */
.km .su { position: absolute; left: 90px; top: 160px; width: 1420px; grid-template-columns: 1fr 1fr; gap: 22px 64px; }
.km .su li { font-size: 25px; line-height: 1.38; }
.km .kt { position: absolute; left: 90px; top: 392px; width: 1420px; table-layout: fixed; font-size: 25px; }
.km .kt th { padding: 14px 16px; font-size: 22px; }
.km .kt td { padding: 22px 16px; vertical-align: middle; line-height: 1.32; }
.km .kt td:first-child { font-weight: 700; color: #1a1a1a; white-space: nowrap; }
.km .kt td:nth-child(2) { font-variant-numeric: tabular-nums; white-space: nowrap; }
.km .kt td:last-child { font-weight: 700; }
.km .kt tr.hi td { background: #e8f0f8; color: #1f4e79; }
.km .fn { position: absolute; left: 90px; top: 704px; width: 1420px; margin: 0; font-size: 18px; color: #666; }
/* slide 6 (live demo): the title only */
.dm .dmc { flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }
.dm .sub { font-size: 36px; color: #1f4e79; margin: 18px 0 0; }
/* slide 10 (robustness and community structure): fixed positions, 120 px = 1 inch of the PowerPoint version */
.rob h3 { position: absolute; top: 172px; margin: 0; font-size: 30px; color: #1a1a1a; }
.rob .lh { left: 90px; } .rob .rh { left: 840px; }
.rob .rf { position: absolute; left: 86px; top: 230px; width: 690px; }
.rob .res { position: absolute; left: 90px; top: 562px; width: 690px; display: grid; gap: 8px; }
.rob .rr { display: grid; grid-template-columns: 320px 1fr; font-size: 22px; color: #444; align-items: baseline; }
.rob .rr b { font-size: 25px; } .rob .rr b.red { color: #e34948; } .rob .rr b.grey { color: #7a7a7a; }
.rob .lt { position: absolute; left: 90px; top: 700px; width: 690px; margin: 0; font-size: 25px; font-weight: 700; color: #1a1a1a; line-height: 1.3; }
.rob .cf { position: absolute; left: 836px; top: 234px; width: 670px; }
.rob .cst { position: absolute; left: 840px; top: 534px; width: 670px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; }
.rob .cst b { display: block; font-size: 50px; line-height: 1.05; color: #1f4e79; }
.rob .cst .nm { display: block; font-size: 21px; font-weight: 700; color: #1a1a1a; }
.rob .cst .ex { display: block; font-size: 17.5px; line-height: 1.3; color: #444; }
.rob .rt { position: absolute; left: 840px; top: 700px; width: 670px; margin: 0; font-size: 25px; font-weight: 700; color: #1a1a1a; line-height: 1.3; }
#live { position: fixed; inset: 0; background: #fff; display: flex; visibility: hidden; z-index: 5; }
#live.on { visibility: visible; }
#live iframe { flex: 1; border: 0; width: 100%; height: 100%; }
#back { position: fixed; right: 12px; bottom: 12px; z-index: 6; font: 13px Calibri, "Segoe UI", sans-serif; color: #555; background: rgba(255,255,255,.85);
  border: 1px solid #ccc; border-radius: 4px; padding: 4px 10px; cursor: pointer; display: none; }
#live.on ~ #back { display: block; }
#notes { position: fixed; left: 0; right: 0; bottom: 0; max-height: 45vh; overflow: auto; background: rgba(20,20,20,.96); color: #eee;
  font: 17px/1.5 Calibri, "Segoe UI", sans-serif; padding: 16px 26px 20px; white-space: pre-wrap; display: none; z-index: 7; }
#notes.on { display: block; }
#notes .h { color: #aaa; font-size: 14px; margin-bottom: 6px; }
#notes .do { color: #ffd65c; }
@media print {
  html, body { background: #fff; overflow: visible; height: auto; }
  #deck { position: static; transform: none !important; width: 1600px; height: auto; }
  .slide { display: flex !important; position: relative; width: 1600px; height: 900px; break-after: page; }
  #live, #notes, #back { display: none !important; }
  @page { size: 1600px 900px; margin: 0; }
}
"""

JS = """
const slides = [...document.querySelectorAll(".slide")], META = __META__, PART_MIN = __MIN__;
const deck = document.getElementById("deck"), live = document.getElementById("live"), frame = document.getElementById("demo");
const notes = document.getElementById("notes");
let i = Math.min(Math.max((parseInt(location.hash.slice(1)) || 1) - 1, 0), slides.length - 1);
let demoReady = false, pending = null; const partStart = {};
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
  if (who !== "All" && !(who in partStart)) partStart[who] = Date.now();
  renderNotes();
}
const esc = (t) => t.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
function renderNotes() {      // notes, the demo instruction and the speaker's time: for the presenter only (key N)
  const m = META[i], t0 = partStart[m.who];
  const time = t0 ? ` · ${Math.floor((Date.now() - t0) / 60000)} of ${PART_MIN} min used` : "";
  notes.innerHTML = `<div class="h">Slide ${i + 1} · ${m.who === "All" ? "everyone" : m.who}${time} · N to hide</div>` +
    (m.demo ? `<div class="do">Demo (press D): ${esc(m.demo.do || m.demo.label)}</div>` : "") + esc(m.notes);
}
setInterval(() => { if (notes.classList.contains("on")) renderNotes(); }, 15000);
function send(scene) {
  const msg = { type: "scene", scene: Object.assign({ theme: "light" }, scene) };
  if (demoReady) frame.contentWindow.postMessage(msg, "*"); else pending = msg;
}
function openLive() { const m = META[i]; if (!m.demo) return; live.classList.add("on"); send(m.demo.scene); frame.focus(); }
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
  else if ((k === "n" || k === "N") && META.some((m) => m.notes)) { notes.classList.toggle("on"); renderNotes(); }   // no notes: N does nothing
  else if (k === "f" || k === "F") fullscreen();
  else if (k === "Escape") notes.classList.remove("on");
}
function fullscreen() { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen(); }
addEventListener("keydown", (e) => { if (e.ctrlKey || e.metaKey || e.altKey) return; key(e.key); if ([" ", "PageDown", "PageUp"].includes(e.key)) e.preventDefault(); });
document.addEventListener("click", (e) => {
  if (e.target.closest("#live, #notes, #back, button, a")) return;
  show(i + (e.clientX > innerWidth / 2 ? 1 : -1));
});
document.getElementById("back").onclick = closeLive;
show(i);
if (new URLSearchParams(location.search).has("live")) openLive();   // slides.html?live#7 opens slide 7's demo
"""


def build_html() -> str:
    meta = [{"who": s["who"], "notes": s.get("notes", "").strip(), "demo": s.get("demo")} for s in SLIDES]
    body = "\n".join(html_slide(n, s) for n, s in enumerate(SLIDES, 1))
    js = JS.replace("__META__", json.dumps(meta, ensure_ascii=False)).replace("__MIN__", "6")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Navigating Wikipedia</title>
<!-- Generated by scripts/04_build_slides.py from scripts/slides_content.py. Edit those, not this file.
     Keys: arrows or clicker to move, F full screen, D live demo for this slide (Esc returns), N speaker notes. -->
<style>{CSS}</style>
</head>
<body>
<div id="deck">
{body}
</div>
<div id="live"><iframe id="demo" src="../demo/index.html?embed" title="Live demo"></iframe></div>
<button id="back">Back to slides (Esc)</button>
<div id="notes"></div>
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
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Inches, Pt

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    prs.core_properties.title = "Navigating Wikipedia"
    prs.core_properties.subject = COURSE
    prs.core_properties.author = ", ".join(MEMBERS[k][0] for k in ORDER)
    blank = prs.slide_layouts[6]
    FONT = "Calibri"
    rgb = RGBColor.from_string

    def bulletize(p, indent=0.26):
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(int(Inches(indent)))); pPr.set("indent", str(-int(Inches(indent))))
        clr = etree.SubElement(pPr, qn("a:buClr")); etree.SubElement(clr, qn("a:srgbClr")).set("val", ACCENT)
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")

    def text(slide, x, y, w, hgt, paras, size=20, color=BODY, bold=False, bullets=False, after=12, align=None,
             anchor=MSO_ANCHOR.TOP, name=None):
        tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(hgt))
        if name:
            tb.name = name
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for j, para in enumerate(paras):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            for t, b, it, sup in runs(para):
                r = p.add_run(); r.text = t
                f = r.font; f.size = Pt(size); f.name = FONT; f.bold = bold or b; f.italic = it; f.color.rgb = rgb(color)
                if sup:
                    r._r.get_or_add_rPr().set("baseline", "30000")
            p.space_after = Pt(after)
            if align is not None:
                p.alignment = align
            if bullets:
                bulletize(p)
        return tb

    def picture(slide, path, x, y, w, hgt):
        iw, ih = Image.open(ROOT / path).size
        scale = min(w / iw, hgt / ih)
        pw, ph = iw * scale, ih * scale
        return slide.shapes.add_picture(str(ROOT / path), Inches(x + (w - pw) / 2), Inches(y + (hgt - ph) / 2), Inches(pw), Inches(ph))

    LN_ORDER = ["a:lnL", "a:lnR", "a:lnT", "a:lnB"]

    def border(cell, tag, width_pt, color):
        """Set one cell border; keeps the schema order lnL, lnR, lnT, lnB before any fill."""
        tcPr = cell._tc.get_or_add_tcPr()
        for old in tcPr.findall(qn(tag)):
            tcPr.remove(old)
        ln = etree.Element(qn(tag), w=str(int(Pt(width_pt))), cap="flat", cmpd="sng", algn="ctr")
        if width_pt == 0:
            etree.SubElement(ln, qn("a:noFill"))
        else:
            sf = etree.SubElement(ln, qn("a:solidFill")); etree.SubElement(sf, qn("a:srgbClr")).set("val", color)
        later = [tcPr.find(qn(t)) for t in LN_ORDER[LN_ORDER.index(tag) + 1:]] + [tcPr.find(qn("a:solidFill")), tcPr.find(qn("a:noFill"))]
        later = [e for e in later if e is not None]
        if later:
            later[0].addprevious(ln)
        else:
            tcPr.append(ln)

    def table(slide, t, x, y, widths):
        nr, nc = len(t["rows"]) + 1, len(t["head"])
        rh = 0.55
        shp = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(sum(widths)), Inches(rh * nr)); shp.name = "Table"
        tbl = shp.table; tbl.first_row = True; tbl.horz_banding = False
        for j, wd in enumerate(widths):
            tbl.columns[j].width = Inches(wd)
        num = t.get("num", False)
        for r_ in range(nr):
            tbl.rows[r_].height = Inches(rh)
            for c_ in range(nc):
                cell = tbl.cell(r_, c_)
                cell.fill.solid(); cell.fill.fore_color.rgb = rgb(HEAD_BG if r_ == 0 else "FFFFFF")
                cell.margin_left = cell.margin_right = Inches(0.12); cell.margin_top = cell.margin_bottom = Inches(0.05)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                border(cell, "a:lnL", 0, "")
                border(cell, "a:lnR", 0, "")
                border(cell, "a:lnT", 1.5 if r_ <= 1 else 0.5, INK if r_ <= 1 else RULE)
                border(cell, "a:lnB", 1.5 if r_ in (0, nr - 1) else 0.5, INK if r_ in (0, nr - 1) else RULE)
                val = t["head"][c_] if r_ == 0 else t["rows"][r_ - 1][c_]
                tf = cell.text_frame; tf.word_wrap = True
                p = tf.paragraphs[0]
                if num and c_ > 0:
                    p.alignment = PP_ALIGN.RIGHT
                r = p.add_run(); r.text = val; r.font.name = FONT; r.font.size = Pt(16)
                r.font.bold = r_ == 0; r.font.color.rgb = rgb(INK if r_ == 0 else BODY)

    for n, s in enumerate(SLIDES, 1):
        slide = prs.slides.add_slide(blank)
        kind = s["kind"]
        if s.get("notes"):                  # a deck built without notes gets no notes pages
            demo = f"DEMO (press D in slides.html): {s['demo'].get('do') or s['demo']['label']}\n\n" if s.get("demo") else ""
            slide.notes_slide.notes_text_frame.text = demo + s.get("notes", "").strip()

        if kind == "title":
            text(slide, 0.75, 1.55, 6.6, 0.95, [s["title"]], size=44, color=INK, bold=True, name="Title")
            text(slide, 0.75, 2.5, 6.6, 0.5, [s["sub"]], size=22, color=ACCENT)
            text(slide, 0.75, 3.35, 6.6, 0.4, [COURSE], size=15, color=BODY)
            text(slide, 0.75, 3.95, 6.6, 1.6, [f"{MEMBERS[k][0]}  ({MEMBERS[k][1]})" for k in ORDER], size=16, color=INK, after=4)
            text(slide, 0.75, 5.75, 6.6, 0.35, [DATE], size=13, color=MUTED)
            picture(slide, s["fig"], 7.45, 1.0, 5.3, 5.5)
            continue
        if kind == "end":
            text(slide, 0.75, 2.6, 11.83, 1.0, [s["title"]], size=44, color=INK, bold=True, align=PP_ALIGN.CENTER, name="Title")
            text(slide, 0.75, 3.65, 11.83, 0.6, [s["sub"]], size=26, color=ACCENT, align=PP_ALIGN.CENTER)
            text(slide, 0.75, 6.6, 11.83, 0.35, [COURSE], size=12, color=MUTED, align=PP_ALIGN.CENTER)
            continue
        if kind == "demo":      # slide 6 only: the title; the demo runs from demo/index.html
            text(slide, 0.75, 2.75, 11.83, 1.0, [s["title"]], size=44, color=INK, bold=True, align=PP_ALIGN.CENTER, name="Title")
            text(slide, 0.75, 3.8, 11.83, 0.6, [s["sub"]], size=26, color=ACCENT, align=PP_ALIGN.CENTER)
            text(slide, 0.75, 7.0, 9.0, 0.3, [FOOTER], size=10, color=MUTED, name="Footer")
            text(slide, 10.6, 7.0, 1.98, 0.3, [str(n)], size=10, color=MUTED, align=PP_ALIGN.RIGHT, name="Slide number")
            continue

        text(slide, 0.75, 0.5, 11.83, 0.8, [s["title"]], size=30, color=ACCENT, bold=True, name="Title")
        y0, y1 = 1.6, 6.75
        if kind == "degree":    # slide 6 only
            text(slide, 0.75, 1.15, 11.83, 0.4, [s["objective"]], size=16, color=BODY, name="Objective")
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
            picture(slide, s["concept"], 0.75, 1.72, 4.55, 2.05)
            cw, rh = 1.52, 0.74
            for j, (val, lab) in enumerate(s["stats"]):
                x, y = 0.75 + (j % 3) * cw, 3.86 + (j // 3) * rh
                text(slide, x, y, cw - 0.1, 0.36, [val], size=20, color=ACCENT, bold=True, after=0)
                text(slide, x, y + 0.34, cw - 0.12, 0.4, [lab], size=10, color=BODY, after=0)
            from pptx.enum.shapes import MSO_SHAPE
            for j, (lab, pct, txt) in enumerate(s["bars"]):
                y = 5.45 + j * 0.3
                text(slide, 0.75, y, 1.9, 0.26, [lab], size=10.5, color=BODY, after=0, anchor=MSO_ANCHOR.MIDDLE)
                for w_, col in [(2.05, "E6E6E6"), (max(0.03, 2.05 * pct / 100), ACCENT)]:
                    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(2.7), Inches(y + 0.055), Inches(w_), Inches(0.15))
                    r.fill.solid(); r.fill.fore_color.rgb = rgb(col); r.line.fill.background(); r.shadow.inherit = False
                text(slide, 4.83, y, 0.5, 0.26, [txt], size=10.5, color=ACCENT, bold=True, after=0, anchor=MSO_ANCHOR.MIDDLE)
            picture(slide, s["fig"], 5.6, 1.67, 6.98, 3.55)
            text(slide, 5.6, 5.3, 6.98, 0.8, s["caption"], size=11, color="555555", after=4)
            head, _, tail = s["conclusion"].partition(", where ")     # two balanced lines
            text(slide, 0.75, 6.12, 11.83, 0.62, [head + ",", "where " + tail] if tail else [s["conclusion"]],
                 size=15, color=INK, bold=True, after=0)
        elif kind == "smallworld":   # slide 7 only
            from pptx.enum.shapes import MSO_SHAPE
            text(slide, 0.75, 1.15, 11.83, 0.4, [s["objective"]], size=16, color=BODY, name="Objective")
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
            picture(slide, s["concept"], 0.72, 1.6, 2.8, 2.8)
            t = s["table"]; widths = [2.25, 3.7, 1.35, 1.53]; nr = len(t["rows"]) + 1
            shp = slide.shapes.add_table(nr, 4, Inches(3.75), Inches(1.65), Inches(sum(widths)), Inches(0.46 * nr)); shp.name = "Table"
            tbl = shp.table; tbl.first_row = True; tbl.horz_banding = False
            for j, wd in enumerate(widths):
                tbl.columns[j].width = Inches(wd)
            for r_ in range(nr):
                tbl.rows[r_].height = Inches(0.46)
                hi = r_ > 0 and (r_ - 1) in t["hi"]
                for c_ in range(4):
                    cell = tbl.cell(r_, c_)
                    cell.fill.solid(); cell.fill.fore_color.rgb = rgb(HEAD_BG if r_ == 0 else "E8F0F8" if hi else "FFFFFF")
                    cell.margin_left = cell.margin_right = Inches(0.1); cell.margin_top = cell.margin_bottom = Inches(0.03)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    border(cell, "a:lnL", 0, ""); border(cell, "a:lnR", 0, "")
                    border(cell, "a:lnT", 1.5 if r_ <= 1 else 0.5, INK if r_ <= 1 else RULE)
                    border(cell, "a:lnB", 1.5 if r_ in (0, nr - 1) else 0.5, INK if r_ in (0, nr - 1) else RULE)
                    val = t["head"][c_] if r_ == 0 else t["rows"][r_ - 1][c_]
                    p = cell.text_frame.paragraphs[0]; cell.text_frame.word_wrap = True
                    if c_ > 1:
                        p.alignment = PP_ALIGN.RIGHT
                    r = p.add_run(); r.text = val; r.font.name = FONT
                    r.font.size = Pt(12 if r_ == 0 else 11 if c_ == 1 else 14 if c_ > 1 else 13)
                    r.font.bold = r_ == 0 or (c_ != 1 and (hi or c_ == 0))
                    r.font.color.rgb = rgb(INK if r_ == 0 else ("555555" if c_ == 1 else ACCENT if hi else INK))
            text(slide, 3.75, 4.0, 8.83, 0.4, [s["table_note"]], size=10.5, color="555555", after=0)
            text(slide, 0.75, 4.45, 5.85, 0.6, [s["sw"][0], s["sw"][1]], size=14, color=INK, after=0)
            slide.shapes[-1].text_frame.paragraphs[1].runs[0].font.bold = True
            slide.shapes[-1].text_frame.paragraphs[1].runs[0].font.color.rgb = rgb(ACCENT)
            picture(slide, s["bars"], 0.75, 5.0, 5.85, 1.1)
            rw = s["rw"]
            text(slide, 6.95, 4.45, 5.63, 0.3, [rw["head"]], size=12, color=INK, bold=True, after=0)
            for j, (val, lab) in enumerate(rw["stats"]):
                text(slide, 6.95 + j * 2.85, 4.75, 2.7, 0.4, [val], size=24, color=ACCENT, bold=True, after=0)
                text(slide, 6.95 + j * 2.85, 5.17, 2.7, 0.25, [lab], size=11, color=BODY, after=0)
            pct, ok, bad = rw["bar"]
            for x_, w_, col in [(6.95, 5.63, "C9C9C9"), (6.95, max(0.04, 5.63 * pct / 100), ACCENT)]:
                r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x_), Inches(5.5), Inches(w_), Inches(0.18))
                r.fill.solid(); r.fill.fore_color.rgb = rgb(col); r.line.fill.background(); r.shadow.inherit = False
            text(slide, 6.95, 5.72, 2.5, 0.25, [ok], size=10.5, color=ACCENT, bold=True, after=0)
            text(slide, 9.3, 5.72, 3.28, 0.25, [bad], size=10.5, color=BODY, after=0, align=PP_ALIGN.RIGHT)
            text(slide, 6.95, 5.98, 5.63, 0.25, [rw["cue"]], size=10, color="777777", after=0)
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
            text(slide, 0.75, 6.12, 11.83, 0.36, [s["conclusion"]], size=17, color=INK, bold=True, after=0)
            text(slide, 0.75, 6.47, 11.83, 0.3, [s["conclusion2"]], size=12.5, color="444444", after=0)
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
        elif kind == "centrality":   # slide 9 only
            text(slide, 0.75, 1.15, 11.83, 0.4, [s["objective"]], size=16, color=BODY, name="Objective")
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
            picture(slide, s["scatter"], 0.72, 1.6, 5.45, 4.45)
            picture(slide, s["routes"], 6.45, 1.62, 3.0, 1.43)
            text(slide, 9.55, 1.66, 3.03, 1.4, s["defs"], size=10.5, color=BODY, after=6)
            picture(slide, s["us_bars"], 6.45, 3.12, 6.1, 0.95)
            picture(slide, s["corr_bars"], 6.45, 4.15, 3.1, 1.6)
            text(slide, 6.45, 5.78, 3.35, 0.25, [s["corr_note"]], size=10, color="555555", after=0)
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
            text(slide, 9.98, 4.17, 2.6, 0.28, ["Over-used by humans"], size=11.5, color="E34948", bold=True, after=0)
            text(slide, 9.98, 4.45, 2.6, 0.3, [" · ".join(s["over"])], size=12.5, color=INK, after=0)
            text(slide, 9.98, 4.85, 2.6, 0.28, ["Under-used by humans"], size=11.5, color="7A7A7A", bold=True, after=0)
            text(slide, 9.98, 5.13, 2.6, 0.3, [" · ".join(s["under"])], size=12.5, color=INK, after=0)
            text(slide, 9.98, 5.5, 2.6, 0.55, [s["sem_note"]], size=10, color="444444", after=0)
            text(slide, 0.75, 6.15, 11.83, 0.36, [s["conclusion"]], size=17, color=INK, bold=True, after=0)
            text(slide, 0.75, 6.5, 11.83, 0.3, [s["conclusion2"]], size=12.5, color="444444", after=0)
            slide.shapes[-1].text_frame.paragraphs[0].runs[0].font.italic = True
        elif kind == "problem":     # slide 2 only
            from pptx.enum.shapes import MSO_SHAPE

            def box(x, y, w, hgt, fill, line=None, shape=MSO_SHAPE.RECTANGLE):
                r = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(hgt))
                r.fill.solid(); r.fill.fore_color.rgb = rgb(fill); r.shadow.inherit = False
                if line:
                    r.line.color.rgb = rgb(line); r.line.width = Pt(0.75)
                else:
                    r.line.fill.background()
                return r
            for j, (lab, txt) in enumerate(s["points"]):
                y = 1.25 + j * 1.0
                text(slide, 0.75, y, 5.75, 0.28, [lab], size=13, color=ACCENT, bold=True, after=0)
                text(slide, 0.75, y + 0.28, 5.75, 0.62, [txt], size=16, color=BODY, after=0)
            ex = s["example"]
            box(7.0, 1.25, 5.58, 3.55, "F5F8FB", "D6E2EE"); box(7.0, 1.25, 0.05, 3.55, ACCENT)
            text(slide, 7.3, 1.42, 5.1, 0.4, [ex["head"]], size=19, color=INK, bold=True, after=0)
            y = 1.95
            for lab, meta, ps in ex["routes"]:
                text(slide, 7.3, y, 5.1, 0.28, [f"**{lab}**   {meta}"], size=13, color=ACCENT, after=0)
                chain = " → ".join(f"**{p_}**" if j in (0, len(ps) - 1) else p_ for j, p_ in enumerate(ps))
                text(slide, 7.3, y + 0.3, 5.1, 0.55, [chain], size=15, color=BODY, after=0)
                y += 0.92
            text(slide, 7.3, y + 0.02, 5.1, 0.85, ex["notes"], size=13, color=BODY, bullets=True, after=4)
            text(slide, 0.75, 6.38, 11.83, 0.4, [s["takeaway"]], size=17, color=INK, bold=True, after=0)
        elif kind == "origins":     # slide 4 only
            from pptx.enum.shapes import MSO_SHAPE
            text(slide, 0.75, 1.25, 11.83, 0.45, [s["lead"]], size=19, color=BODY, after=0)
            bw, gap, by, bh = 3.59, 0.53, 2.15, 3.6
            for j, (name, year, tag, pts) in enumerate(s["steps"]):
                last = j == len(s["steps"]) - 1
                x = 0.75 + j * (bw + gap)
                r = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(by), Inches(bw), Inches(bh))
                r.adjustments[0] = 0.04
                r.fill.solid(); r.fill.fore_color.rgb = rgb(ACCENT if last else "FFFFFF")
                r.line.color.rgb = rgb(ACCENT); r.line.width = Pt(1.5); r.shadow.inherit = False
                fg = "FFFFFF" if last else ACCENT
                text(slide, x + 0.22, by + 0.2, bw - 0.44, 0.3, [year], size=12, color=fg, bold=True, after=0)
                text(slide, x + 0.22, by + 0.5, bw - 0.44, 0.45, [name], size=22, color=fg, bold=True, after=0)
                text(slide, x + 0.22, by + 0.95, bw - 0.44, 0.3, [f"*{tag}*"], size=13, color="C9D9EA" if last else "666666", after=0)
                if last:
                    text(slide, x + 0.22, by + 1.4, bw - 0.44, bh - 1.6, pts, size=18, color="FFFFFF", after=0)
                else:
                    text(slide, x + 0.22, by + 1.4, bw - 0.44, bh - 1.6, pts, size=14.5, color=BODY, bullets=True, after=8)
                if not last:
                    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + bw + 0.1), Inches(by + bh / 2 - 0.15), Inches(gap - 0.2), Inches(0.3))
                    a.fill.solid(); a.fill.fore_color.rgb = rgb(ACCENT); a.line.fill.background(); a.shadow.inherit = False
        elif kind == "kmodel":      # slide 5 only
            su = s["setup"]
            text(slide, 0.75, 1.33, 5.75, 1.6, su[0::2], size=17, color=BODY, bullets=True, after=10)
            text(slide, 6.85, 1.33, 5.73, 1.6, su[1::2], size=17, color=BODY, bullets=True, after=10)
            t = s["table"]; widths = [1.42, 2.72, 5.09, 2.6]; nr = len(t["rows"]) + 1
            shp = slide.shapes.add_table(nr, 4, Inches(0.75), Inches(3.27), Inches(sum(widths)), Inches(0.5 + 0.75 * (nr - 1))); shp.name = "Table"
            tbl = shp.table; tbl.first_row = True; tbl.horz_banding = False
            for j, wd in enumerate(widths):
                tbl.columns[j].width = Inches(wd)
            for r_ in range(nr):
                tbl.rows[r_].height = Inches(0.5 if r_ == 0 else 0.75)
                hi = r_ > 0 and (r_ - 1) in t["hi"]
                for c_ in range(4):
                    cell = tbl.cell(r_, c_)
                    cell.fill.solid(); cell.fill.fore_color.rgb = rgb(HEAD_BG if r_ == 0 else "E8F0F8" if hi else "FFFFFF")
                    cell.margin_left = cell.margin_right = Inches(0.13); cell.margin_top = cell.margin_bottom = Inches(0.05)
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    border(cell, "a:lnL", 0, ""); border(cell, "a:lnR", 0, "")
                    border(cell, "a:lnT", 1.5 if r_ <= 1 else 0.5, INK if r_ <= 1 else RULE)
                    border(cell, "a:lnB", 1.5 if r_ in (0, nr - 1) else 0.5, INK if r_ in (0, nr - 1) else RULE)
                    val = t["head"][c_] if r_ == 0 else t["rows"][r_ - 1][c_]
                    p = cell.text_frame.paragraphs[0]; cell.text_frame.word_wrap = True
                    r = p.add_run(); r.text = val; r.font.name = FONT
                    r.font.size = Pt(15 if r_ == 0 else 17)
                    r.font.bold = r_ == 0 or c_ in (0, 3)
                    r.font.color.rgb = rgb(INK if r_ == 0 else ACCENT if hi else INK if c_ in (0, 3) else BODY)
            text(slide, 0.75, 6.18, 11.83, 0.3, [s["footnote"]], size=12, color="666666", after=0)
        elif kind == "robust":   # slide 10 only
            text(slide, 0.75, 1.42, 5.75, 0.45, [s["left_head"]], size=19, color=INK, bold=True, name="Robustness heading")
            text(slide, 7.0, 1.42, 5.58, 0.45, [s["right_head"]], size=19, color=INK, bold=True, name="Community heading")
            picture(slide, s["robust_fig"], 0.72, 1.92, 5.75, 2.6)
            for j, (lab, val, col) in enumerate(s["results"]):
                y = 4.68 + j * 0.34
                text(slide, 0.75, y, 2.65, 0.3, [lab], size=13, color="444444", after=0)
                text(slide, 3.42, y - 0.02, 3.0, 0.32, [val], size=15, color="E34948" if col == "red" else "7A7A7A", bold=True, after=0)
            text(slide, 0.75, 5.83, 5.75, 0.62, [s["left_takeaway"]], size=15, color=INK, bold=True, after=0)
            picture(slide, s["comm_fig"], 6.97, 1.95, 5.58, 2.2)
            cw = 5.58 / 3
            for j, (val, nm, ex) in enumerate(s["stats"]):
                x = 7.0 + j * cw
                text(slide, x, 4.42, cw - 0.12, 0.55, [val], size=30, color=ACCENT, bold=True, after=0)
                text(slide, x, 4.98, cw - 0.12, 0.3, [nm], size=12.5, color=INK, bold=True, after=0)
                text(slide, x, 5.26, cw - 0.15, 0.48, [ex], size=10.5, color="444444", after=0)
            rt_head, _, rt_tail = s["right_takeaway"].partition(", not ")      # two balanced lines
            text(slide, 7.0, 5.83, 5.58, 0.62, [rt_head + ",", "not " + rt_tail] if rt_tail else [s["right_takeaway"]],
                 size=15, color=INK, bold=True, after=0)
        elif kind == "fig" and wide(s):
            half = (len(s["bullets"]) + 1) // 2
            fh = 3.0 if half <= 2 else 2.6
            picture(slide, s["fig"], 0.75, y0, 11.83, fh)
            for j, part in enumerate([s["bullets"][:half], s["bullets"][half:]]):
                text(slide, 0.75 + j * 6.1, y0 + fh + 0.35, 5.7, y1 - y0 - fh - 0.35, part, size=18, bullets=True, after=10)
        elif kind == "fig":
            text(slide, 0.75, y0 + 0.15, 4.7, y1 - y0, s["bullets"], size=19, bullets=True, after=16)
            picture(slide, s["fig"], 5.8, y0, 6.8, y1 - y0)
        elif kind == "table":
            t = s["table"]
            widths = {2: [1.9, 4.75], 3: [3.85, 1.4, 1.4]}[len(t["head"])]
            table(slide, t, 0.75, y0 + 0.2, widths)
            text(slide, 7.55, y0 + 0.2, 5.05, y1 - y0, s["bullets"], size=18, bullets=True, after=14)
        elif kind == "two":
            for j, (head, paras) in enumerate(s["cols"]):
                x = 0.75 + j * 6.1
                text(slide, x, y0 + 0.2, 5.7, 0.45, [head], size=21, color=INK, bold=True)
                text(slide, x, y0 + 0.85, 5.7, y1 - y0 - 0.85, paras, size=18, bullets=True, after=12)
        elif kind == "refs":
            for j, (head, paras) in enumerate(s["cols"]):
                x = 0.75 + j * 6.1
                text(slide, x, y0 + 0.2, 5.7, 0.45, [head], size=19, color=INK, bold=True)
                text(slide, x, y0 + 0.8, 5.7, y1 - y0 - 0.8, paras, size=14, after=12)
        else:
            raise ValueError(kind)
        text(slide, 0.75, 7.0, 9.0, 0.3, [FOOTER], size=10, color=MUTED, name="Footer")
        text(slide, 10.6, 7.0, 1.98, 0.3, [str(n)], size=10, color=MUTED, align=PP_ALIGN.RIGHT, name="Slide number")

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
        idx = [i + 1 for i, s in enumerate(SLIDES) if s["who"] == who]
        print(f"  {who:8s} slides {idx[0]}-{idx[-1]}")


if __name__ == "__main__":
    main()
