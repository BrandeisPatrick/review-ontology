"""Turns PLAN.md into the page for the decision. The text lives only in PLAN.md; pictures live here.
Run with a Python that has the 'markdown' package:  python build_page.py PLAN.md index.html"""
import html
import re
import sys

import markdown

src, out = sys.argv[1], sys.argv[2]
md = open(src, encoding="utf-8").read()
title = md.split("\n", 1)[0].lstrip("# ").strip()
one = md.split("# Page one", 1)[1].split("\n---\n", 1)[0]
rest = md.split("# Page one", 1)[1].split("\n---\n", 1)[1]

# ---------------------------------------------------------------- page one: eight headings, in order
WANT = ["Question", "What we do", "Data", "Methods", "Budget", "Target", "Reviewers", "Your call"]
rows = re.findall(r"^\*\*(.+?)\.\*\* (.+)$", one, re.M)
assert [r[0] for r in rows] == WANT, [r[0] for r in rows]
inline = lambda t: re.sub(r"^<p>|</p>$", "", markdown.markdown(t))
page_one = "".join(
    f'<div class="row{" call" if h == "Your call" else ""}"><dt>{h}</dt><dd>{inline(t)}</dd></div>' for h, t in rows)

# ---------------------------------------------------------------- pictures
DESIGN = """<figure class="flow"><figcaption>How the test works (illustration)</figcaption>
<div class="step data"><b>Messy business data</b><span>payments, contracts, companies, orders</span></div>
<div class="arrow"></div>
<div class="step"><b>One cleaning step, the same for all</b><span>raw tables skip it</span></div>
<div class="arrow"></div>
<div class="arms"><i class="base">Raw tables</i><i class="base">Clean tables, no ontology</i><i class="base">Small home-made</i><i>schema.org</i><i>gist</i><i>FIBO</i><i>ePO (public purchasing only)</i></div>
<div class="arrow"></div>
<div class="step"><b>The same 264 questions</b><span>answers fixed before any run</span></div>
<div class="arrow"></div>
<div class="step result"><b>Right answers, cost, upkeep</b><span>pick one, hardly matters, not worth it, or cannot tell</span></div>
</figure>"""

HC = [("HC-One Ltd", 301753), ("HC-One Limited", 231584), ("HC-One Ltd (Kings Park)", 223786), ("HC-One No.1 Ltd", 198529),
      ("HC-One Ltd (Acorn Hollow)", 117467), ("HC-One Ltd (Avalon Park)", 70848), ("Meridian Healthcare Ltd", 69120),
      ("HC-One Ltd (Newlands)", 64184), ("HC-ONE NO.1 LIMITED", 51201), ("HC-One Ltd (Averill House)", 7730), ("HC-ONE Ltd (Callands)", 6200)]
assert sum(v for _, v in HC) == 1342402
hc = "".join(f'<div class="bar" title="{html.escape(n)}: £{v:,}"><span>{html.escape(n)}</span><div><u style="width:{100*v/HC[0][1]:.1f}%"></u><em>£{v:,}</em></div></div>' for n, v in HC)
HCONE = f"""<figure><figcaption><b>One supplier, eleven names, £1.34 million.</b> The largest single name shows only £301,753. Real lines from Trafford Council's payments, April 2024 to November 2026; a person still has to confirm that all eleven belong together. Such hard cases stay out of the test, because a program cannot prove the answer.</figcaption>{hc}</figure>"""

F = [("Records found", 3343, "3,343"), ("After removing duplicates", 2196, "2,196"), ("Direct studies expected before full reading", 190, "about 190"),
     ("Kept after full reading", 100, "40 to 160 (a guess)")]
FUNNEL = '<figure><figcaption><b>From search to evidence.</b> The first two bars are counted; the last two are expected.</figcaption>' + "".join(
    f'<div class="bar{" soft" if i > 1 else ""}" title="{n}: {t}"><span>{n}</span><div><u style="width:{100*v/3343:.1f}%"></u><em>{t}</em></div></div>' for i, (n, v, t) in enumerate(F)) + "</figure>"

V = [("X is ahead", 3.4, 16.6, 10), ("Hardly matters", -4.5, 6.5, 1), ("Cannot tell", -1.1, 12.1, 5.5)]
pos = lambda x: 100 * (x + 20) / 40
VERDICT = '<figure class="ruler"><figcaption><b>How a gap between two ontologies becomes a verdict.</b> Made-up examples. Dot: best estimate. Line: range where the true gap very probably lies. Shaded: inside 10 points.</figcaption>' + "".join(
    f'<div class="rule" title="{n}: {m} points, range {a} to {b}"><span>{n}</span><div><s></s><q></q><u style="left:{pos(a):.1f}%;width:{pos(b)-pos(a):.1f}%"></u><b style="left:{pos(m):.1f}%"></b></div></div>' for n, a, b, m in V) + \
    '<div class="rule axis"><span></span><div><em style="left:25%">10 behind</em><em style="left:50%">0</em><em style="left:75%">10 ahead</em></div></div></figure>'
FIGS = {"hcone": HCONE, "funnel": FUNNEL, "verdict": VERDICT}

# ---------------------------------------------------------------- the long part
secs = re.split(r"^# ", rest, flags=re.M)[1:]
nav, body = [], []
NAV = ["What is known", "Search plan", "The test", "Judge the questions", "Cost and time", "The report", "Alternatives", "Risks", "Not checked", "The critics"]
assert len(NAV) == len(secs)
for i, s in enumerate(secs):
    head, text = s.split("\n", 1)
    head = re.sub(r"^\d+\.\s*", "", head).strip()
    sid = "s" + str(i + 1)
    h = markdown.markdown(text, extensions=["tables", "sane_lists"])
    for k, f in FIGS.items():
        h = h.replace(f"<!--fig:{k}-->", f)
    h = h.replace("<table>", '<div class="scroll"><table class="stack">').replace("</table>", "</table></div>")
    h = re.sub(r"\((\d{4}\.\d{5})\)", r'(<a href="https://arxiv.org/abs/\1">\1</a>)', h)
    h = re.sub(r"arXiv (\d{4}\.\d{5})", r'<a href="https://arxiv.org/abs/\1">arXiv \1</a>', h)
    h = re.sub(r"Zenodo (\d{8})", r'<a href="https://zenodo.org/records/\1">Zenodo \1</a>', h)
    assert "<!--fig" not in h
    nav.append(f'<a href="#{sid}">{html.escape(NAV[i])}</a>')
    body.append(f'<section id="{sid}"><h2>{html.escape(head)}</h2>{h}</section>')

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#070f26);--ink:light-dark(#10182b,#e9edf8);--mute:light-dark(#4d5872,#a9b4d0);--panel:light-dark(#eef2fb,#101c3d);--line:light-dark(#cfd7e8,#2a3860);--blue:light-dark(#1d4ed8,#5b8def);--hot:light-dark(#e0115f,#ff4d8d);--band:#0b1f4b}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:64px}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.55 "Red Hat Text",system-ui,sans-serif;overflow-x:clip}
h1,h2,h3{font-family:"Red Hat Display",system-ui,sans-serif;font-weight:700;line-height:1.1;text-wrap:balance}
.band{padding:clamp(26px,4vw,48px) max(4vw,16px)}
.wrap{max-width:1180px;margin:auto}
header.band{background:var(--band);color:#fff}
h1{font-size:clamp(30px,3.6vw,42px);margin:0 0 10px}
header p{margin:0;max-width:92ch;color:#d5def5}
header.band{padding-block:clamp(22px,2.6vw,32px)}
.first{display:grid;gap:28px 44px;grid-template-columns:minmax(0,1fr)}
@media(min-width:1040px){.first{grid-template-columns:minmax(0,1.45fr) minmax(0,1fr)}}
dl{margin:0}
.row{display:grid;grid-template-columns:7.6em minmax(0,1fr);gap:0 18px;padding:13px 0;border-top:1px solid var(--line)}
.row:first-child{border-top:0;padding-top:0}
dt{font:700 17px/1.45 "Red Hat Display",system-ui,sans-serif}
dd{margin:0}
.call{background:var(--hot);color:light-dark(#fff,#1c0310);border:0;border-radius:8px;padding:16px;margin-top:8px}
.call dd{font-weight:600}
figure{margin:26px 0;background:var(--panel);border-radius:10px;padding:20px}
.flow{margin:0;align-self:start}
figcaption{margin-bottom:14px;max-width:70ch}
.flow figcaption{font-weight:700}
.step{background:var(--bg);border-radius:8px;padding:12px 14px;text-align:center}
.step b,.step span{display:block}.step span{color:var(--mute);font-size:14.5px}
.data{border:2px dashed var(--mute)}
.result{background:var(--hot);color:light-dark(#fff,#1c0310)}.result span{color:inherit}
.arrow{width:2px;height:18px;background:var(--mute);margin:3px auto 9px;position:relative}
.arrow::after{content:"";position:absolute;left:-4px;bottom:-5px;border:5px solid transparent;border-top-color:var(--mute);border-bottom:0}
.arms{display:grid;grid-template-columns:repeat(auto-fit,minmax(118px,1fr));gap:6px}
.arms i{font-style:normal;font-weight:600;font-size:14.5px;line-height:1.25;padding:10px 8px;border-radius:6px;background:var(--blue);color:light-dark(#fff,#070f26);display:grid;place-items:center;text-align:center}
.arms .base{background:none;color:var(--ink);border:2px solid var(--blue)}
.bar{display:grid;grid-template-columns:minmax(0,15em) minmax(0,1fr);gap:4px 14px;align-items:center;padding:4px 0}
.bar>span{font-size:15px;line-height:1.25}
.bar>div{display:flex;align-items:center;gap:8px;padding-right:9em}
.bar u{height:18px;background:var(--blue);border-radius:0 4px 4px 0;flex:none;min-width:2px}
.bar.soft u{opacity:.5}
.bar em{font-style:normal;font-size:15px;white-space:nowrap;font-variant-numeric:tabular-nums}
.rule{display:grid;grid-template-columns:8em minmax(0,1fr);gap:14px;align-items:center}
.rule>div{position:relative;height:38px}
.rule s{position:absolute;left:25%;width:50%;inset-block:0;background:var(--line);opacity:.6}
.rule q{position:absolute;left:50%;inset-block:0;border-left:1.5px dashed var(--mute);quotes:none}
.rule u{position:absolute;top:18px;height:2px;background:var(--blue)}
.rule b{position:absolute;top:13px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:var(--hot);box-shadow:0 0 0 2px var(--panel)}
.axis>div{height:26px}.axis em{position:absolute;transform:translateX(-50%);font-style:normal;font-size:14px;color:var(--mute);white-space:nowrap}
nav{background:var(--band);padding:0 max(4vw,16px)}
nav .scroll{display:flex;gap:4px;max-width:1180px;margin:auto}
nav a{flex:none;color:#fff;text-decoration:none;padding:12px 14px;min-height:44px;font-weight:600;font-size:15px}
nav a:hover,nav a:focus-visible{background:#1b3777}
@media(min-width:900px){nav{position:sticky;top:0;z-index:2}}
section{border-top:1px solid var(--line);padding:34px 0 18px}section:first-child{border:0}
h2{font-size:clamp(25px,3vw,33px);margin:0 0 16px}h3,section h2+h2{font-size:21px;margin:30px 0 8px}
section>h2:not(:first-child){font-size:22px;margin:32px 0 8px}
section>p,section>ul,section>ol{max-width:74ch}
li{margin:5px 0}
a{color:var(--blue)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;margin:14px 0 20px;font-size:15.5px;line-height:1.45}
th,td{text-align:start;vertical-align:top;padding:10px 14px 10px 0;border-bottom:1px solid var(--line)}
th{font-weight:700;border-bottom:2px solid var(--ink)}
td:first-child{font-weight:600}
code{overflow-wrap:anywhere;font-size:.92em}
:focus-visible{outline:3px solid var(--hot);outline-offset:2px}
@media(max-width:600px){.row{grid-template-columns:minmax(0,1fr)}.bar{grid-template-columns:minmax(0,1fr)}.bar>div{padding-right:9.5em}.rule{grid-template-columns:6.4em minmax(0,1fr);gap:8px}.rule>span{font-size:14.5px}
table{font-size:15px}.stack thead{display:none}.stack tr{display:block;padding-block:12px;border-bottom:1px solid var(--line)}.stack td{display:block;border:0;padding:2px 0}.stack td:not(:first-child)::before{content:attr(data-l) ": ";color:var(--mute)}.stack td:empty{display:none}}
"""
LABEL = """{for(const t of document.querySelectorAll('.stack')){const h=[...t.rows[0].cells].map(c=>c.textContent);for(const r of [...t.rows].slice(1))[...r.cells].forEach((c,i)=>c.dataset.l=h[i]||'')}}"""
doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Ontology review plan</title>
<meta name="claude:search" content="A research plan for a business review of knowledge graph ontologies and a side-by-side test on messy data. Opens with eight short headings for a decision, then shows the test design, search counts, data, rules, budget, risks and gaps. Dark blue title band, white page, simple bars. Also known as a research proposal or project brief.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@700&family=Red+Hat+Text:wght@400;600;700&display=swap">
<style>{CSS}</style></head><body>
<header class="band"><div class="wrap"><h1>{html.escape(title)}</h1><p>Plan for your decision. December 27, 2026. Nothing has been run or spent. An ontology is an agreed list of things and relations (customer, contract, "belongs to"). A knowledge graph stores business facts using such a list.</p></div></header>
<main><div class="band"><div class="wrap first"><dl>{page_one}</dl>{DESIGN}</div></div>
<nav aria-label="Sections"><div class="scroll">{"".join(nav)}</div></nav>
<div class="band"><div class="wrap">{"".join(body)}</div></div></main>
<script>{LABEL}</script></body></html>"""
open(out, "w", encoding="utf-8").write(doc)
print("written", out, len(doc), "characters;", len(secs), "sections")
