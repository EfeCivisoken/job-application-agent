#!/usr/bin/env python3
"""Match employer responses (memory/outcomes.tsv) to submitted applications (data/submitted.md).
usage: retro_join.py            prints counts, unmatched responses and weak matches to check by hand

memory/outcomes.tsv, tab separated, one line per response, header first:
  date  tracker_id  company  role  outcome  snippet
outcome is Rejected, OA, Interview or Offer. Leave tracker_id empty when unknown: company and role are matched instead."""
import argparse, csv, datetime as dt, difflib, os, re
from common import path
from tracker import load

NORM = lambda s: re.sub(r"[^a-z0-9 ]", "", re.sub(r"\(.*?\)|\b(llc|inc|corp|corporation|ltd)\b\.?", "", (s or "").lower())).strip()


def same_firm(a, b):
    a, b = NORM(a), NORM(b)
    return bool(a and b) and (a == b or (min(len(a), len(b)) >= 4 and (a.startswith(b) or b.startswith(a))))


def similar(a, b):
    return difflib.SequenceMatcher(None, (a or "").lower(), (b or "").lower()).ratio()


def join():
    """-> (submissions with 'rejected' / 'invited' = outcome or None, unmatched outcomes)"""
    rows, subs, unmatched = {r["id"]: r for r in load()}, [], []
    if os.path.exists(path("data/submitted.md")):
        for l in open(path("data/submitted.md"), encoding="utf-8"):
            p = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(p) >= 4 and re.fullmatch(r"\d{4}-\d\d-\d\d", p[0]):
                subs.append({**rows.get(p[1], {}), "sent": dt.date.fromisoformat(p[0]), "id": p[1], "company": p[2],
                             "role": p[3], "rejected": None, "invited": None})
    if os.path.exists(path("memory/outcomes.tsv")):
        with open(path("memory/outcomes.tsv"), newline="", encoding="utf-8") as f:
            for o in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                o["day"] = dt.date.fromisoformat(o["date"][:10])
                k = "rejected" if o["outcome"].lower().startswith("reject") else "invited"
                cand = [s for s in subs if s[k] is None and (o["day"] - s["sent"]).days >= -1 and
                        (s["id"] == o["tracker_id"] if o.get("tracker_id") else same_firm(s["company"], o["company"]))]
                if cand: max(cand, key=lambda s: similar(s["role"], o["role"]))[k] = o
                else: unmatched.append(o)
    return subs, unmatched


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    subs, un = join()
    print(f"submitted {len(subs)} | rejected {sum(bool(s['rejected']) for s in subs)} | invited {sum(bool(s['invited']) for s in subs)}")
    for o in un: print("UNMATCHED", o["date"], o["company"], "|", o["role"], "|", o["outcome"])
    for s in subs:
        for k in ("rejected", "invited"):
            if s[k] and not s[k].get("tracker_id") and similar(s[k]["role"], s["role"]) < .55:
                print("WEAK MATCH", k, s["company"], "|", s["role"], "<-", s[k]["role"])
