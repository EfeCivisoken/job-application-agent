#!/usr/bin/env python3
"""First-pass fit score from the job title and notes (rules: scoring.families in config/policy.yml).
usage: score.py [--rescore]    touches rows with status To apply/Watchlist that have no fit yet (all of them with --rescore)
It is a rough sort, not a verdict: review every fit >= 4 by hand (modes/evaluate.md)."""
import argparse, re
from common import policy
from tracker import load, save

NO_SPONSOR = re.compile(r"sponsorship is not (offered|available)|(not eligible for|unable to provide|do(es)? not (offer|provide)) "
                        r"(\w+ ){0,3}sponsorship|without (the need for )?(current or |now or )?(in the )?future sponsorship|(will|can) ?not sponsor", re.I)
SPONSORS = re.compile(r"sponsorship: yes|sponsorship is available|(we|will|can) sponsor (work )?visas?", re.I)


def score(r, p):
    role, loc = r["role"].lower(), (r.get("location") or "").lower()
    text = ((r.get("notes") or "") + " " + (r.get("grad_req") or "")).lower()
    a, s = p["apply"], p["search"]
    fam = next((f for f in p["scoring"]["families"] if re.search(f["match"], role)), None)
    fit, lane = (fam["fit"], fam["lane"]) if fam else (2, s["lanes"][0])
    reasons, status, flag = [fam["label"] if fam else "other"], None, None
    if re.search(r"master'?s degree|masters degree|ph\.?d\.? only|graduate students only", text) and "bachelor" not in text:
        status, fit = "Ineligible", 1; reasons.append("graduate degree only")
    if re.search(r"grad(uation)?[- ]year mismatch|likely ineligible", text):
        status, fit = "Ineligible", 1; reasons.append("graduation-year mismatch")
    if re.search(r"citizen|clearance|permanent resident", text):
        reasons.append("citizenship/clearance wording: check against profile/facts.yml")
    if NO_SPONSOR.search(text):
        flag = "NO"; reasons.append("posting: no sponsorship")
    elif SPONSORS.search(text):
        flag = "SPONSORS"; reasons.append("posting sponsors")
    if s["preferred_locations"] and loc and not re.search(s["preferred_locations"], loc, re.I):
        fit -= 1; reasons.append("not a preferred location")
    if fit == 5 and a["priority_firms"] and r["company"].lower() not in [x.lower() for x in a["priority_firms"]]:
        fit = 4; reasons.append("not a priority firm")
    return max(1, min(5, fit)), lane, "; ".join(reasons), status, flag


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rescore", action="store_true")
    o, p, rows, n = ap.parse_args(), policy(), load(), 0
    for r in rows:
        if r["status"] not in ("To apply", "Watchlist") or (r.get("fit") and not o.rescore):
            continue
        fit, lane, reason, status, flag = score(r, p)
        r["fit"], r["fit_reason"], r["lane"] = str(fit), reason, r.get("lane") or lane
        r["status"] = status or r["status"]
        r["sponsor_flag"] = r.get("sponsor_flag") or flag or ""
        n += 1
    save(rows); print(f"scored {n} rows")


if __name__ == "__main__":
    main()
