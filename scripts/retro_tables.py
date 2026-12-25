#!/usr/bin/env python3
"""Response tables by lane, fit, source, ATS, posting age and week, from retro_join.py.
usage: retro_tables.py [--mature-days 14]   applications younger than this are left out: silence means nothing yet
Small groups prove nothing: do not act on a difference with fewer than ~20 applications per group."""
import argparse, datetime as dt, re, statistics
from collections import defaultdict
from urllib.parse import urlparse
from retro_join import join

ATS = ["greenhouse", "myworkday", "ashby", "oraclecloud", "smartrecruiters", "eightfold", "workable", "lever", "icims", "taleo",
       "successfactors", "avature"]


def ats(s):
    host = urlparse(s.get("url") or "").netloc
    return next((a for a in ATS if a in host), "own site/other" if host else "unknown")


def age(s):
    m = re.match(r"\d{4}-\d\d-\d\d", s.get("date_posted") or "")
    if not m: return "unknown"
    d = (s["sent"] - dt.date.fromisoformat(m[0])).days
    return next((n for lim, n in ((1, "a 0-1 days"), (7, "b 2-7"), (30, "c 8-30"), (90, "d 31-90")) if d <= lim), "e over 90")


def table(name, subs, key):
    g = defaultdict(list)
    for s in subs: g[key(s) or "?"].append(s)
    print(f"\n### {name}\n| group | sent | rejected | invited | invited % |\n|---|---|---|---|---|")
    for k, v in sorted(g.items(), key=lambda x: str(x[0])):
        inv = sum(bool(s["invited"]) for s in v)
        print(f"| {k} | {len(v)} | {sum(bool(s['rejected']) for s in v)} | {inv} | {100 * inv / len(v):.1f} |")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mature-days", type=int, default=14)
    o, (subs, un) = ap.parse_args(), join()
    old = [s for s in subs if (dt.date.today() - s["sent"]).days >= o.mature_days or s["rejected"] or s["invited"]]
    print(f"sent {len(subs)}, counted {len(old)}, unmatched responses {len(un)}")
    for name, key in (("lane", lambda s: s.get("lane")), ("fit", lambda s: s.get("fit")), ("source", lambda s: (s.get("source") or "")[:28]),
                      ("ATS", ats), ("posting age when sent", age), ("week sent", lambda s: "%d-W%02d" % s["sent"].isocalendar()[:2]),
                      ("resume", lambda s: s.get("resume_file"))):
        if old: table(name, old, key)
    lat = [(s["rejected"]["day"] - s["sent"]).days for s in old if s["rejected"]]
    if lat: print(f"\nmedian days to a rejection: {statistics.median(lat)} ({sum(x <= 2 for x in lat)} of {len(lat)} within 2 days)")
