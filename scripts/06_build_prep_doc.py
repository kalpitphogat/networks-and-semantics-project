"""Build docs/Presentation_preparation.docx: the preparation document for the four presenters.

    python scripts/06_build_prep_doc.py

It is generated from scripts/slides_content.py (slides and speaker notes) and from the
"Questions to expect" section of docs/presentation_guide.md, so it always matches the slides.
Needs python-docx.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT  # noqa: F401
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from slides_content import MEMBERS, ORDER, PARTS, SLIDES  # noqa: E402

OUT = ROOT / "docs" / "Presentation_preparation.docx"
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GREY = RGBColor(0x59, 0x59, 0x59)

# Exact demo steps, by slide number (1-based). The slides open each demo at the right pair with D.
DEMO_STEPS = {
    6: ["Press D. The Small-world lab opens with α = 0.",
        "Press Space: the route makes long, random jumps but does not get closer. Say: \"too random to aim with\".",
        "Drag the α slider to 4 and press Space: the route crawls step by step along the grid. Say: \"no shortcuts\".",
        "Drag α to 2 and press Space: long jumps first, short steps at the end. Say: \"this is the fast one\".",
        "Press Esc to return to the slides."],
    8: ["Press D. Brain → Telephone opens with only Shortest path and Random walk shown.",
        "Point at the shortest path: 3 clicks, Brain → Algorithm → Computer → Telephone.",
        "Point at the random walk: \"not reached in 100 clicks\", the grey tangle on the map. "
        "Say: \"short paths exist, but random clicking cannot find them\".",
        "Press Esc."],
    13: ["Press D. The race on Brain → Telephone starts by itself: each route moves one click at a time on the map.",
         "Read the result: people finish 1st (4 clicks), text + hubs 2nd (5), greedy-text 3rd (7). The shortest path is 3 clicks.",
         "Ask the audience for two topics. Type them into Start and Target (pick from the suggestions), press Enter, "
         "then click the ▶ Race button. Do not press Space while the cursor is in a text box: it types a space instead.",
         "Press Esc."],
    15: ["Press D. Brain → Telephone opens and scrolls to the Topic drift chart (similarity to Telephone after each click).",
         "Point at the red line (people): it stays low, then jumps at the end. People go out to a general page first, then home in.",
         "Point at the blue line (greedy-text): it rises earlier, heading straight for the target.",
         "Press Esc."],
    20: ["Optional, if there is time: press D, type a pair from the audience in Start and Target, press Enter, click ▶ Race.",
         "Press Esc."],
}

KEYS = [("F", "full screen"), ("→ / Space / Page Down (clicker)", "next slide"), ("← / Page Up", "previous slide"),
        ("D", "open the live demo for this slide, already set up"), ("Esc", "close the demo and return to the slides"),
        ("N", "show or hide the speaker notes (for the presenter)")]

PLAN = [("Read your 4 slides and their notes; look up anything you cannot explain", "30–40 min", "Tonight, alone"),
        ("Read the other three parts: the professor may ask anyone about any part", "30–40 min", "Tonight, alone"),
        ("Say your part out loud 3–4 times in your own words until it fits in 6 minutes", "30 min", "Tonight, alone"),
        ("Practise your demo (open slides.html, D, your steps, Esc)", "10–15 min", "Tonight, alone"),
        ("Answer the questions in section 8 out loud", "20–30 min", "Tonight, alone"),
        ("Full run-through, all 25 minutes, with demos and handovers; time it", "35 min", "Saturday morning, together"),
        ("Fix what ran long, then run it again", "25 min", "Saturday morning, together"),
        ("Mock questions: each person asks the others 2–3 questions", "15–20 min", "Saturday morning, together"),
        ("Set up in R102 (checklist in section 3)", "5–10 min", "Saturday 12:55")]


# ----------------------------------------------------------------- helpers ----
def clean(text: str) -> str:
    text = re.sub(r"\s*\[[^\]]*\]", "", text)            # notebook references [5b]
    text = text.replace("**", "").replace("`", "")
    text = re.sub(r"(?<![\w*])\*([^*]+)\*(?!\w)", r"\1", text)
    return text.strip()


def shade(cell, hex_fill: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def table(doc, head, rows, widths_cm):
    t = doc.add_table(rows=1, cols=len(head))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    for j, (c, w) in enumerate(zip(head, widths_cm)):
        cell = t.rows[0].cells[j]; cell.width = Cm(w); shade(cell, "DCE6F1")
        p = cell.paragraphs[0]; r = p.add_run(c); r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for j, (c, w) in enumerate(zip(row, widths_cm)):
            cells[j].width = Cm(w); cells[j].paragraphs[0].add_run(c)
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                for r in p.runs:
                    r.font.size = Pt(10)
    doc.add_paragraph()
    return t


def bullets(doc, items, style="List Bullet"):
    for it in items:
        doc.add_paragraph(it, style=style)


def steps(doc, items):
    """Numbered steps that restart at 1 for every demo."""
    for k, it in enumerate(items, 1):
        p = doc.add_paragraph()
        pf = p.paragraph_format; pf.left_indent = Cm(0.9); pf.first_line_indent = Cm(-0.6); pf.space_after = Pt(2)
        p.add_run(f"{k}.").bold = True
        p.add_run("	" + it)
        pf.tab_stops.add_tab_stop(Cm(0.9))


def label(doc, text):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.color.rgb = GREY; r.font.size = Pt(10)
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(2); p.paragraph_format.keep_with_next = True


def split_notes(notes: str):
    say, asked = [], []
    for line in notes.splitlines():
        line = line.strip()
        if not line or line.startswith("["):
            continue
        if line.startswith("DO"):
            continue                                      # replaced by the detailed DEMO_STEPS
        if re.match(r"^[A-Z][A-Z ,()/.-]{3,}:", line) and not line.startswith(("SAY", "DO", "IF ASKED")):
            asked.append(clean(line))
            continue
        if line.startswith("SAY ("):
            say.append(clean(line[line.index(":") + 1:]))
            continue
        if line.startswith("IF ASKED"):
            a = clean(line[len("IF ASKED"):].lstrip(" :"))
            asked.append(a[:1].upper() + a[1:])
        else:
            say.append(clean(line[4:] if line.startswith("SAY:") else line))
    return say, asked


def slide_lines(s: dict) -> list[str]:
    if s["kind"] in ("fig", "table"):
        out = [clean(b) for b in s.get("bullets", [])]
        if s["kind"] == "table":
            t = s["table"]
            out = [f"Table: {', '.join(clean(r[0]) for r in t['rows'])}."] + out
        return out
    if s["kind"] == "robust":
        return ([f"{s['left_head']}: robustness curves (real data), hubs-first removal in red, random removal in grey."]
                + [f"{lab}: {val}" for lab, val, _ in s["results"]] + [f"Takeaway: {s['left_takeaway']}"]
                + [f"{s['right_head']}: illustrative diagram of three communities around United States, India and Earth (not data)."]
                + [f"{v} {n}: {e}" for v, n, e in s["stats"]] + [f"Takeaway: {s['right_takeaway']}"])
    if s["kind"] == "centrality":
        return ([f"Question: {s['objective']}"] + [clean(d) for d in s["defs"]]
                + ["Scatter plot (real data): expected traffic through shortest paths across, observed human traffic up, one dot per "
                   "article; above the diagonal over-used, below under-used; United States, Animal, Plant, North America and Argentina highlighted.",
                   "United States: 16.8% observed against 9.2% expected (1.82 times as often).",
                   "Spearman correlation with human traffic: PageRank 0.86, expected traffic 0.86, in-degree 0.85, betweenness 0.82, out-degree 0.52. "
                   + s["corr_note"],
                   f"Over-used: {', '.join(s['over'])}. Under-used: {', '.join(s['under'])}. {s['sem_note']}",
                   "Illustrative example (not data): a human route through a broad concept against a shortest path through a shortcut article.",
                   f"Conclusion: {s['conclusion']} {s['conclusion2']}"])
    if s["kind"] == "smallworld":
        t = s["table"]
        return ([f"Question: {s['objective']}"]
                + [f"{r[0]} ({r[1]}): Wikipedia {r[2]}, random graph {r[3]}" for r in t["rows"]]
                + [s["table_note"], " ".join(s["sw"]),
                   f"{s['rw']['head']}: average shortest path 3.2 clicks; random walk reaches the target in 2.2%, fails in 97.8%.",
                   "Conceptual small-world diagram (three topic groups with shortcuts; not data).",
                   f"Conclusion: {s['conclusion']} {s['conclusion2']}"])
    if s["kind"] == "degree":
        return ([f"Question: {s['objective']}"] + [f"{v}: {lab}" for v, lab in s["stats"]]
                + ["Plots: in- and out-degree CCDFs against the same-size random graph; small conceptual diagram of a hub network and a random network."]
                + [f"Conclusion: {s['conclusion']}"])
    if s["kind"] == "problem":
        ex = s["example"]
        return ([f"{lab}: {clean(txt)}" for lab, txt in s["points"]]
                + [f"{clean(ex['head'])}: " + "; ".join(f"{lab} ({meta}): {' → '.join(ps)}" for lab, meta, ps in ex["routes"]) + "."]
                + [clean(x) for x in ex["notes"]] + [clean(s["takeaway"])])
    if s["kind"] == "origins":
        return [clean(s["lead"])] + [f"{name} ({year}), {tag.lower()}: " + " ".join(clean(x) for x in pts)
                                     for name, year, tag, pts in s["steps"]]
    if s["kind"] == "kmodel":
        return ([clean(x) for x in s["setup"]]
                + [f"{r[0]}: links near · medium · far {r[1]}; {r[2]}; {r[3]}." for r in s["table"]["rows"]]
                + [clean(s["footnote"])])
    if s["kind"] == "demo":
        return [f"{s['title']}: {s['sub']} (only the title is on the slide; press D)."]

        return [f"{clean(h)}: {clean(p)}" for h, ps in s["cols"] for p in ps]
    if s["kind"] == "refs":
        return ["The GenAI declaration (Claude, through Claude Code, and what it was used for), the libraries, "
                "the dataset and the papers we cite."]
    return [clean(s.get("sub", ""))] if s.get("sub") else []


def qa_from_guide() -> list[tuple[str, str]]:
    g = (ROOT / "docs" / "presentation_guide.md").read_text(encoding="utf-8")
    sec = g[g.index("## Questions to expect"):]
    out = []
    for block in re.split(r"\n\s*\n", sec)[1:]:
        m = re.match(r"\*\*(.+?)\*\*\s*\n(.*)", block.strip(), re.S)
        if m and "Which tools" not in m.group(1):
            out.append((clean(m.group(1)), clean(" ".join(m.group(2).split()))))
    return out


# ------------------------------------------------------------------- build ----
def main() -> None:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.2))
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = doc.styles
    st["Normal"].font.name = "Calibri"; st["Normal"].font.size = Pt(11)
    st["Normal"].element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st["Normal"].paragraph_format.space_after = Pt(4)
    for name, size in [("Title", 24), ("Heading 1", 16), ("Heading 2", 12.5)]:
        s = st[name]; s.font.name = "Calibri"; s.font.size = Pt(size); s.font.color.rgb = BLUE; s.font.bold = True
        rf = s.element.rPr.rFonts; rf.set(qn("w:ascii"), "Calibri"); rf.set(qn("w:hAnsi"), "Calibri")
        for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        s.paragraph_format.space_before = Pt(14 if name != "Title" else 0); s.paragraph_format.space_after = Pt(6)
        s.paragraph_format.keep_with_next = True
    st["Heading 2"].paragraph_format.space_before = Pt(10)

    # footer: page numbers
    fp = sec.footer.paragraphs[0]; fp.alignment = 2
    run = fp.add_run("Navigating Wikipedia · presentation preparation · page "); run.font.size = Pt(9); run.font.color.rgb = GREY
    for code in ("begin", None, "end"):
        r = fp.add_run(); r.font.size = Pt(9); r.font.color.rgb = GREY
        if code is None:
            it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"; r._r.append(it)
        else:
            fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), code); r._r.append(fc)

    doc.add_paragraph("Navigating Wikipedia: presentation preparation", style="Title")
    p = doc.add_paragraph(); r = p.add_run("AIM608 Networks and Semantics I · Mini project 1 · Saturday 5 December 2026, 13:00–13:40, room R102")
    r.font.color.rgb = GREY
    doc.add_paragraph(", ".join(f"{MEMBERS[k][0]} ({MEMBERS[k][1]})" for k in ORDER))

    # 1. at a glance
    doc.add_heading("1. At a glance", level=1)
    bullets(doc, [
        "40-minute slot: 25 minutes to present and demonstrate, 15 minutes of questions. Set up from 12:55.",
        "20 slides: a title slide, five slides for Lakshya and four for each of the others, a tools-and-references slide and a closing slide.",
        "Each person presents about 6 minutes and runs one live demo. The professor may ask anyone about any part, "
        "so read every part, not only your own.",
        "Present in your own words. The notes below are a guide to the content, not a script to read out.",
    ])
    rows = []
    times = {"Lakshya": "0:00–6:30", "Kalpit": "6:30–12:30", "Pushkar": "12:30–18:30", "Dilksh": "18:30–25:00"}
    for k in ORDER:
        idx = [i + 1 for i, s in enumerate(SLIDES) if s["who"] == k]
        a, b = idx[0], idx[-1]
        if k == "Lakshya":
            a = 1
        if k == "Dilksh":
            b = len(SLIDES)
        demo = [s["demo"]["label"] for s in SLIDES if s["who"] == k and s.get("demo")]
        rows.append([times[k], MEMBERS[k][0], f"{a}–{b}", PARTS[k], "; ".join(demo)])
    table(doc, ["Time", "Speaker", "Slides", "Part", "Live demo"], rows, [2.3, 2.9, 1.5, 4.8, 5.1])
    p = doc.add_paragraph("Lakshya also opens with the title slide; Dilksh also presents the tools-and-references and closing slides.")
    p.runs[0].font.size = Pt(10); p.runs[0].font.color.rgb = GREY

    # 2. plan
    doc.add_heading("2. Preparation plan", level=1)
    doc.add_paragraph("About 2½–3 hours per person, plus about an hour together.")
    table(doc, ["Step", "Time", "When"], PLAN, [9.6, 2.4, 4.6])


    # 3. running the slides
    doc.add_heading("3. Running the slides and the demo", level=1)
    doc.add_paragraph("Open docs\\slides.html in Chrome or Edge (double-click; no internet needed). "
                      "docs\\slides.pptx is the same deck for PowerPoint, kept as a backup.")
    table(doc, ["Key", "What it does"], KEYS, [6.0, 10.6])
    doc.add_heading("Set-up checklist (12:55)", level=2)
    bullets(doc, [
        "Copy the whole project folder to the laptop (the slides need the demo and results folders next to them).",
        "Open docs\\slides.html, press F, move one slide with the clicker.",
        "Go to a demo slide, press D, check the demo opens, press Esc.",
        "Keep docs\\slides.pptx on a pen drive in case the browser fails.",
    ])
    doc.add_heading("If a demo fails", level=2)
    doc.add_paragraph("Press Esc and explain the figure on the slide instead: every result is on the slides too. "
                      "Do not spend time fixing it in front of the class.")

    # 3-6. per person
    for n_part, k in enumerate(ORDER, 1):
        hd = doc.add_heading(f"{n_part + 3}. Part {n_part}: {MEMBERS[k][0]}, {PARTS[k].lower()}", level=1)
        hd.paragraph_format.page_break_before = True
        mine = [(i + 1, s) for i, s in enumerate(SLIDES) if s["who"] == k]
        if k == "Lakshya":
            mine = [(1, SLIDES[0])] + mine
        if k == "Dilksh":
            mine += [(i + 1, s) for i, s in enumerate(SLIDES) if s["who"] == "All" and i > 0]
        demos = [n for n, s in mine if n in DEMO_STEPS]
        p = doc.add_paragraph()
        p.add_run("Your slides: ").bold = True
        p.add_run(", ".join(str(n) for n, _ in mine) + ".   ")
        p.add_run("Time: ").bold = True
        p.add_run("about 6 minutes.   ")
        p.add_run("Your demo: ").bold = True
        p.add_run(", ".join(f"slide {n}" for n in demos) + ".")
        for n, s in mine:
            doc.add_heading(f"Slide {n}: {clean(s['title'])}", level=2)
            on = slide_lines(s)
            if on and s["kind"] not in ("title", "end"):
                label(doc, "On the slide")
                bullets(doc, on)
            say, asked = split_notes(s.get("notes", ""))
            if say:
                label(doc, "What to say")
                bullets(doc, say)
            if n in DEMO_STEPS:
                label(doc, "Live demo")
                steps(doc, DEMO_STEPS[n])
            if asked:
                label(doc, "If asked")
                bullets(doc, asked)

    # 7. questions
    hd = doc.add_heading("8. Questions anyone may be asked", level=1)
    hd.paragraph_format.page_break_before = True
    doc.add_paragraph("Practise answering these out loud. Short, direct answers are best; say so when we did not do something.")
    for q, a in qa_from_guide():
        p = doc.add_paragraph(); r = p.add_run(q); r.bold = True
        p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True
        doc.add_paragraph(a)
    p = doc.add_paragraph(); r = p.add_run("Which tools did you use?"); r.bold = True
    p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True
    doc.add_paragraph("Claude (Anthropic), through Claude Code, to write and refactor code, build the demo and draft the "
                      "documentation and slides; the design and the interpretation are ours. Data: Wikispeedia (Stanford SNAP). "
                      "Libraries: numpy, scipy, pandas, networkx, matplotlib, scikit-learn, sentence-transformers, node2vec, gensim, PyTorch.")

    OUT.parent.mkdir(exist_ok=True)
    doc.save(OUT)
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
