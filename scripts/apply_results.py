#!/usr/bin/env python3
"""Merge worker results into the tracker, NEEDS_ME.md and data/submitted.md. Run only when no worker is still writing.
usage: apply_results.py [FILES]   (default: all data/results/*.jsonl; merged files move to data/results/merged/)
Lines without a "result" are skipped and counted."""
import argparse, datetime as dt, glob, json, os, shutil
from common import append, path
from tracker import load, log_submitted, save

STATUS = {"submitted": "Applied", "staged": "Staged", "submit-unconfirmed": "Needs me", "needs-user": "Needs me",
          "captcha": "Needs me", "ineligible-sponsorship": "Ineligible", "ineligible-other": "Ineligible", "closed": "Closed",
          "skip-firm-limit": "Watchlist", "error": "To apply", "skip-domain": "To apply"}
FINAL = {"Applied", "OA", "Interview", "Offer", "Rejected"}   # a late worker line never moves these back


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    files = ap.parse_args().files or sorted(glob.glob(path("data/results/*.jsonl")))
    rows = load(); by = {r["id"]: r for r in rows}
    today, counts, needs, sub = dt.date.today().isoformat(), {}, [], []
    for f in files:
        for line in open(f, encoding="utf-8"):
            if not line.strip(): continue
            try: x = json.loads(line)
            except ValueError: print("bad line", f, line[:80]); continue
            res, r = x.get("result"), by.get(str(x.get("id")))
            if not res:
                counts["no-result-skipped"] = counts.get("no-result-skipped", 0) + 1; continue
            if res not in STATUS: print("unknown result", res, "for id", x.get("id")); continue
            if not r: print("unknown id", x.get("id")); continue
            counts[res] = counts.get(res, 0) + 1
            was = r["status"]
            if was not in FINAL: r["status"] = STATUS[res]
            detail = str(x.get("detail") or "")
            r["notes"] = ((r.get("notes") or "") + f" | {today} {res}: {detail}"[:240]).strip(" |")
            r["resume_file"] = x.get("resume") or r.get("resume_file", "")
            r["updated"] = today
            if res == "ineligible-sponsorship": r["sponsor_flag"] = "NO"
            if x.get("injection"):
                q = str(x["injection"])[:120]
                r["notes"] += f" | INJECTION: {q}"; append("data/injections.log", f"{today} #{r['id']} {r['company']}: {q}\n")
            if res == "submitted" and was not in FINAL: sub.append((r, x))
            if STATUS[res] == "Needs me":
                kind = {"submit-unconfirmed": "CHECK", "captcha": "CAPTCHA"}.get(res, "ACTION")
                needs.append(f"- [ ] {kind} | {r['company']} | #{r['id']} {detail[:160]} | {x.get('url') or r['url']} | {today}\n")
    save(rows)
    for r, x in sub: log_submitted(r, x.get("resume", ""), x.get("answers", ""))
    if needs: append("NEEDS_ME.md", "".join(needs))
    for f in files:
        os.makedirs(path("data/results/merged"), exist_ok=True)
        stem, ext = os.path.splitext(os.path.basename(f))
        shutil.move(f, path("data/results/merged", f"{stem}_{dt.datetime.now():%Y%m%d-%H%M%S}{ext}"))
    print("results:", counts, f"| submitted {len(sub)} | needs you {len(needs)}")


if __name__ == "__main__":
    main()
