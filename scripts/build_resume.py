#!/usr/bin/env python3
"""Build a one-page, ATS-safe resume PDF from a lane or tailored YAML.

usage: build_resume.py resumes/lanes/LANE.yml [-o resumes/send/LANE/First_Last_Resume.pdf] [--facts profile/facts.yml]

Pipeline: YAML -> HTML (templates/resume.html.j2) -> headless Chromium PDF. Tries style steps, loosest first, until the
page fits, then checks layout, style (style_lint.py) and facts (verify_facts.py on the text extracted from the PDF).
Exit code 0 = every gate passed. Never send a PDF from a failed build.
"""
import argparse, json, os, re, subprocess, sys
import jinja2
from markupsafe import Markup, escape
from pypdf import PdfReader
from common import facts_path, load_yaml, path

MIN_FILL, MAX_FILL = 0.88, 0.999
# (font pt, line-height, section gap, entry gap, bullet gap, margin_v in, margin_h in); loosest first, never below 10 pt
LADDER = [
    (11, 1.5, 14, 10, 4.5, 0.5, 0.55), (11, 1.42, 12, 8, 3.5, 0.5, 0.55), (11, 1.35, 10, 7, 2.5, 0.5, 0.5),
    (10.5, 1.45, 10, 7, 3, 0.45, 0.5), (10.5, 1.4, 9, 6, 2.5, 0.45, 0.5), (10.5, 1.34, 8, 5, 2, 0.4, 0.45),
    (10.5, 1.28, 6, 4, 1.5, 0.4, 0.4), (10, 1.32, 6, 4, 1.5, 0.4, 0.4), (10, 1.28, 5.5, 3.5, 1.2, 0.36, 0.36),
    (10, 1.22, 4, 2, 0.5, 0.34, 0.34), (10, 1.18, 3.5, 1.8, 0.3, 0.32, 0.33), (10, 1.12, 2.5, 1.2, 0.2, 0.3, 0.33),
]


def md(text):
    """Escape everything, then allow **bold**, <b>bold</b> and *italic* only."""
    t = str(escape(text)).replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>").replace("  ", "\u00a0 ")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return Markup(re.sub(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])", r"<i>\1</i>", t))


def header(facts):
    i = facts["identity"]
    return {"name": i.get("resume_name") or i["preferred_name"], "contact": i["resume_contact"]}


def render(doc, facts, step):
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(path("templates")), autoescape=True)
    env.filters["md"] = md
    keys = ("font", "lh", "gap", "entry_gap", "li_gap", "margin_v", "margin_h")
    return env.get_template("resume.html.j2").render(h=header(facts), sections=doc["sections"], s=dict(zip(keys, step)))


def build(src, out, fpath):
    from playwright.sync_api import sync_playwright
    facts, doc = load_yaml(fpath), load_yaml(src)
    chosen, tried = None, []
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for step in LADDER:
            mv, mh = step[5], step[6]
            pg.set_viewport_size({"width": round((8.5 - 2 * mh) * 96), "height": 1200})
            pg.set_content(render(doc, facts, step))
            bottom = pg.evaluate("()=>Math.max(...[...document.querySelectorAll('.contact,h2,.entry,li,.line')].map(e=>e.getBoundingClientRect().bottom))")
            fill = bottom / ((11 - 2 * mv) * 96)
            tried.append((step[0], step[1], round(fill, 3)))
            if fill <= MAX_FILL:
                pg.pdf(path=out, prefer_css_page_size=True)
                if len(PdfReader(out).pages) == 1:
                    cand = (step, fill, json.loads(pg.get_attribute("body", "data-layout") or "[]"))
                    chosen = chosen or cand          # loosest style that fits
                    if not cand[2] and fill >= MIN_FILL:
                        chosen = cand; break         # ... or a tighter one without wrapped headers or 3-line bullets
        if chosen and chosen[0] != step:
            pg.set_viewport_size({"width": round((8.5 - 2 * chosen[0][6]) * 96), "height": 1200})
            pg.set_content(render(doc, facts, chosen[0])); pg.pdf(path=out, prefer_css_page_size=True)
        b.close()
    if not chosen:
        if os.path.exists(out):
            os.remove(out)
        print(f"OVERFLOW: too long even at the smallest style (tried {tried}). Cut a bullet.")
        return 2
    step, fill, layout = chosen
    txt = os.path.splitext(out)[0] + ".txt"
    with open(txt, "w", encoding="utf-8") as f:
        f.write("\n".join(x.extract_text() for x in PdfReader(out).pages))
    print(f"{os.path.basename(out)}: pages=1 fill={fill:.1%} font={step[0]}pt lh={step[1]}")
    status = 0
    for x in layout:
        print("LAYOUT:", x); status = 5
    if fill < MIN_FILL:
        print(f"UNDERFILL: {fill:.1%} < {MIN_FILL:.0%}. Add a line, or cut one line so a looser style fits."); status = 4
    here = path("scripts")
    if subprocess.run([sys.executable, os.path.join(here, "style_lint.py"), src]).returncode:
        status = status or 6
    if subprocess.run([sys.executable, os.path.join(here, "verify_facts.py"), txt, "--facts", fpath]).returncode:
        status = status or 1
    print("BUILD OK" if not status else "BUILD FAILED: do not send this file")
    return status


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("-o", "--out"); ap.add_argument("--facts")
    a = ap.parse_args()
    out = os.path.abspath(a.out or path("resumes/out", os.path.splitext(os.path.basename(a.src))[0] + ".pdf"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sys.stdout.reconfigure(line_buffering=True)
    sys.exit(build(a.src, out, facts_path(a.facts)))
