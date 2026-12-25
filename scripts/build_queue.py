#!/usr/bin/env python3
"""Build the next application queue from the tracker, best rows first, following config/policy.yml.
usage: build_queue.py NAME [--workers N] [--max ROWS]
Writes data/queue/NAME_w1.txt ... (id|company|role|lane|url), round-robin so each worker gets a mix.
Left out: blocklist, status other than To apply/Staged, fit below apply.min_fit, sponsorship per policy, no URL, notes with
"skip-lowvalue", rows that already have a result or sit in another queue, and anything over the per-firm caps."""
import argparse, datetime as dt, glob, json, os, re, sys
from collections import Counter
from common import path, policy, read_lines
from tracker import comp, load


def sponsorship_ok(r, a):
    if not a["needs_sponsorship"]:
        return True
    f = r.get("sponsor_flag") or "UNKNOWN"
    if f == "NO": return a["refuses_sponsorship"] == "apply"
    return f != "UNKNOWN" or a["unclear_sponsorship"] == "apply"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("name"); ap.add_argument("--workers", type=int); ap.add_argument("--max", type=int, default=25)
    o, p = ap.parse_args(), policy()
    a, cap = p["apply"], min(p["limits"]["workers"], p["limits"]["browsers"])
    n = o.workers or cap
    if not 1 <= n <= cap: sys.exit(f"REFUSED: {n} workers, policy limits allow {cap}")
    if not re.fullmatch(r"[\w-]+", o.name): sys.exit("NAME: letters, digits, - and _ only")
    done = set()
    for f in glob.glob(path("data/results/**/*.jsonl"), recursive=True):
        for l in open(f, encoding="utf-8"):
            try: x = json.loads(l)
            except ValueError: continue
            if x.get("result") and x["result"] not in ("skip-domain", "error"):   # those two may be retried
                done.add(str(x.get("id")))
    for f in glob.glob(path("data/queue/*_w*.txt")):
        if not os.path.basename(f).startswith(o.name + "_w"):
            done |= {l.split("|")[0] for l in open(f, encoding="utf-8") if l.strip()}
    block = [b.lower() for b in a["blocklist"] + read_lines("data/blocklist.txt")]
    limits = {comp(k): v for k, v in a["firm_limits"].items()}
    prio = {comp(x) for x in a["priority_firms"]}
    lanes = p["search"]["lanes"]
    all_rows = load()
    used = Counter(comp(r["company"]) for r in all_rows if r["status"] in ("Applied", "Staged", "OA", "Interview", "Offer", "Rejected"))
    rejected = {(comp(r["company"]), r["role"].lower()) for r in all_rows if r["status"] == "Rejected"}
    cand = [r for r in all_rows if r["status"] in ("To apply", "Staged") and (r["fit"] or "0") >= str(a["min_fit"]) and r["url"]
            and r["id"] not in done and sponsorship_ok(r, a) and "skip-lowvalue" not in r["notes"]
            and (comp(r["company"]), r["role"].lower()) not in rejected
            and not any(b in (r["company"] + " " + r["url"]).lower() for b in block)]

    def closes(r):
        d = r.get("deadline") or ""
        return d if re.match(r"\d{4}-\d\d-\d\d", d) and d >= dt.date.today().isoformat() else "9999"

    # freshest first within a fit band: applying early matters more than anything else in this list
    cand.sort(key=lambda r: r.get("date_posted") or "", reverse=True)
    cand.sort(key=lambda r: (comp(r["company"]) not in prio, -int(r["fit"]), closes(r)[:7],
                             lanes.index(r["lane"]) if r["lane"] in lanes else 99))
    rows, over = [], 0
    for r in cand:
        c = comp(r["company"])
        if r["status"] != "Staged":
            if used[c] >= min(limits.get(c, 99), a["max_per_firm"]):
                over += 1; continue
            used[c] += 1
        rows.append(r)
        if len(rows) >= o.max: break
    os.makedirs(path("data/queue"), exist_ok=True)
    clean = lambda s: str(s).replace("|", "/").replace("\n", " ")
    for k in range(n):
        with open(path(f"data/queue/{o.name}_w{k+1}.txt"), "w", encoding="utf-8") as f:
            f.writelines("|".join([r["id"], clean(r["company"]), clean(r["role"])[:90], r["lane"] or lanes[0], r["url"]]) + "\n"
                         for r in rows[k::n])
    print(f"{len(rows)} rows -> {n} file(s) data/queue/{o.name}_w*.txt; over a firm cap: {over}")
    blank = [r["id"] for r in rows if not r.get("grad_req")]
    if blank: print("check class-year/degree wording before applying (grad_req is empty):", ", ".join(blank))


if __name__ == "__main__":
    main()
