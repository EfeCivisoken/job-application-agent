#!/usr/bin/env python3
"""Turn a plain-text cover letter into a one-page PDF. Runs the fact gate first.
usage: cover_pdf.py data/answers/ID.md [-o resumes/send/cover/ID/Cover_Letter.pdf] [--facts profile/facts.yml]
Paragraphs are separated by blank lines."""
import argparse, os, re, sys
from markupsafe import escape
from pypdf import PdfReader
from build_resume import header
from common import facts_path, load_yaml, path
from verify_facts import check

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src"); ap.add_argument("-o", "--out"); ap.add_argument("--facts")
    a = ap.parse_args()
    facts = load_yaml(facts_path(a.facts))
    text = open(a.src, encoding="utf-8").read().strip()
    bad = check(text, facts)
    if bad:
        sys.exit("FACT CHECK FAIL:\n  " + "\n  ".join(bad))
    out = os.path.abspath(a.out or path("resumes/send/cover", os.path.splitext(os.path.basename(a.src))[0], "Cover_Letter.pdf"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    h = header(facts)
    body = "".join(f"<p>{str(escape(p)).replace(chr(10), '<br>')}</p>" for p in re.split(r"\n\s*\n", text))
    page = ("<meta charset=utf-8><style>@page{size:Letter;margin:1in}body{margin:0;font:11pt/1.4 Carlito,Calibri,Arial,sans-serif}"
            f"h1{{font-size:15pt;margin:0}}.c{{font-size:9.5pt;margin:2pt 0 18pt}}p{{margin:0 0 9pt}}</style><h1>{escape(h['name'])}</h1>"
            f"<div class=c>{escape('  |  '.join(h['contact']))}</div>{body}")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.set_content(page); pg.pdf(path=out, prefer_css_page_size=True); b.close()
    n = len(PdfReader(out).pages)
    if n != 1:
        os.remove(out); sys.exit(f"{n} pages: shorten the letter")
    print("ok", out)
