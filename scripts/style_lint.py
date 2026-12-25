#!/usr/bin/env python3
"""Text-level checks of resumes/STYLE.md on a lane or tailored YAML. Layout checks run in build_resume.py.
usage: style_lint.py FILE.yml   -> exit 1 on violations"""
import argparse, re, sys
from collections import Counter
import yaml
from common import load_yaml

BANNED = r"\b(leverag\w*|spearhead\w*|utiliz\w*|robust|cutting-edge|seamless\w*|innovative|passionate|dynamic|synerg\w*|" \
         r"results-driven|detail-oriented|team player|various|numerous|cross-functional|best-in-class|state-of-the-art|" \
         r"world-class|game-changing|transformative|delve\w*|showcas\w*|responsible for|helped to)\b"
VANITY = r"\b\d[\d,]*\+?\s*(unit/integration\s*)?(tests?|commits?|lines of code|LOC|test functions)\b"
VERBS = set("""Added Advised Analyzed Applied Arranged Assembled Assessed Assisted Audited Authored Automated Balanced Benchmarked
Budgeted Built Calibrated Chaired Characterized Co-founded Coached Collected Compared Compiled Completed Conducted
Contributed Coordinated Counseled Created Cut Debugged Delivered Deployed Designed Developed Devised Directed
Doubled Drafted Earned Edited Engineered Estimated Evaluated Expanded Extended Forecast Forecasted Found Founded
Fundraised Grew Handled Hosted Identified Implemented Improved Increased Instrumented Integrated Interviewed
Introduced Investigated Isolated Laid Launched Led Linked Loaded Maintained Managed Mapped Measured Mentored
Migrated Modeled Monitored Negotiated Operated Optimized Orchestrated Organized Owned Parsed Placed Planned Prepared
Presented Priced Processed Produced Programmed Promoted Proposed Prototyped Published Raised Ran Ranked Rebuilt
Reconciled Recorded Recruited Redesigned Reduced Replicated Represented Researched Reviewed Saved Scaled Scraped
Screened Selected Served Set Shipped Showed Simulated Sold Soldered Solved Started Streamed Structured Summarized
Supported Surveyed Taught Tested Tracked Trained Translated Tutored Updated Validated Visualized Volunteered Wired
Won Worked Wrote""".split())   # add your own past-tense verbs here
M = r"((Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|Spring|Summer|Fall|Winter) )?\d{4}"
DATE_EXP = re.compile(rf"^{M}( – ({M}|Present))?(, {M})*$")
DATE_PROJ = re.compile(r"^\d{4}( – (\d{4}|Present))?$")


def lint(doc):
    errs = []
    titles = [s["title"] for s in doc["sections"]]
    if titles[0] != "Education" or titles[-1] != "Skills" or len(titles) != len(set(titles)):
        errs.append(f"sections must start with Education and end with Skills, got {titles}")
    alltext = yaml.safe_dump(doc, allow_unicode=True, width=10**6).replace("**", "")
    errs += [f"banned word: {m[0]}" for m in re.finditer(BANNED, alltext, re.I)]
    errs += [f"vanity metric (use an outcome instead): {m[0]!r}" for m in re.finditer(VANITY, alltext, re.I)]
    page = Counter()
    for sec in doc["sections"]:
        t = sec["title"]
        for e in sec.get("entries") or []:
            if t == "Education":
                continue
            name, bl = e.get("org", "?"), e.get("bullets") or []
            first = Counter(b.replace("**", "").split()[0] for b in bl)
            page.update(first)
            errs += [f"{name}: verb '{v}' opens {n} bullets in one entry" for v, n in first.items() if n > 1]
            if t.startswith("Project"):
                if not DATE_PROJ.match(str(e.get("right", ""))):
                    errs.append(f"{name}: project date must be 'YYYY' or 'YYYY – Present', got {e.get('right')!r}")
                if e.get("sub"):
                    errs.append(f"{name}: projects have no title line")
            elif not e.get("sub") or not DATE_EXP.match(str(e.get("sub_right", ""))):
                errs.append(f"{name}: needs a title and 'Mon YYYY – Mon YYYY|Present', got {e.get('sub_right')!r}")
            if not 1 <= len(bl) <= 4:
                errs.append(f"{name}: needs 1–4 bullets")
            for b in (x.replace("**", "") for x in bl):
                if b.split()[0] not in VERBS:
                    errs.append(f"{name}: bullet must start with a past-tense verb: {b[:50]!r}")
                if not b.rstrip().endswith("."):
                    errs.append(f"{name}: bullet must end with a period: {b[-30:]!r}")
                if not re.search(r"\d|[A-Z]{2,}|C\+\+|Python", b):
                    print(f"STYLE-WARN: {name}: bullet has no number or named tech: {b[:50]!r}")
        for ln in sec.get("lines") or []:
            if not ln.startswith(("<b>", "**")):
                errs.append(f"{t}: line must start with a bold label: {ln[:40]!r}")
            if ln.rstrip().endswith("."):
                errs.append(f"{t}: line must not end with a period: {ln[-30:]!r}")
    errs += [f"verb '{v}' opens {n} bullets on the page (max 2)" for v, n in page.items() if n > 2]
    return errs


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    errs = lint(load_yaml(ap.parse_args().file))
    for e in errs:
        print("STYLE:", e)
    print("style lint: OK" if not errs else f"style lint: {len(errs)} violation(s)")
    sys.exit(1 if errs else 0)
